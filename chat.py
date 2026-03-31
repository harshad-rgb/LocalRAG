import subprocess
import sys
import os
import platform
import re

# Fix Windows console encoding — must be done before any print()
if platform.system() == "Windows":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Use absolute paths so the script works from any working directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(SCRIPT_DIR, "models", "BitNet-b1.58-2B-4T", "ggml-model-i2_s.gguf")

if platform.system() == "Windows":
    BINARY = os.path.join(SCRIPT_DIR, "build", "bin", "Release", "llama-simple.exe")
else:
    BINARY = os.path.join(SCRIPT_DIR, "build", "bin", "llama-simple")

# Max characters to store per assistant response in history
# Prevents bloated prompts that cause "(no response)" on follow-ups
MAX_HISTORY_CHARS = 150


def cut_repetition(text: str) -> str:
    """Detect and cut off repetitive patterns in model output."""
    match = re.search(r'(.{3,40}?)\s*(\1\s*){2,}', text)
    if match:
        text = text[:match.start()].strip()
    return text


def clean_response(raw: str) -> str:
    """Extract only the clean assistant reply from llama-simple output."""
    raw = raw.strip()
    if raw.startswith('"') and raw.endswith('"'):
        raw = raw[1:-1]

    # Remove special tokens
    raw = re.sub(r'<\|[^|]*\|>', '', raw)

    # Find the last "Assistant:" — that's where the new reply starts
    tag = "Assistant:"
    idx = raw.rfind(tag)
    if idx != -1:
        response = raw[idx + len(tag):]
    else:
        response = raw

    # Remove llama.cpp log lines
    clean_lines = []
    for line in response.split("\n"):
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

    response = "\n".join(clean_lines).strip()

    # Cut off hallucinated next turns
    for stop in ["\nUser:", "\nAssistant:"]:
        idx = response.find(stop)
        if idx != -1:
            response = response[:idx].strip()

    # Cut off repetition loops
    response = cut_repetition(response)

    # Remove trailing code fence artifacts
    response = re.sub(r'```\w*```\s*$', '', response).strip()
    response = re.sub(r'```\s*$', '', response).strip()

    return response


def truncate_for_history(text: str, max_chars: int = MAX_HISTORY_CHARS) -> str:
    """Truncate response for history to keep prompts short."""
    if len(text) <= max_chars:
        return text
    # Cut at last sentence boundary within limit
    truncated = text[:max_chars]
    for end in ['. ', '! ', '? ', '.\n']:
        idx = truncated.rfind(end)
        if idx > max_chars // 2:
            return truncated[:idx + 1].strip()
    return truncated.strip()


def chat():
    if not os.path.exists(BINARY):
        print(f"Error: Binary not found at {BINARY}")
        sys.exit(1)
    if not os.path.exists(MODEL):
        print(f"Error: Model not found at {MODEL}")
        sys.exit(1)

    print("BitNet Chat  (type 'quit' to exit)")
    print("-" * 40)
    history = []

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print("Bye!")
            break

        history.append({"role": "user", "content": user_input})

        # Keep only the last 2 exchanges (4 messages) to stay within context
        recent = history[-4:]

        # Build prompt — keep it compact
        prompt = "You are a helpful assistant.\n\n"
        for msg in recent:
            if msg["role"] == "user":
                prompt += f"User: {msg['content']}\n"
            else:
                prompt += f"Assistant: {msg['content']}\n"
        prompt += "Assistant:"

        # -c 2048 = context window size, -n 256 = max tokens to generate
        cmd = [BINARY, "-m", MODEL, "-c", "2048", "-n", "256", "-ngl", "0", prompt]

        print("\nBitNet: ", end="", flush=True)
        try:
            result = subprocess.run(
                cmd, capture_output=True, timeout=180,
                encoding='utf-8', errors='replace'
            )

            response = clean_response(result.stdout or "")

            if response:
                print(response)
                # Store truncated version in history to keep prompts short
                history.append({
                    "role": "assistant",
                    "content": truncate_for_history(response)
                })
            else:
                print("(no response)")
        except subprocess.TimeoutExpired:
            print("(timed out)")
        except Exception as e:
            print(f"(error: {e})")


if __name__ == "__main__":
    chat()
