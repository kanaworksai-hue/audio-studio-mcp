# Local Japanese speech with Irodori-TTS

Audio Studio MCP can read Japanese text aloud on your own computer with [Irodori-TTS v5 Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) and its Semantic-DACVAE-Japanese-32dim codec. Use it for narration, character lines and game dialogue. The voice can come from a short description (a voice caption), from a voice you saved earlier, or from reference audio of a speaker who agreed to it. On Apple Silicon the model runs on an MLX port; on Windows it runs on PyTorch with an NVIDIA CUDA GPU. Nothing is sent to a cloud service and no API key is needed.

Speech is optional and installed separately from Stable Audio 3 and YuE2. The Speech tab in the Web UI and the `generate_speech` and `voices` MCP tools share the same model, saved voices and output folder.

The model is made for Japanese. It accepts English text, but English quality is noticeably lower.

## Install and accept the terms

Use the same Audio Studio environment and data directory (`AUDIO_STUDIO_HOME`) you use for generation. If you installed Audio Studio with `uvx`, run the matching command. First check what is installed and which precision Auto picks for this machine:

```sh
# macOS (Apple Silicon)
uvx --python 3.11 audio-studio-mcp speech-setup --check

# Windows (NVIDIA GPU)
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp speech-setup --check
```

Then run the same command without `--check`. Setup prints the model's ethical restrictions and asks `Accept these terms? [yes/NO]`. Type `yes` to download and install. From the source checkout, run `uv run audio-studio-mcp speech-setup`.

The terms are the ethical restrictions from the Irodori-TTS v5 Small model card:

1. Do not clone or impersonate an individual's voice without their explicit consent.
2. Do not create deepfakes or synthetic speech intended to mislead or spread misinformation.
3. A voice generated from text or captions may coincidentally resemble a real person. Such resemblance is probabilistic. The model was not trained to reproduce specific people.
4. The developers assume no liability for misuse. Users are responsible for compliance with applicable laws and regulations in their jurisdiction.

`--accept-terms` installs without the prompt, for example in a script, after the user has read and accepted the printed terms. An AI agent must not accept the terms on the user's behalf: it should run `--check`, show the user the terms, and add `--accept-terms` only after the user says they accept them. Without a terminal and without `--accept-terms`, setup stops with `Installation requires acceptance by the user.`

Setup downloads pinned revisions of [Aratako/Irodori-TTS-v5-Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/tree/4d96f8a7c51ae62c70b89ee34b735e521eb074c6) (model and tokenizer) and [Aratako/Semantic-DACVAE-Japanese-32dim](https://huggingface.co/Aratako/Semantic-DACVAE-Japanese-32dim/tree/47376ee24834d7a05a48ebabfe3cde29b3c5e214) (codec) through the Hugging Face cache, checks the SHA-256 of every file and copies the verified files into its install folder. The downloads are about 5.2 GB. Because the install folder keeps its own copy next to the Hugging Face cache, and the Mac 16-bit and 8-bit tiers are converted into an extra file each, plan for roughly 11–14 GB of free disk. Running setup again is safe: verified files are kept.

The install records the accepted terms and the file checksums for each platform and precision. If a later version changes the terms or the pinned files, generation asks you to run setup again.

Speech needs an Apple Silicon Mac or Windows with an NVIDIA CUDA GPU. Linux and Intel Macs are not supported for speech.

## Precision

| Precision | Apple Silicon (MLX) | Windows (CUDA) | Use it for |
| --- | --- | --- | --- |
| `fp32` | Original weights | Original weights | Full precision |
| `16bit` | 16-bit weights, converted locally by setup | 16-bit weights | Finished work. Auto's choice on most machines |
| `8bit` | 8-bit linear layers, converted locally by setup | Not available | Drafts or limited memory |

**Auto** picks `8bit` on a Mac with less than 16 GB of installed memory, and `16bit` on every other Mac and on Windows. Set `AUDIO_STUDIO_SPEECH_PRECISION` (`auto`, `fp32`, `16bit` or `8bit`) to change the default, or pass `precision` to a tool call. Setup prepares only the tiers you ask for. Use `--precision` with one or more tiers to prepare others, for example `speech-setup --precision 16bit 8bit`. A call that asks for a tier that isn't installed fails with the setup command to run.

## Memory and time

`speech-setup --check` prints these rough figures for 60 seconds of speech. They were measured on an Apple M6 Mac and on an RTX 3060 12 GB, and vary with hardware and text.

| Platform | Precision | Memory | Time for 60 s of speech |
| --- | --- | --- | --- |
| Apple Silicon | `fp32` | ~3.4 GB worker memory | ~40 s |
| Apple Silicon | `16bit` | ~2.7 GB worker memory | ~25 s |
| Apple Silicon | `8bit` | ~1.9 GB worker memory | ~25 s |
| Windows CUDA | `fp32` | ~7.8 GB VRAM | ~20 s |
| Windows CUDA | `16bit` | ~5.5 GB VRAM | ~10 s |

The first call after a start or an idle unload also loads the model. Warnings appear in setup output and in the tool result's `warnings` when a Mac has less than 16 GB and you choose a tier other than `8bit`, or when a GPU has less than 8 GB (`fp32`) or 6 GB (`16bit`) of VRAM. Generation still runs.

Speech, Stable Audio 3 and YuE2 take turns on the GPU. Loaded Stable Audio 3 models are freed before speech runs, and a song frees the speech model before it starts. The speech model is also freed after `AUDIO_STUDIO_IDLE_UNLOAD_MIN` idle minutes (default 10) or by `unload_models`. On a Mac the model runs in a separate worker process.

## Generate speech

Open **Speech** in the Web UI, or call `generate_speech` with arguments like these:

~~~json
{
  "text": "[calm, measured narration] 雨上がりの坂道を、ゆっくりと上っていく。<whisper>ここだけの話です。</whisper>",
  "voice_caption": "落ち着いた低めの声の女性ナレーター",
  "style_caption": "やさしく、少しゆっくり",
  "variations": 2,
  "seed": 1234,
  "title": "opening narration"
}
~~~

**generate_speech**

- `text` (required): the Japanese text. Start it with an English delivery tag (see [Writing tips](#writing-tips)).
- The voice, at most one of:
  - `voice`: the name of a saved voice.
  - `reference_audio`: a path or a list of paths to audio of a speaker who gave explicit consent, up to 120 seconds in total.
  - `voice_caption`: a description of the voice, in Japanese.

  With none of them, the model chooses the voice, and it changes with the seed.
- `style_caption`: how to speak, in Japanese. Works with any voice source.
- `variations`: 1–4 versions, with seeds `seed, seed+1, …`.
- `seed`: omit it or use `-1` for a random seed. The seed is saved with each file.
- `precision`: `auto`, `fp32`, `16bit` or `8bit` (Mac only). Default: `AUDIO_STUDIO_SPEECH_PRECISION`, or Auto.
- `title`: a short name for the file. Without it the file is named after the time, the text and the seed.
- `replay_from`: a speech WAV or its `.json` sidecar in the output folder. See [Replay](#replay).

The result lists `candidates` (path, metadata path, seed and length of each version), the precision used, the model revision, `replay_from` for the first version and any `warnings`.

Sampling settings are fixed: 40 steps and the upstream guidance scales. They are recorded in each sidecar.

**voices**

- `action: "save"` with `name` and `reference_audio`: encodes the audio once and saves it as a reusable voice. Generated WAVs work too, so a voice you designed with a caption can be kept for later lines. A name that already exists is rejected; delete it first to replace it. `precision` selects the model tier that encodes the audio.
- `action: "list"`: the saved voice names.
- `action: "delete"` with `name`.

Names are 1–120 printable characters, Japanese included.

## Writing tips

- **Start with an English delivery tag** in square brackets, such as `[calm, measured narration]`, `[cheerful, energetic announcer]` or `[tired, quiet monologue]`. Without one, speech tends to come out flat.
- **Mark a short span** with paired range tags: `<whisper>`, `<emphasis>`, `<soft>`, `<fast>`, `<slow>`, `<stress>` and `<forceful>`. For example `<whisper>ここだけの話です。</whisper>`. Close every tag you open.
- **Write `voice_caption` and `style_caption` in Japanese**, for example `明るく張りのある若い男性の声` and `ささやくように、ゆっくり`.
- **Fix readings** with kana, or with ruby: `｜漢字《よみ》` (a half-width `|` also works) is read as the reading in `《》`. Spell out tricky counters, names and fractions when exact pronunciation matters.
- **Text clean-up:** `¥1,980` is read as `1,980円`, and runs of full-width `ｗ` (laughter shorthand) are dropped.
- **Lines and paragraphs:** a line break starts a new paragraph. Keep each tagged span shorter than about 20 seconds of speech.
- Results vary with the seed. Ask for 2–4 versions and keep the best.

The server also sends these rules to the client in its instructions, so an assistant writes the tags for you when you ask in plain language.

## Saved voices and consent

Reference audio is converted to mono 48 kHz and normalized to −16 LUFS before it is encoded, so the recording level matters less. A saved voice stores only these encoded codec latents, not the original audio, so later calls skip the encoding step. References must not be silent and may total at most 120 seconds. Saved voices belong to the codec revision they were made with; after a codec update, save them again.

Use reference audio and saved voices only with the explicit consent of the person whose voice it is. The Web UI asks you to confirm consent before it uses reference audio. A voice designed from a caption is not a copy of anyone, but it can resemble a real person by chance. Do not use generated speech to mislead people. Upstream Irodori-TTS adds an inaudible SilentCipher watermark in its own app; Audio Studio leaves that component out, so files from Audio Studio are not watermarked. Tell your listeners when speech is synthetic where they could mistake it for a real recording.

## Long text

Long text is generated in pieces and joined into one file. Paragraphs are split at line breaks. The first sentence is generated on its own; the rest of each paragraph is split into pieces of up to about 24 seconds, by the model's own duration estimate, preferring sentence ends and commas. A range-tagged span is never split. Each piece continues from the audio of the piece before it, so the voice and pacing carry over. The sidecar lists the pieces under `segments`.

## Replay

Call `generate_speech` with only `replay_from` set to a speech WAV (or its `.json`) in the output folder. Replay reuses the recorded text, voice source, captions, seed and precision, and makes one version. It needs the same model revision, and a saved voice or reference files that are unchanged since the recording; otherwise it stops with an error. The Web UI offers replay on each speech result and in the Library.

## Output

Each version is a 48 kHz 24-bit mono WAV in the output folder (`~/AudioStudio`, `outputs/` in a source install, or `AUDIO_STUDIO_OUTPUT_DIR`), with a `.json` sidecar next to it. The sidecar has `"kind": "speech"` and records the text, voice name or reference paths and their fingerprint, captions, seed, precision, backend, model and codec revisions, sampling settings, pieces and length. Loudness is not normalized; use `process_audio` or the export form to normalize or convert the file for a game or video.

## Web UI

The **Speech** tab sits next to Songs. Enter Japanese text (example chips help you start), then choose the voice source:

- **Describe a voice**: a voice caption.
- **Saved voice**: one of your saved voices.
- **Reference audio**: a file from the output folder. Confirm the consent checkbox before generating.

You can add a style caption and choose the precision (Auto, FP32, 16-bit, and 8-bit on a Mac). Advanced settings hold the seed and the file name, and you can make 1–4 versions. A result can be saved as a reusable voice, exported, or replayed. The Library has a Speech filter and replays speech with its recorded seed and precision. In MCP Apps clients, `generate_speech` results also appear in the in-chat player. If speech is not installed yet, the tab shows the `speech-setup` command to copy.

## Files and folders

| What | Where |
| --- | --- |
| Model, tokenizer and codec | `AUDIO_STUDIO_HOME/speech/<model revision>/` |
| Converted Mac tiers | `model-16bit.safetensors` and `model-8bit.safetensors` in the same folder |
| Accepted terms and checksums | `<platform>-<precision>.json` in the same folder |
| Saved voices | `AUDIO_STUDIO_HOME/speech/voices/` |
| Downloads | The Hugging Face cache |
| Generated speech | The output folder |

`AUDIO_STUDIO_HOME` defaults to `~/Library/Application Support/audio-studio-mcp` on macOS and `%LOCALAPPDATA%\audio-studio-mcp` on Windows. Clients that share it share the speech install and the saved voices.

## Troubleshooting

| Message | What to do |
| --- | --- |
| `Speech 16bit is unavailable (...). Run speech-setup --precision 16bit.` | That tier isn't installed, or its files changed. Run the setup command for your platform with that precision. |
| `Installation requires acceptance by the user.` | Run setup in a terminal and answer `yes`, or add `--accept-terms` after the user has accepted the printed terms. |
| `SHA-256 mismatch for ...` | Run setup again to download a clean copy. |
| `Speech requires an Apple Silicon Mac or Windows with CUDA.` | Speech doesn't run on this platform. |
| `The speech worker stopped unexpectedly. Retry with a lower precision.` | The Mac worker ran out of memory or crashed. Close other apps or use `8bit`. |
| `Choose only one of voice, reference_audio and voice_caption.` | Use one voice source per call. |
| `Use nonempty references totaling at most 120 seconds.` / `Reference is below the loudness gate.` | Shorten the references, or use a recording that isn't silent or nearly silent. |
| `Unsupported scope`, `Unmatched scope` or `Unclosed scope` | Use only the range tags listed above, and close each one. |
| `out_of_range: indivisible speech span ...` | A tagged span or a sentence without punctuation is too long for one piece. Shorten it or add punctuation. |
| `Saved voice uses a different codec. Save the voice again.` | Save the voice again from its original audio. |
| `The speaker reference has changed since this recording.` / `Replay requires a speech output from this model revision.` | Replay can't reproduce this file. Restore the original voice or reference files, or generate it again. |

`speech-setup --check` exits with status 1 when the device isn't available or a selected tier isn't installed and verified.

## Licenses and credits

- **Irodori-TTS:** the inference code in `src/audio_studio_mcp/speech/irodori/` is derived from [Irodori-TTS](https://github.com/Aratako/Irodori-TTS), © 2026 Aratako, MIT License. Only the inference path is included; see its `NOTICE.md` and `LICENSE`. The MLX backend in `src/audio_studio_mcp/speech/` implements the same inference path. The loudness helpers follow [descript-audiotools](https://github.com/descriptinc/audiotools), [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) and [julius](https://github.com/adefossez/julius) (MIT).
- **Irodori-TTS v5 Small weights:** [Aratako/Irodori-TTS-v5-Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md), MIT, with the ethical restrictions above. Downloaded by `speech-setup`, not distributed here.
- **DACVAE:** the codec modules in `src/audio_studio_mcp/speech/dacvae/` are derived from [DACVAE](https://github.com/facebookresearch/dacvae), © Meta Platforms, Inc. and affiliates, Apache License 2.0; see its `NOTICE` and `LICENSE`.
- **Semantic-DACVAE-Japanese-32dim weights:** [Aratako/Semantic-DACVAE-Japanese-32dim](https://huggingface.co/Aratako/Semantic-DACVAE-Japanese-32dim/tree/47376ee24834d7a05a48ebabfe3cde29b3c5e214), MIT. Downloaded by `speech-setup`, not distributed here.
- **Thanks to [speech.cpp](https://github.com/nyosegawa/speech.cpp)** (MIT) for design ideas: the voice cache, −16 LUFS references and paragraph-wise continuation. Audio Studio does not use its code.
