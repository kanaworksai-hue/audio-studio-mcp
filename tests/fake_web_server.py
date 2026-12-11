"""Run `audio-studio-mcp` with the fake backend (tests and UI screenshots).

    python tests/fake_web_server.py --web 8799 --no-browser
FAKE_DELAY=seconds makes each generation take that long (to see the queue).
Speech uses a fake engine too (installed, all tiers); set AUDIO_STUDIO_HOME to
keep its saved voices out of your real data folder."""
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from conftest import FakeBackend  # noqa: E402

from audio_studio_mcp import server, speech_setup  # noqa: E402
from audio_studio_mcp.speech import service  # noqa: E402


class SlowFake(FakeBackend):
    def _generate(self, seeds, req):
        time.sleep(float(os.environ.get("FAKE_DELAY", "0")))
        res = super()._generate(seeds, req)
        # beats with decays, so the waveform looks like audio in screenshots
        for s, a in zip(seeds, res.audios):
            t = np.arange(a.shape[-1]) / self.sample_rate
            beat = 0.5 + s % 3 * 0.1
            env = np.exp(-6 * (t % beat)) * (0.35 + 0.3 * np.sin(2 * np.pi * t / (3 + s % 4)) ** 2)
            a *= env.astype(np.float32)
        return res


class FakeSpeech:
    """Syllable-like bursts, about 8 characters a second, so the waveform reads as speech."""

    def predict(self, text, voice_caption, style_caption, reference):
        return max(0.5, len(text) / 8)

    def encode(self, wave):
        return np.full((4, 32), float(np.mean(wave)), dtype=np.float32)

    def generate(self, text, caption, style, ref, prefix, seed, original_text):
        time.sleep(float(os.environ.get("FAKE_DELAY", "0")) / 2)
        rng = np.random.default_rng(seed)
        n = int(self.predict(text, caption, style, ref) * 48000)
        t = np.arange(n) / 48000
        syllables = np.clip(np.sin(2 * np.pi * (5 + seed % 3) * t), 0, None) ** 2
        phrase = (np.sin(2 * np.pi * t / 1.7 + seed) > -0.6).astype(np.float32)
        wave = rng.normal(0, 0.12, n) * syllables * phrase + 0.1 * np.sin(2 * np.pi * 180 * t) * syllables * phrase
        return wave.astype(np.float32), np.ones((3, 32), np.float32)


speech_setup.resolve_precision = lambda value: "16bit" if value in (None, "auto") else value
speech_setup.memory_advisory = lambda tier: None
speech_setup.installed = lambda tier: True
service._open = lambda precision: FakeSpeech()
server.set_backend(SlowFake())
server.main(sys.argv[1:])
