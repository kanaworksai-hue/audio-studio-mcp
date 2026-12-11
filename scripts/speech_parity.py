"""Compare the vendored Irodori-TTS inference with the upstream reference implementation.

Run the same requests (the golden cases in tests/speech_golden_cases.json) once with each
implementation, then compare the waveforms. The upstream run needs its own environment
(a clone of https://github.com/Aratako/Irodori-TTS at irodori.UPSTREAM_COMMIT with its
dependencies installed); its SilentCipher watermark is switched off so that both sides
produce unmarked audio.

    # in the project environment (on a Mac: uv sync --group speech-reference)
    python scripts/speech_parity.py run ours out/ours --device cuda
    # in the upstream environment
    python scripts/speech_parity.py run official out/official --device cuda --upstream ../Irodori-TTS
    # either environment
    python scripts/speech_parity.py compare out/official out/ours

The same seed gives the same audio only on the same device and PyTorch build: both runs
must use the same --device on the same machine.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 48000


def _cases(sample_dir: Path) -> dict:
    cases = json.loads((ROOT / "tests" / "speech_golden_cases.json").read_text(encoding="utf-8"))
    out = {}
    for name, case in cases.items():
        case = dict(case)
        for key in ("ref_wav", "continuation_wav"):
            if key in case:
                case[key] = str(sample_dir / Path(case[key]).name)
        out[name] = case
    return out


def run(args) -> None:
    if args.impl == "official":
        if args.upstream is None:
            sys.exit("--upstream PATH (a clone of Aratako/Irodori-TTS) is required")
        sys.path.insert(0, str(Path(args.upstream).resolve()))
        import irodori_tts.inference_runtime as rt

        class _NoWatermark:
            ready = False

            def __init__(self, **kwargs):
                pass

            def encode_batch(self, audio, **kwargs):
                return audio

        rt.SilentCipherWatermarker = _NoWatermark
    else:
        sys.path.insert(0, str(ROOT / "src"))
        import audio_studio_mcp.speech.irodori.inference_runtime as rt
    import torch

    checkpoint = rt.download_hf_checkpoint("Aratako/Irodori-TTS-v5-Small")
    cases = _cases(Path(checkpoint).parent / "samples")
    t0 = time.perf_counter()
    runtime = rt.InferenceRuntime.from_key(
        rt.RuntimeKey(checkpoint=checkpoint, model_device=args.device, codec_device=args.device))
    report = {"impl": args.impl, "torch": torch.__version__, "device": args.device,
              "load_s": round(time.perf_counter() - t0, 2), "cases": {}}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, case in cases.items():
        t0 = time.perf_counter()
        res = runtime.synthesize(rt.SamplingRequest(**case))
        audio = res.audio.detach().cpu().float().numpy()[0]
        np.save(out_dir / f"{name}.npy", audio)
        report["cases"][name] = {"seconds": len(audio) / res.sample_rate,
                                 "wall_s": round(time.perf_counter() - t0, 2)}
        print(f"{name:15s} {len(audio) / res.sample_rate:5.2f} s audio", flush=True)
    (out_dir / "report.json").write_text(json.dumps(report, indent=1))


def _stft_mag(x: np.ndarray, n: int = 2048, hop: int = 512) -> np.ndarray:
    window = np.hanning(n)
    frames = [x[i:i + n] * window for i in range(0, max(1, len(x) - n), hop)]
    return np.abs(np.fft.rfft(np.array(frames), axis=1))


def compare(args) -> None:
    a_dir, b_dir = Path(args.a_dir), Path(args.b_dir)
    for f in sorted(a_dir.glob("*.npy")):
        g = b_dir / f.name
        if not g.exists():
            continue
        a, b = np.load(f), np.load(g)
        note = "" if a.shape == b.shape else f"  (lengths differ: {len(a)} vs {len(b)})"
        n = min(len(a), len(b))
        a, b = a[:n], b[:n]
        diff = a - b
        noise = np.sqrt(np.mean(diff ** 2))
        snr = 20 * np.log10(np.sqrt(np.mean(a ** 2)) / noise) if noise > 0 else float("inf")
        A, B = _stft_mag(a), _stft_mag(b)
        lsd = np.mean(np.sqrt(np.mean((20 * np.log10((A + 1e-7) / (B + 1e-7))) ** 2, axis=1)))
        print(f"{f.stem:15s} identical={np.array_equal(a, b)!s:5s} max|diff|={np.abs(diff).max():.2e}"
              f" SNR={snr:6.1f} dB LSD={lsd:.3f} dB{note}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("impl", choices=["ours", "official"])
    p.add_argument("out_dir")
    p.add_argument("--device", default="cuda")
    p.add_argument("--upstream", help="path to an Aratako/Irodori-TTS clone (official only)")
    p.set_defaults(func=run)
    p = sub.add_parser("compare")
    p.add_argument("a_dir")
    p.add_argument("b_dir")
    p.set_defaults(func=compare)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
