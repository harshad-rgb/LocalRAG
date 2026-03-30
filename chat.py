import subprocess
import sys
import os
import platform

# Use absolute paths so the script works from any working directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(SCRIPT_DIR, "models", "BitNet-b1.58-2B-4T", "ggml-model-i2_s.gguf")

if platform.system() == "Windows":
    BINARY = os.path.join(SCRIPT_DIR, "build", "bin", "Release", "llama-simple.exe")
else:
    BINARY = os.path.join(SCRIPT_DIR, "build", "bin", "llama-simple")

def read_user_line(prompt: str) -> str:
    """
    Read a single line from the terminal.

    On Windows, using built-in `input()` under PowerShell can trigger PSReadLine
    cursor/buffer rendering crashes when the user edits the line (e.g. backspace).
    Using `msvcrt` reads console input directly and avoids that issue.
    """
    if platform.system() != "Windows":
        return input(prompt)

    try:
        import msvcrt
    except ImportError:
        return input(prompt)

    sys.stdout.write(prompt)
    sys.stdout.flush()

    buf = []
    while True:
        ch = msvcrt.getwch()

        # Ctrl+C
        if ch == "\x03":
            raise KeyboardInterrupt

        # Arrow keys and other extended keys start with a null/e0 prefix.
        if ch in ("\x00", "\xe0"):
            _ = msvcrt.getwch()
            continue

        # Enter
        if ch in ("\r", "\n"):
            sys.stdout.write("\n")
            sys.stdout.flush()
            return "".join(buf).strip()

        # Backspace
        if ch in ("\x08", "\x7f"):
            if buf:
                buf.pop()
                # Back up, erase, and re-position cursor.
                sys.stdout.write("\b \b")
                sys.stdout.flush()
            continue

        # Ignore non-printable characters
        if not ch.isprintable():
            continue

        buf.append(ch)
        sys.stdout.write(ch)
        sys.stdout.flush()

def chat():
    if not os.path.exists(BINARY):
        print(f"Error: Binary not found at {BINARY}")
        sys.exit(1)
    if not os.path.exists(MODEL):
        print(f"Error: Model not found at {MODEL}")
        sys.exit(1)

    print("BitNet Chat (type 'quit' to exit)")
    print("-" * 40)
    history = []

    while True:
        try:
            user_input = read_user_line("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print("Bye!")
            break

        history.append({"role": "user", "content": user_input})

        # Build a prompt with chat history
        prompt = ""
        for msg in history:
            if msg["role"] == "user":
                prompt += f"User: {msg['content']}\n"
            else:
                prompt += f"Assistant: {msg['content']}\n"
        prompt += "Assistant:"

        cmd = [BINARY, "-m", MODEL, "-n", "256", "-ngl", "0", prompt]

        print("\nBitNet: ", end="", flush=True)
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            # All model loading logs go to stderr, actual generation goes to stdout
            output = result.stdout if result.stdout else result.stderr

            # Extract the generated text after the prompt
            if "Assistant:" in output:
                parts = output.rsplit("Assistant:", 1)
                response = parts[-1].strip()
            else:
                response = output.strip()

            # Clean up: remove llama perf stats and loading logs
            clean_lines = []
            for line in response.split("\n"):
                if line.startswith(("llama_", "llm_load", "main:", "ggml_", "<|",
                                    "llama_model", "llama_new", "llama_kv",
                                    "warning:", "llama_perf", "sampling")):
                    continue
                clean_lines.append(line)
            response = "\n".join(clean_lines).strip()

            # Remove trailing "main: decoded..." line if present
            for suffix in ["main: decoded", "llama_perf"]:
                idx = response.find(suffix)
                if idx != -1:
                    response = response[:idx].strip()

            if response:
                print(response)
                history.append({"role": "assistant", "content": response})
            else:
                print("(no response)")
        except subprocess.TimeoutExpired:
            print("(timed out)")
        except Exception as e:
            print(f"(error: {e})")

if __name__ == "__main__":
    chat()
