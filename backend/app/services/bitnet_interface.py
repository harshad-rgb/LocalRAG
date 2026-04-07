import re
import json
import logging
from pathlib import Path
from typing import Optional
from urllib.request import urlopen, Request
from urllib.error import URLError

logger = logging.getLogger(__name__)


class BitNetInterface:
    """Interface for BitNet inference via llama-server HTTP API.

    llama-server keeps the model loaded in memory, eliminating the
    ~20 second model reload that happened with subprocess calls.
    """

    def __init__(self, model_path: str, binary_path: str):
        # llama-server runs separately on port 8081
        self.server_url = "http://127.0.0.1:8081"
        self.model_path = model_path
        self.binary_path = binary_path

        self.max_tokens = 100
        self.temperature = 0.3  # Low = less hallucination
        self.timeout = 120  # HTTP request timeout in seconds

        # Check if server is reachable
        try:
            req = Request(f"{self.server_url}/health")
            resp = urlopen(req, timeout=5)
            data = json.loads(resp.read())
            if data.get("status") == "ok":
                logger.info(f"llama-server is running at {self.server_url}")
            else:
                logger.warning(f"llama-server returned unexpected status: {data}")
        except Exception as e:
            logger.error(
                f"llama-server not reachable at {self.server_url}: {e}\n"
                f"Start it with: llama-server.exe -m <model> --port 8081 -c 2048 -t 4 -ngl 0"
            )

    def generate_answer(
        self,
        question: str,
        context: str,
        max_tokens: Optional[int] = None
    ) -> str:
        if max_tokens is None:
            max_tokens = self.max_tokens

        prompt = self._format_prompt(question, context)

        # Call llama-server /completion API
        payload = json.dumps({
            "prompt": prompt,
            "n_predict": max_tokens,
            "temperature": self.temperature,
            "stop": ["Question:", "Context:", "\n\n\n"],
            "repeat_penalty": 1.2,
        }).encode("utf-8")

        try:
            logger.info(f"Sending request to llama-server (max_tokens={max_tokens})")
            req = Request(
                f"{self.server_url}/completion",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            resp = urlopen(req, timeout=self.timeout)
            result = json.loads(resp.read())

            raw_answer = result.get("content", "")
            timings = result.get("timings", {})

            prompt_time = timings.get("prompt_ms", 0) / 1000
            gen_time = timings.get("predicted_ms", 0) / 1000
            tokens_sec = timings.get("predicted_per_second", 0)
            logger.info(
                f"Inference done: prompt={prompt_time:.1f}s, "
                f"generation={gen_time:.1f}s, "
                f"speed={tokens_sec:.1f} tok/s"
            )

            answer = self._clean_answer(raw_answer)

            if not answer:
                logger.warning("Answer extraction returned empty")
                return "I could not generate an answer from the provided context."

            return answer

        except URLError as e:
            logger.error(f"llama-server connection error: {e}")
            return (
                "Error: Cannot reach llama-server. "
                "Make sure it is running on port 8081."
            )
        except Exception as e:
            logger.error(f"Inference error: {e}")
            return f"Error during inference: {str(e)}"

    def generate_general(self, question: str, max_tokens: Optional[int] = None) -> str:
        """Answer a general question without RAG context (uses model's own knowledge)."""
        if max_tokens is None:
            max_tokens = self.max_tokens

        prompt = f"Answer the following question concisely.\n\nQuestion: {question}\n\nAnswer:"

        payload = json.dumps({
            "prompt": prompt,
            "n_predict": max_tokens,
            "temperature": self.temperature,
            "stop": ["Question:", "\n\n\n"],
            "repeat_penalty": 1.2,
        }).encode("utf-8")

        try:
            logger.info(f"General mode (no RAG context)")
            req = Request(
                f"{self.server_url}/completion",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            resp = urlopen(req, timeout=self.timeout)
            result = json.loads(resp.read())
            raw_answer = result.get("content", "")
            answer = self._clean_answer(raw_answer)
            return answer if answer else "I could not generate an answer."
        except Exception as e:
            logger.error(f"General inference error: {e}")
            return f"Error during inference: {str(e)}"

    def _format_prompt(self, question: str, context: str) -> str:
        """Format prompt for RAG. Context is truncated to fit 2048 token window."""
        # Limit to 200 words — technical PDFs tokenize at 2-3x word count,
        # so 200 words stays safely under a 1024-token context window.
        context_words = context.split()
        if len(context_words) > 200:
            context = ' '.join(context_words[:200])

        prompt = (
            f"Answer the question using the context below. "
            f"Be concise and accurate.\n\n"
            f"Context: {context}\n\n"
            f"Question: {question}\n\n"
            f"Answer:"
        )
        return prompt

    def _clean_answer(self, raw: str) -> str:
        """Clean the raw answer from llama-server."""
        # Remove special tokens
        answer = re.sub(r'<\|[^|]*\|>', '', raw).strip()

        # Remove HTML <br> tags
        answer = re.sub(r'<br\s*/?>', ' ', answer)

        # Cut off repetition loops
        match = re.search(r'(.{3,40}?)\s*(\1\s*){2,}', answer)
        if match:
            answer = answer[:match.start()].strip()

        # Clean up whitespace
        answer = re.sub(r'\s{2,}', ' ', answer).strip()

        return answer
