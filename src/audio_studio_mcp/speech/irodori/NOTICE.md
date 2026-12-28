# Third-party code in this directory

## Irodori-TTS

The modules in this directory, except the loudness and K-weighting helpers, are derived from
[Irodori-TTS](https://github.com/Aratako/Irodori-TTS) at commit
`671c62b078acc6477662488d12da8e5814029e45` (2026-12-10), Copyright (c) 2026
Aratako, MIT License (see `LICENSE` in this directory).

Only the inference path of the RF model is included. Left out: training,
dataset building, the Gradio app, LoRA adapters (peft), Speaker Inversion,
quantization (torchao), the MeanFlow sampler, the rare-token split and the
SilentCipher watermark. Each module keeps its upstream code; changes are
marked in the module docstrings and comments ("Audio Studio MCP: ...").
Python 3.10 compatibility: the PEP 695 type parameter in `config.py` is
written with a `TypeVar`.

The sibling MLX backend, condition encoders and DiT sampler implement the same RF inference path.

## loudness.py and k_weighting.py

`loudness.py` reimplements, with torch / torchaudio / numpy only, the loudness
normalization that Irodori-TTS performs through descript-audiotools. It follows:

- [descript-audiotools](https://github.com/descriptinc/audiotools)
  (`AudioSignal.normalize`, `ensure_max_of_audio`, `Meter`),
  Copyright (c) 2023-Present, Descript, MIT License;
- [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) (K-weighting filter
  coefficients), Copyright (c) 2018 Christian Steinmetz, MIT License;
- [julius](https://github.com/adefossez/julius) (`unfold`),
  Copyright (c) 2020 Alexandre Défossez, MIT License.

The MIT License text of these projects is the same as in `LICENSE` in this
directory, with their copyright lines above.
