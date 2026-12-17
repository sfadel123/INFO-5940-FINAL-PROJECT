"""Run once with the planner's Python to enable local English speech recognition."""
import hashlib
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen

URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.en.bin"
SHA256 = "921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f"


def main():
    directory = Path(__file__).resolve().parents[1] / ".runtime/voice"
    directory.mkdir(parents=True, exist_ok=True)
    model = directory / "ggml-tiny.en.bin"
    if not model.exists() or hashlib.sha256(model.read_bytes()).hexdigest() != SHA256:
        with urlopen(URL, timeout=90) as response:
            data = response.read(80_000_000)
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Voice model checksum mismatch")
        model.write_bytes(data)
    subprocess.run([sys.executable, "-m", "pip", "install", "--only-binary=:all:",
                    "--target", str(directory / "packages"), "--upgrade", "pywhispercpp==1.5.1"], check=True)
    print("Local English dictation installed. Reload the planner.")


if __name__ == "__main__":
    main()
