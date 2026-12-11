"""Install pinned Irodori speech assets or inspect available local precision tiers."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from . import gpu, songs
from .runtime import data_home

MODEL = ("Aratako/Irodori-TTS-v5-Small", "4d96f8a7c51ae62c70b89ee34b735e521eb074c6")
CODEC = ("Aratako/Semantic-DACVAE-Japanese-32dim", "47376ee24834d7a05a48ebabfe3cde29b3c5e214")
# Repository, filename in the pinned snapshot, SHA-256
ASSETS = (
    (MODEL, "model.safetensors", "2f586748437a555f8d319b4c9b80c17563a50542715a6565ac351022c35ba718"),
    (CODEC, "weights.pth", "db120339c5ee7eca1912cdf29bc612b947a0808e69c3cebfb4936b45a762c1d5"),
    (MODEL, "tokenizer/tokenizer.json", "49db3a9c8fd42d33e573900414a3533867ba50119853cea8efeca9c451b2d785"),
    (MODEL, "tokenizer/tokenizer_config.json", "f099107fde98d0c2d77a759f0f0212ae941ae2c55251be1f95147e0d0a9dc877"),
)
TERMS = """Irodori-TTS v5 Small (MIT) — upstream ethical restrictions
1. Do not clone or impersonate an individual's voice without their explicit consent.
2. Do not create deepfakes or synthetic speech intended to mislead or spread misinformation.
3. A voice generated from text or captions may coincidentally resemble a real person.
   Such resemblance is probabilistic. The model was not trained to reproduce specific people.
4. The developers assume no liability for misuse. Users are responsible for compliance
   with applicable laws and regulations in their jurisdiction.
https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md"""
TERMS_ID = hashlib.sha256(TERMS.encode()).hexdigest()
TIERS = ("fp32", "16bit", "8bit")


def _mac() -> bool:
    if sys.platform == "darwin" and platform.machine().lower() == "arm64":
        return True
    if sys.platform == "win32":
        return False
    raise RuntimeError("Speech requires an Apple Silicon Mac or Windows with CUDA.")


def resolve_precision(request: str | None) -> str:
    mac = _mac()
    value = os.environ.get("AUDIO_STUDIO_SPEECH_PRECISION", "auto") if request is None else request
    if value == "auto":
        if mac:
            ram = songs.installed_ram("metal")
            return "8bit" if ram is not None and ram < 16 else "16bit"
        return "16bit"
    if value not in TIERS or (not mac and value == "8bit"):
        raise ValueError(f"Unsupported speech precision {value!r} on {sys.platform}")
    return value


def memory_advisory(tier: str) -> str | None:
    if _mac():
        ram = songs.installed_ram("metal")
        if ram is not None and ram < 16 and tier != "8bit":
            return f"{ram:g} GiB unified memory detected. Using {tier} as requested; 8bit uses less memory."
    else:
        try:
            import torch
            if torch.cuda.is_available():
                total = torch.cuda.get_device_properties(torch.cuda.current_device()).total_memory / 2**30
                minimum = 8 if tier == "fp32" else 6
                if total < minimum:
                    return f"GPU has {total:.1f} GiB. Long {tier} clips may exceed its memory."
        except (ImportError, OSError, RuntimeError):
            pass
    return None


def _root():
    return data_home() / "speech" / MODEL[1]


def _path(asset):
    (repo, rev), filename, _ = asset
    if repo == CODEC[0]:
        return _root() / rev / filename
    return _root() / filename


@lru_cache(maxsize=128)
def _hash_at(path, stat_key):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(4 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _digest(path):
    st = path.stat()
    return _hash_at(path, (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns))


def _receipt(tier):
    return _root() / f"{sys.platform}-{tier}.json"


def _identity(tier):
    return dict(version=1, platform=sys.platform, precision=tier, terms=TERMS_ID,
                sources={f"{repo}@{rev}/{name}": sha for (repo, rev), name, sha in ASSETS})


def paths_for(precision: str) -> tuple[Path, Path, Path]:
    tier = resolve_precision(precision)
    try:
        record = json.loads(_receipt(tier).read_text(encoding="utf-8"))
        if not isinstance(record, dict) or record.get("accepted") != _identity(tier):
            raise ValueError("missing or obsolete terms/install receipt")
        model = _path(ASSETS[0])
        for asset in ASSETS:
            if _digest(_path(asset)) != asset[2]:
                raise ValueError(f"SHA-256 mismatch for {asset[1]}")
        if _mac() and tier != "fp32":
            model = _root() / f"model-{tier}.safetensors"
            if _digest(model) != record.get("converted_sha256"):
                raise ValueError(f"SHA-256 mismatch for {model.name}")
        return model, _path(ASSETS[1]), _root() / "tokenizer"
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"Speech {tier} is unavailable ({exc}). Run speech-setup --precision {tier}.") from exc


def installed(tier: str) -> bool:
    """Cheap check for status displays: the terms receipt matches and the files
    exist. paths_for() verifies the SHA-256 before every model load."""
    try:
        record = json.loads(_receipt(tier).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(record, dict) or record.get("accepted") != _identity(tier):
        return False
    files = [_path(asset) for asset in ASSETS]
    if _mac() and tier != "fp32":
        files.append(_root() / f"model-{tier}.safetensors")
    return all(f.is_file() for f in files)


def _install_asset(asset, stage):
    from huggingface_hub import hf_hub_download

    repo, filename, sha = asset
    target = _path(asset)
    if target.is_file() and _digest(target) == sha:
        return
    kwargs = dict(repo_id=repo[0], revision=repo[1], filename=filename)
    try:
        cached = Path(hf_hub_download(**kwargs, local_files_only=True))
    except FileNotFoundError:
        cached = Path(hf_hub_download(**kwargs))
    if _digest(cached) != sha:
        cached = Path(hf_hub_download(**kwargs, force_download=True))
    temp = stage / "asset"
    shutil.copyfile(cached, temp)
    if _digest(temp) != sha:
        raise RuntimeError(f"SHA-256 mismatch for {repo[0]}/{filename}")
    target.parent.mkdir(parents=True, exist_ok=True)
    temp.replace(target)


def _install(tier):
    root = _root()
    root.mkdir(parents=True, exist_ok=True)
    with gpu.file_lease(root / ".install.lock"), tempfile.TemporaryDirectory(
        dir=root, prefix=".install-"
    ) as folder:
        stage = Path(folder)
        for asset in ASSETS:
            _install_asset(asset, stage)
        record = dict(accepted=_identity(tier))
        if _mac() and tier != "fp32":
            from .speech.mlx_weights import convert
            target = root / f"model-{tier}.safetensors"
            temp = stage / target.name
            convert(_path(ASSETS[0]), temp, tier)
            record["converted_sha256"] = _digest(temp)
            temp.replace(target)
        receipt = stage / "receipt.json"
        receipt.write_text(json.dumps(record), encoding="utf-8")
        receipt.replace(_receipt(tier))


def _check(tiers):
    mac = _mac()
    print(f"Platform {platform.platform()} | selected {', '.join(tiers)} | install directory {_root()}")
    device_ready = False
    try:
        if mac:
            import mlx.core as mx
            device_ready = mx.metal.is_available()
            print(f"Metal device: {mx.device_info()['device_name'] if device_ready else 'unavailable'}")
        else:
            import torch
            device_ready = torch.cuda.is_available()
            print(f"CUDA device: {torch.cuda.get_device_name() if device_ready else 'unavailable'}")
    except (ImportError, RuntimeError, OSError) as exc:
        print(f"Speech runtime unavailable: {exc}")
    estimates = ({"fp32": "~3.4 GB worker memory; RTF ~0.64",
                  "16bit": "~2.7 GB worker memory; RTF ~0.38",
                  "8bit": "~1.9 GB worker memory; RTF ~0.38"} if mac else
                 {"fp32": "~7.8 GB VRAM; RTF 0.32", "16bit": "~5.5 GB VRAM; RTF 0.14"})
    print("60 s estimates with chunked decoding (M6 / RTX 3060). RTF is wall time / audio duration.")
    ready = set()
    for candidate in TIERS:
        if candidate not in estimates:
            print(f"{candidate}: unsupported")
            continue
        try:
            paths_for(candidate)
            status = "verified and accepted"
            ready.add(candidate)
        except RuntimeError as exc:
            status = str(exc)
        print(f"{candidate}: {estimates[candidate]} | {status}")
    return 0 if device_ready and ready.issuperset(tiers) else 1


def main(argv=None) -> int:
    from .firstrun import stdin_is_terminal

    parser = argparse.ArgumentParser(prog="audio-studio-mcp speech-setup", description=__doc__)
    parser.add_argument("--precision", nargs="+", choices=("auto", *TIERS),
                        help="One or more tiers to prepare from the official checkpoint.")
    parser.add_argument("--check", action="store_true", help="Inspect tiers without writing or downloading")
    parser.add_argument("--accept-terms", action="store_true", help="Accept the printed model terms")
    args = parser.parse_args(argv)
    try:
        tiers = list(dict.fromkeys(resolve_precision(p) for p in args.precision or [None]))
        for tier in tiers:
            if note := memory_advisory(tier):
                print(note, file=sys.stderr)
        if args.check:
            return _check(tiers)
        print(TERMS, flush=True)
        accepted = args.accept_terms
        for tier in tiers:
            try:
                model, _, _ = paths_for(tier)
            except RuntimeError:
                if not accepted:
                    accepted = (stdin_is_terminal()
                                and input("Accept these terms? [yes/NO] ").strip().lower() == "yes")
                if not accepted:
                    print("Installation requires acceptance by the user.", file=sys.stderr)
                    return 1
                _install(tier)
                model, _, _ = paths_for(tier)
            print(f"Verified {tier} speech model at {model}")
        return 0
    except (OSError, RuntimeError, ValueError, EOFError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
