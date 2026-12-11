"""Japanese speech workflow with a deterministic backend and no model downloads."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from audio_studio_mcp import server, speech_setup
from audio_studio_mcp.speech import service, voices
from audio_studio_mcp.speech.text import CHUNK_SECONDS, CONTINUATION_STRETCH, normalize_reading, segments
from test_server import call


class Synth:
    def __init__(self):
        self.requests = []
        self.encodes = 0

    def predict(self, text, voice_caption, style_caption, reference):
        return len(text) / 8

    def encode(self, wave):
        self.encodes += 1
        return np.full((4, 32), np.mean(wave), dtype=np.float32)

    def generate(self, text, caption, style, ref, prefix, seed, original_text):
        self.requests.append((text, original_text, prefix is not None, ref is not None))
        wave = np.random.default_rng(seed).uniform(-0.3, 0.3, 4800).astype(np.float32)
        return wave, np.ones((3, 32), np.float32)


@pytest.fixture
def synth(fake, tmp_path, monkeypatch):
    service.release()
    engine = Synth()
    loaded = []
    def load(tier):
        loaded.append(tier)
        return engine

    monkeypatch.setenv("AUDIO_STUDIO_HOME", str(tmp_path))
    monkeypatch.setattr(speech_setup, "resolve_precision", lambda value: value or "16bit")
    monkeypatch.setattr(speech_setup, "memory_advisory", lambda _: None)
    monkeypatch.setattr(service, "_open", load)
    monkeypatch.setattr(server, "IDLE_UNLOAD_MIN", 0)
    yield engine, loaded
    service.release()


def test_scope_and_duration_planning():
    text = normalize_reading("[calm]｜今日《きょう》は￥1,980ですｗｗｗ。<whisper>はい。はい。</whisper>\n次です。")
    assert list(segments(text, lambda _: 2)) == [
        "[calm]きょうは1,980円です。", "<whisper>はい。はい。</whisper>", "次です。"]
    text = "初め。" + "あいうえお、" * 24
    parts = list(segments(text, len))
    assert parts[0] == "初め。" and max(map(len, parts)) <= CHUNK_SECONDS and "".join(parts) == text
    with pytest.raises(ValueError, match="out_of_range"):
        list(segments("<soft>" + "長" * 64 + "</soft>", len))


def test_continuations_fit_the_training_clip():
    # A paragraph that fits one 59 s pass is still split: the previous piece is the
    # next one's history, and history plus stretched target share one 60 s clip.
    text = "初めの文です。" + "次の文は少し長めに書いてあります。" * 6 + "\n" + "段落です。" * 9
    parts = list(segments(text, lambda part: len(part) / 3))
    assert len(parts) > 3 and "".join(parts) == text.replace("\n", "")
    longest = max(len(part) / 3 for part in parts)
    assert longest <= CHUNK_SECONDS
    assert 2 * longest * CONTINUATION_STRETCH <= 60 - 1  # one second stays reserved


@pytest.mark.anyio
async def test_speech_generation_and_replay(fake, synth):
    engine, loaded = synth
    fake._preload()
    args = dict(text="[calm]最初です。次です。", voice_caption="静かな声", seed=42, variations=2)
    out = await call("generate_speech", args)
    assert not fake.loaded() and loaded == ["16bit"]
    assert [c["seed"] for c in out["candidates"]] == [42, 43]
    assert engine.requests[1][:3] == ("次です。", "[calm]最初です。", True)
    first = out["candidates"][0]
    meta = json.loads(Path(first["metadata"]).read_text(encoding="utf-8"))
    assert meta["kind"] == "speech" and meta["precision"] == "16bit" and meta["steps"] == 40
    assert sf.info(first["path"]).samplerate == 48000
    replay = await call("generate_speech", {"replay_from": first["metadata"], "precision": "fp32"})
    assert Path(first["path"]).read_bytes() == Path(replay["replay_from"]).read_bytes()
    await call("generate_speech", {**args, "precision": "fp32"})
    assert loaded == ["16bit", "fp32"]
    assert (await call("unload_models", {}))["unloaded"]


@pytest.mark.anyio
async def test_named_voice(synth, tmp_path):
    engine, _ = synth
    ref = tmp_path / "ref.wav"
    sf.write(ref, 0.1 * np.sin(440 * 2 * np.pi * np.arange(24000) / 48000), 48000)
    await call("voices", {"action": "save", "reference_audio": [str(ref), str(ref)], "name": "佐藤"})
    assert (await call("voices", {"action": "list"}))["voices"] == ["佐藤"]
    await call("generate_speech", {"text": "はい。", "voice": "佐藤"})
    assert engine.requests[-1][-1] and engine.encodes == 1
    with pytest.raises(AssertionError, match="Choose only one"):
        await call("generate_speech", {"text": "はい", "voice": "佐藤", "voice_caption": "quiet"})
    await call("voices", {"action": "delete", "name": "佐藤"})
    assert (await call("voices", {"action": "list"}))["voices"] == []


@pytest.mark.anyio
async def test_idle_and_audio_model_switch(synth, fake, monkeypatch):
    _, loads = synth
    monkeypatch.setattr(server, "IDLE_UNLOAD_MIN", 0.0005)
    await call("generate_speech", {"text": "はい"})
    deadline = time.monotonic() + 2
    while service._model is not None and time.monotonic() < deadline:
        time.sleep(0.01)
    assert service._model is None
    monkeypatch.setattr(server, "IDLE_UNLOAD_MIN", 0)
    await call("generate_speech", {"text": "はい"})
    await call("generate_audio", {"prompt": "chime", "duration_seconds": 1})
    assert loads == ["16bit", "16bit"] and service._model is None and fake.loaded()


def test_reference_loudness_and_limit(tmp_path):
    t = np.arange(3 * 48000) / 48000
    wave = (0.05 * np.sin(440 * 2 * np.pi * t) + 0.02 * np.sin(3000 * 2 * np.pi * t)).astype("f")
    # Gain from upstream audiotools on this two-tone signal.
    assert np.allclose(voices._normalize(wave), wave * 4.142745, atol=1e-6)
    path = tmp_path / "long.wav"
    sf.write(path, np.ones(121 * 1000, dtype="f"), 1000)
    with pytest.raises(ValueError, match="120 seconds"):
        voices.reference_wave([path])


def test_setup_rejects_corruption(tmp_path, monkeypatch):
    monkeypatch.setenv("AUDIO_STUDIO_HOME", str(tmp_path))
    monkeypatch.setattr(speech_setup, "_mac", lambda: True)
    sha = hashlib.sha256(b"fixture").hexdigest()
    assets = tuple((repo, filename, sha) for repo, filename, _ in speech_setup.ASSETS)
    monkeypatch.setattr(speech_setup, "ASSETS", assets)
    def cached_fixture(asset, stage):
        path = speech_setup._path(asset)
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(b"fixture")
    monkeypatch.setattr(speech_setup, "_install_asset", cached_fixture)
    assert speech_setup.main(["--accept-terms", "--precision", "fp32"]) == 0
    _, codec, _ = speech_setup.paths_for("fp32")
    codec.write_bytes(b"damaged")
    with pytest.raises(RuntimeError, match="SHA-256 mismatch"):
        speech_setup.paths_for("fp32")


def test_precision_selection(monkeypatch):
    monkeypatch.setattr(speech_setup, "_mac", lambda: True)
    monkeypatch.setattr(speech_setup.songs, "installed_ram", lambda _: 8)
    monkeypatch.setenv("AUDIO_STUDIO_SPEECH_PRECISION", "fp32")
    assert speech_setup.resolve_precision(None) == "fp32"
    assert speech_setup.resolve_precision("auto") == "8bit"
    assert speech_setup.memory_advisory("fp32")
    monkeypatch.setattr(speech_setup.songs, "installed_ram", lambda _: 16)
    assert speech_setup.resolve_precision("auto") == "16bit"
    monkeypatch.setattr(speech_setup, "_mac", lambda: False)
    assert speech_setup.resolve_precision("auto") == "16bit"
    with pytest.raises(ValueError, match="Unsupported"):
        speech_setup.resolve_precision("8bit")


def test_setup_check_and_consent(tmp_path, monkeypatch):
    monkeypatch.setenv("AUDIO_STUDIO_HOME", str(tmp_path))
    monkeypatch.setattr(speech_setup, "_mac", lambda: True)
    assert speech_setup.main(["--check"]) != 0
    monkeypatch.setattr(speech_setup.sys.stdin, "isatty", lambda: False)
    assert speech_setup.main([]) != 0
    assert list(tmp_path.iterdir()) == []


@pytest.mark.anyio
async def test_failed_candidate_cleans_up(synth, fake, monkeypatch):
    engine, _ = synth
    original = engine.generate
    def fail(*args, **kwargs):
        if args[-1] == 3:
            raise ValueError("failed candidate")
        return original(*args, **kwargs)

    monkeypatch.setattr(engine, "generate", fail)
    with pytest.raises(AssertionError, match="failed candidate"):
        await call("generate_speech", {"text": "はい", "seed": 2, "variations": 2})
    assert not list(server.OUTPUT_DIR.iterdir())
