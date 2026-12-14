"""Isolated local speech worker. Input is mono 16 kHz signed PCM, never stored."""
from pathlib import Path
import os
import sys


def main():
    directory = Path(os.environ.get("TRAVEL_VOICE_DIR", ".runtime/voice")).resolve()
    # A private, explicitly prepared local mirror avoids fetching cloud-only
    # model files and native extensions on every chunk in a synced workspace.
    mirror = directory.with_name("voice-local")
    if directory.name == "voice" and mirror.is_symlink() and mirror.is_dir():
        local = mirror.resolve()
        if local.stat().st_uid == os.getuid() and not local.stat().st_mode & 0o077:
            directory = local
    model_path = directory / "ggml-tiny.en.bin"
    if not model_path.is_file():
        raise FileNotFoundError("Local voice model missing")
    sys.path.insert(0, str(directory / "packages"))
    import numpy as np
    from pywhispercpp.model import Model

    samples = np.frombuffer(sys.stdin.buffer.read(), dtype="<i2").astype(np.float32) / 32768
    if np.max(np.abs(samples)) < 0.008:
        return
    model = Model(str(model_path), context_params={"use_gpu": False}, n_threads=4,
                  language="en", print_progress=False, print_realtime=False,
                  print_timestamps=False, no_context=True)
    segments = model.transcribe(samples)
    print(" ".join(segment.text.strip() for segment in segments))


if __name__ == "__main__":
    main()
