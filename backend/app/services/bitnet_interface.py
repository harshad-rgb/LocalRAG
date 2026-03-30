import subprocess
import os
import re
from pathlib import Path
from typing import Optional


class BitNetInterface:
    """Interface for BitNet inference."""

    def __init__(self, model_path: str, binary_path: str):
        """
        Initialize BitNet interface.

        Args:
            model_path: Path to GGUF model file
            binary_path: Path to llama-simple or llama-cli binary
        """
        self.model_path = model_path
        self.binary_path = binary_path
        self.max_tokens = 256
        self.temperature = 0.7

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

        # Build command
        command = [
            self.binary_path,
            '-m', self.model_path,
            '-n', str(max_tokens),
            '-p', prompt,
            '-t', '4',  # Use 4 threads (adjust based on system)
            '--temp', str(self.temperature),
            '-ngl', '0'  # No GPU offload
        ]

        try:
            # Run inference
            result = subprocess.run(
                command,
                capture_output=True,
                timeout=60,
                text=True
            )

            output = result.stdout

            # Clean output
            answer = self._extract_answer(output)

            return answer

        except subprocess.TimeoutExpired:
            return "Error: Inference timeout (60 seconds exceeded)"
        except FileNotFoundError:
            return f"Error: Binary not found at {self.binary_path}"
        except Exception as e:
            return f"Error during inference: {str(e)}"

    def _format_prompt(self, question: str, context: str) -> str:
        """
        Format prompt for BitNet with context.

        Args:
            question: User question
            context: Retrieved document context

        Returns:
            Formatted prompt
        """
        prompt = f"""Use the following context to answer the question.

Context:
{context}

Question: {question}

Answer:"""
        return prompt

    def _extract_answer(self, output: str) -> str:
        """
        Extract clean answer from BitNet output.

        Args:
            output: Raw output from BitNet

        Returns:
            Cleaned answer
        """
        # Remove special tokens
        output = re.sub(r'<\|[^|]*\|>', '', output)

        # Remove quotes if wrapped
        output = output.strip()
        if output.startswith('"') and output.endswith('"'):
            output = output[1:-1]

        # Find the "Answer:" label and take everything after it
        if "Answer:" in output:
            answer = output.split("Answer:", 1)[-1].strip()
        else:
            answer = output

        # Detect and cut off repetitive patterns
        match = re.search(r'(.{3,40}?)\s*(\1\s*){2,}', answer)
        if match:
            answer = answer[:match.start()].strip()

        return answer
