import subprocess
import os
import re
from pathlib import Path
from typing import Optional


class BitNetInterface:
    """Interface for BitNet inference via llama-simple.exe."""

    def __init__(self, model_path: str, binary_path: str):
        """
        Initialize BitNet interface.

        Args:
            model_path: Path to GGUF model file
            binary_path: Path to llama-simple binary
        """
        self.model_path = model_path
        self.binary_path = binary_path
        self.max_tokens = 128

    def generate_answer(
        self,
        question: str,
        context: str,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate answer using BitNet.

        Args:
            question: User's question
            context: Retrieved document chunks for context
            max_tokens: Max tokens to generate (defaults to 256)

        Returns:
            Generated answer
        """
        if max_tokens is None:
            max_tokens = self.max_tokens

        # Format prompt with context
        prompt = self._format_prompt(question, context)

        # Build command — llama-simple only supports -m, -n, and positional prompt
        # Other flags like -c, -t, -ngl are NOT supported and get treated as prompt text
        command = [
            self.binary_path,
            '-m', self.model_path,
            '-n', str(max_tokens),
            prompt
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                timeout=120,
                encoding='utf-8',
                errors='replace'
            )

            output = result.stdout or ""
            print(f"[DEBUG] Raw output length: {len(output)}")
            print(f"[DEBUG] Raw output (first 300): {repr(output[:300])}")
            answer = self._extract_answer(output)
            print(f"[DEBUG] Extracted answer: {repr(answer[:200])}")

            if not answer:
                return "I could not generate an answer from the provided context. Please try rephrasing your question."

            return answer

        except subprocess.TimeoutExpired:
            return "Error: Inference timeout (120 seconds exceeded). Try a shorter question."
        except FileNotFoundError:
            return f"Error: Binary not found at {self.binary_path}"
        except Exception as e:
            return f"Error during inference: {str(e)}"

    def _format_prompt(self, question: str, context: str) -> str:
        """
        Format prompt for BitNet with RAG context.
        llama-simple has a fixed ~512 token context window with no -c flag,
        so prompt + generation must fit in ~512 tokens.
        Budget: ~300 tokens for context, ~30 for prompt framing, ~128 for answer.
        """
        # Truncate context to ~200 words (~300 tokens) to fit in 512 context window
        context_words = context.split()
        if len(context_words) > 200:
            context = ' '.join(context_words[:200])

        prompt = (
            f"Answer the question using the context below.\n\n"
            f"Context: {context}\n\n"
            f"Question: {question}\n\nAnswer:"
        )
        return prompt

    def _extract_answer(self, output: str) -> str:
        """Extract clean answer from llama-simple raw output."""
        # Remove special tokens
        output = re.sub(r'<\|[^|]*\|>', '', output)

        # Remove quotes if wrapped
        output = output.strip()
        if output.startswith('"') and output.endswith('"'):
            output = output[1:-1]

        # Find the LAST "Answer:" and take everything after it
        if "Answer:" in output:
            answer = output.rsplit("Answer:", 1)[-1].strip()
        else:
            answer = output

        # Remove llama.cpp log/stats lines
        clean_lines = []
        for line in answer.split("\n"):
            stripped = line.strip()
            if not clean_lines and not stripped:
                continue
            if any(stripped.startswith(p) for p in (
                "llama_", "llm_load", "main:", "ggml_",
                "llama_model", "llama_new", "llama_kv",
                "warning:", "llama_perf", "sampling",
                "generate:", "build:", "system_info:",
            )):
                continue
            clean_lines.append(line)
        answer = "\n".join(clean_lines).strip()

        # Cut off if model hallucinates next turns
        for stop in ["\nQuestion:", "\nContext:", "\nAnswer:"]:
            idx = answer.find(stop)
            if idx != -1:
                answer = answer[:idx].strip()

        # Cut off repetition loops
        match = re.search(r'(.{3,40}?)\s*(\1\s*){2,}', answer)
        if match:
            answer = answer[:match.start()].strip()

        return answer
