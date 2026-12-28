<div align="center">

<img src="docs/assets/banner-en.jpg" alt="Audio Studio MCP: songs with vocals, BGM and sound effects generated locally for MCP clients" width="820">

<p>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-6b4dff?style=flat-square"></a>
  <img alt="macOS Apple Silicon" src="https://img.shields.io/badge/macOS-Apple_Silicon-111?style=flat-square&logo=apple">
  <img alt="Windows NVIDIA GPU" src="https://img.shields.io/badge/Windows-NVIDIA_GPU-76b900?style=flat-square&logo=nvidia&logoColor=white">
  <a href="https://modelcontextprotocol.io"><img alt="MCP server" src="https://img.shields.io/badge/MCP-server-19b8d6?style=flat-square"></a>
  <img alt="Python 3.10 to 3.13" src="https://img.shields.io/badge/python-3.10–3.13-3776ab?style=flat-square&logo=python&logoColor=white">
  <a href="https://github.com/kanaworksai-hue/audio-studio-mcp/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/kanaworksai-hue/audio-studio-mcp/tests.yml?style=flat-square&label=tests"></a>
  <a href="https://github.com/kanaworksai-hue/audio-studio-mcp/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/kanaworksai-hue/audio-studio-mcp?style=flat-square&logo=github&label=stars&color=f5c518"></a>
</p>

<p><a href="https://github.com/kanaworksai-hue"><img src="docs/brand/kanaworks-mark.png" height="22" alt="" align="absmiddle"></a>&nbsp;<a href="https://github.com/kanaworksai-hue"><b>A KanaWorks_AI project</b></a></p>

**English** | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Español](README.es.md)

<!-- mcp-name: io.github.kanaworksai-hue/audio-studio-mcp -->

[🎧 Listen to samples](https://kanaworksai-hue.github.io/audio-studio-mcp/) · [Quick start](#-quick-start) · [Tools](#-tools) · [Web UI](#-web-ui) · [FAQ](#-faq) · [⭐ Star](#-like-it-star-it)

</div>

**Audio Studio MCP** gives Claude Code, Claude Desktop, Cursor and any other [MCP](https://modelcontextprotocol.io) client a sound studio that runs on your own Mac or Windows PC. Ask for background music or a sound effect in plain language; the model generates it locally with [Stable Audio 3](https://github.com/Stability-AI/stable-audio-3). Then it can loop it, normalize the loudness and export it for your game engine or video editor. There is no cloud service and no API key, and generating doesn't cost anything.

To make a song with vocals, give YuE2 your lyrics and a musical style. The optional model generates vocals and accompaniment on your computer.

For Japanese narration and dialogue, the optional Irodori-TTS model reads your text aloud in a voice you describe, a voice you saved, or the voice of a speaker who agreed to it.

<p align="center">
  <img src="docs/assets/demo-en.png" alt="A real Claude Code session: one request produces two lo-fi BGM candidates and a seamless OGG loop for Godot" width="820">
  <br><sub>A real session, shortened. Claude picked a loop length of exactly 11 bars so the beat stays in time when it repeats.</sub>
</p>

## ✨ Highlights

<table>
<tr>
<td align="center" width="25%"><img src="docs/assets/icon-generate.png" width="72" alt=""><br><b>Generate</b><br><sub>BGM, instrument loops and sound effects from one sentence, 1–4 candidates per call</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-edit.png" width="72" alt=""><br><b>Edit</b><br><sub>Re-style a whole clip, regenerate a time range, or extend a track</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-process.png" width="72" alt=""><br><b>Finish</b><br><sub>Seamless loops, fades, loudness (LUFS), 48 kHz WAV / OGG / FLAC</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-local.png" width="72" alt=""><br><b>Local</b><br><sub>Runs on Apple Silicon (MLX) or an NVIDIA GPU (PyTorch). Nothing is uploaded</sub></td>
</tr>
</table>

- **Listen in the chat:** in Claude Desktop and other clients with MCP Apps, results show up as a player in the conversation. Compare versions, export, or ask for more without opening a file. See [Listen in the chat](#-listen-in-the-chat).
- **Japanese speech:** narration, character lines and game dialogue in Japanese with Irodori-TTS v5, locally on MLX or CUDA. Describe a voice, save it and reuse it. See the [speech guide](docs/speech-generation.md).
- **Reproducible:** every file gets a `.json` sidecar with its prompt, seed and settings.
- **Prompting built in:** the server teaches the client the official Stable Audio 3 prompt format, so a request like "make it sound like a creaky door" becomes a prompt the model understands.
- **Same output as upstream:** on a Mac, results for the same seed are bit-for-bit identical to the official `sa3` CLI. On Windows it calls the official Stable Audio 3 PyTorch API.

## 🎧 Hear it

### Vocal song samples

- [English vocal · Porch Light at Dawn](https://kanaworksai-hue.github.io/audio-studio-mcp/#porch_light_at_dawn)
- [Japanese vocal · 雨上がりの坂道](https://kanaworksai-hue.github.io/audio-studio-mcp/#ameagari_no_sakamichi)

### Instrumental music and sound effects

The instrumental and sound effect samples in the table were generated with Stable Audio 3 on an M1 Mac without manual editing. **[Open the sample page →](https://kanaworksai-hue.github.io/audio-studio-mcp/)**

| | Sample | Prompt |
|---|---|---|
| <img src="docs/samples/lofi_cafe.svg" width="200" alt=""> | [**Lo-fi cafe**](https://kanaworksai-hue.github.io/audio-studio-mcp/#lofi_cafe)<br><sub>music · 30 s · 85 BPM</sub> | Lo-fi hip-hop chill track with mellow electric piano, soft vinyl crackle, low-pass filtered drums… |
| <img src="docs/samples/epic_orchestral.svg" width="200" alt=""> | [**Epic orchestral**](https://kanaworksai-hue.github.io/audio-studio-mcp/#epic_orchestral)<br><sub>music · 30 s</sub> | Epic cinematic orchestral trailer music with thundering taiko drums, soaring French horns… |
| <img src="docs/samples/chiptune_adventure.svg" width="200" alt=""> | [**Chiptune adventure**](https://kanaworksai-hue.github.io/audio-studio-mcp/#chiptune_adventure)<br><sub>music · 20 s · 150 BPM</sub> | Upbeat 8-bit chiptune adventure theme with a bright square wave lead… |
| <img src="docs/samples/glass_shatter.svg" width="200" alt=""> | [**Glass shatter**](https://kanaworksai-hue.github.io/audio-studio-mcp/#glass_shatter)<br><sub>sfx · 3 s</sub> | source: glass bottle · action: shattering on impact · material: thick green glass · space: concrete floor |
| <img src="docs/samples/rain_thunder.svg" width="200" alt=""> | [**Rain & thunder**](https://kanaworksai-hue.github.io/audio-studio-mcp/#rain_thunder)<br><sub>sfx · 12 s</sub> | source: heavy rain and distant thunder · space: outdoor forest at night, wide stereo |
| <img src="docs/samples/synthwave_drive_extended.svg" width="200" alt=""> | [**Synthwave, extended**](https://kanaworksai-hue.github.io/audio-studio-mcp/#synthwave_drive_extended)<br><sub>edit · 20 s → 40 s</sub> | `edit_audio` continue: a 20-second track extended to 40 seconds |

MP3s are in [`docs/samples/`](docs/samples), with prompts and seeds in [`samples.json`](docs/samples/samples.json).

## 🧭 How it works

```mermaid
flowchart LR
    U["You<br/>“make a cozy cafe BGM”"] --> C["Claude Code · Desktop<br/>Cursor · any MCP client"]
    C -- "MCP" --> S["audio-studio-mcp<br/>generate · edit · process<br/>generate_song · generate_speech"]
    S --> M["Stable Audio 3<br/>MLX on Apple Silicon<br/>PyTorch on NVIDIA GPUs"]
    S --> Y["YuE2<br/>Metal / CUDA"]
    S --> I["Irodori-TTS<br/>MLX / CUDA"]
    M --> F["WAV / OGG / FLAC + .json<br/>ready for game & video"]
    Y --> F
    I --> F
```

## 🚀 Quick start

You need [uv](https://docs.astral.sh/uv/) 0.9.20 or newer and [ffmpeg](https://ffmpeg.org). There is nothing to clone: `uvx` downloads and runs the published package.

The setup below installs Stable Audio 3 for instrumental audio and effects. For vocals, run `song-setup` as shown in the [YuE2 setup guide](docs/song-generation.md#install-when-needed). For Japanese speech, run `speech-setup` (see [below](#optional-enable-japanese-speech)).

| | macOS | Windows |
|---|---|---|
| **Hardware** | Apple Silicon (M1 or later), 16 GB RAM recommended | NVIDIA GPU with 8 GB of VRAM or more and a current driver. Tested on an RTX 3060 12 GB |
| **Disk** | About 8 GB (model ~6.9 GB) | About 14 GB (model ~10.4 GB, PyTorch) |
| **uv and ffmpeg** | `brew install uv ffmpeg` | `winget install astral-sh.uv` and `winget install Gyan.FFmpeg` |
| **Model license** | Nothing to do | Needs a free [Hugging Face](https://huggingface.co) account: open [stabilityai/stable-audio-3-medium](https://huggingface.co/stabilityai/stable-audio-3-medium) and accept the license once |

**1. Set it up once, in a terminal.** This checks your computer, fetches the official Stable Audio 3 runtime at a tested commit, tells you how big the model download is and asks before downloading it. Running it again is safe; finished downloads are kept.

```bash
# macOS
uvx --python 3.11 audio-studio-mcp setup
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp setup
```

`--torch-backend cu126` makes uv install the CUDA build of PyTorch (PyPI only has the CPU build for Windows), and `--python 3.11` keeps uv away from a Python that PyTorch doesn't support yet. If uvx answers `unexpected argument '--torch-backend'`, your uv is too old: update it with `winget upgrade astral-sh.uv` (or `uv self update`). On Windows, if you aren't logged in to Hugging Face yet, setup prints the steps: accept the license on the model page, then log in **in your own terminal** with `uvx --from huggingface_hub hf auth login` and run setup again.

Setup downloads the **medium** model. For the small, fast models add `--model sm-music`, `--model sm-sfx` or `--model all`, and set `AUDIO_STUDIO_SA3_MODEL` in your client config (see [Configuration](#️-configuration)).

**2. Register it with your MCP client.** Use the same command without `setup`:

```bash
# Claude Code, macOS
claude mcp add --scope user audio-studio -- uvx --python 3.11 audio-studio-mcp
# Claude Code, Windows
claude mcp add --scope user audio-studio -- uvx --python 3.11 --torch-backend cu126 audio-studio-mcp
```

<details>
<summary><b>Claude Desktop, Codex, VS Code, Cursor and other clients</b></summary>

On Windows, add `"--torch-backend", "cu126"` after `"3.11"` in each example below.

**Claude Desktop** (`claude_desktop_config.json`), **Cursor** (`.cursor/mcp.json`) and most other clients:

```json
{
  "mcpServers": {
    "audio-studio": {
      "command": "uvx",
      "args": ["--python", "3.11", "audio-studio-mcp"]
    }
  }
}
```

If the client says it can't find `uvx`, put its full path in `command` (`which uvx` on macOS, `where uvx` on Windows). Restart Claude Desktop after editing.

**Codex** (`~/.codex/config.toml`). Codex waits only 10 seconds for a server to start and 60 seconds for a tool call by default; long tracks need more:

```toml
[mcp_servers.audio-studio]
command = "uvx"
args = ["--python", "3.11", "audio-studio-mcp"]
startup_timeout_sec = 60
tool_timeout_sec = 900
```

**VS Code** (`.vscode/mcp.json`, or **MCP: Open User Configuration**):

```json
{
  "servers": {
    "audio-studio": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--python", "3.11", "audio-studio-mcp"]
    }
  }
}
```
</details>

Generated files go to `~/AudioStudio` (set `AUDIO_STUDIO_OUTPUT_DIR` to change it). uvx keeps the version it installed; to update, run `uv cache clean audio-studio-mcp` and then setup again.

### Optional: enable vocal songs

Audio Studio MCP 1.3.0 or later can set up YuE2 independently of Stable Audio 3. The Q4_0 and Q8_0 weights follow the YuE2 model terms. On macOS, use Apple Silicon and Xcode with the Metal compiler. On Windows x64, use a supported NVIDIA CUDA GPU. See the [YuE2 setup guide](docs/song-generation.md#install-when-needed) for compatible drivers, model terms, and download sizes.

```bash
# macOS
uvx --python 3.11 audio-studio-mcp song-setup
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp song-setup
```

Run the command for your platform and review the model terms at the prompt. Add `--check` to inspect the YuE2 runtime, weights and device readiness without downloading. Use the existing MCP registration for both models.

### Optional: enable Japanese speech

Japanese speech uses Irodori-TTS v5 Small (MIT) on Apple Silicon or on Windows with an NVIDIA CUDA GPU. It doesn't need Stable Audio 3 or YuE2. First check the machine and the installed files without downloading:

```bash
# macOS
uvx --python 3.11 audio-studio-mcp speech-setup --check
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp speech-setup --check
```

Then run the same command without `--check`. Setup prints the model's ethical restrictions and installs only after you type `yes`. Downloads are about 5.2 GB. Auto picks 16-bit, or 8-bit on a Mac with less than 16 GB of memory; add `--precision` to choose (`fp32`, `16bit`, or `8bit` on a Mac). See the [speech guide](docs/speech-generation.md) for precision, memory and disk. Use the existing MCP registration.

> [!IMPORTANT]
> The model card of [Irodori-TTS v5 Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) sets four ethical restrictions, and setup asks you to accept them:
> 1. Do not clone or impersonate anyone's voice without their explicit consent.
> 2. Do not create deepfakes or synthetic speech meant to mislead or spread misinformation.
> 3. A voice generated from text or captions may resemble a real person by chance. The model was not trained to reproduce specific people.
> 4. The developers assume no liability for misuse. You are responsible for following the laws where you live.

> [!TIP]
> **Let your agent install it.** Paste this into Claude Code:
> *"Install the Audio Studio MCP server (https://github.com/kanaworksai-hue/audio-studio-mcp) by following its README, including the notes for AI agents."*
>
> If you want songs with vocals or Japanese speech, mention that in your request.
>
> **Notes for AI agents:**
> - Install Stable Audio 3 with the platform's `setup -y` command when the user needs instrumental BGM or sound effects. Allow time for the model download.
> - On Windows the Stable Audio 3 weights are gated and need the user's own Hugging Face login. If setup stops with the login steps, pass them on to the user and wait until they say they are done, then run setup again. Never ask the user to paste their token into the chat.
> - For vocals, run the platform's `song-setup` command with `--check` first. If YuE2 needs installation, show the user the model terms and download size. In a non-interactive session, add `--accept-license` only after the user accepts the YuE2 terms. Run `--check` again after installation.
> - For Japanese speech, run the platform's `speech-setup` command with `--check` first. If it isn't installed, show the user the terms that `speech-setup` prints and the download size. Never accept the terms on the user's behalf: add `--accept-terms` only after the user has read them and said they accept. Run `--check` again after installation.
> - Register the MCP server once for any of these setups. Use `generate_audio` for BGM and sound effects. Use `generate_song` with the original lyrics and a style for vocals, then poll `song_status` with the returned job ID until it reports `done`, `error` or `cancelled`. The WAV is available on `done`. Use `generate_speech` for Japanese speech, starting the text with an English delivery tag such as `[calm, measured narration]`.

### Alternative: install from source

The install scripts from earlier versions still work. They clone the repository, put the runtime in `vendor/` and the audio in `outputs/` inside it, and run from `.venv/`.

#### macOS (Apple Silicon)

**Requirements:**

- Apple Silicon Mac (M1 or later), 16 GB RAM recommended
- About 8 GB of disk (model ~6.9 GB)
- `git` and [`ffmpeg`](https://ffmpeg.org) (`brew install ffmpeg`)

```bash
git clone https://github.com/kanaworksai-hue/audio-studio-mcp.git
cd audio-studio-mcp
./install.sh
```

The installer sets up [`uv`](https://docs.astral.sh/uv/) if needed, clones the official Stable Audio 3 runtime into `vendor/` at a tested commit, creates `.venv/`, and downloads the **medium** model (1.4B, ~6.9 GB) from [Hugging Face](https://huggingface.co/stabilityai/stable-audio-3-optimized). It finishes by printing the exact command to register the server:

```bash
claude mcp add --scope user audio-studio -- /path/to/audio-studio-mcp/.venv/bin/audio-studio-mcp
```

#### Windows (NVIDIA GPU)

**Requirements:**

- 64-bit Windows 10 or 11 with an NVIDIA GPU (8 GB of VRAM or more) and a current driver. Tested on an RTX 3060 12 GB
- About 14 GB of disk for the model and PyTorch
- `git` (`winget install Git.Git`) and [`ffmpeg`](https://ffmpeg.org) (`winget install Gyan.FFmpeg`)
- A free [Hugging Face](https://huggingface.co) account. The PyTorch weights are gated: open [stabilityai/stable-audio-3-medium](https://huggingface.co/stabilityai/stable-audio-3-medium) and accept the license once

```powershell
git clone https://github.com/kanaworksai-hue/audio-studio-mcp.git
cd audio-studio-mcp
powershell -ExecutionPolicy Bypass -File install.ps1
```

The installer does the same steps as on macOS, but installs PyTorch with CUDA and downloads the official PyTorch checkpoint of the **medium** model (~10.4 GB). If you aren't logged in to Hugging Face yet, it asks for an access token with read permission ([create one here](https://huggingface.co/settings/tokens)). When it runs without a console (for example, started by an AI agent), it never asks: it prints the steps to log in and stops, and you re-run it after logging in. It finishes by printing the command to register the server:

```powershell
claude mcp add --scope user audio-studio -- "C:\path\to\audio-studio-mcp\.venv\Scripts\audio-studio-mcp.exe"
```

Flash Attention is not needed. Without it, the runtime falls back to PyTorch's built-in attention.

<details>
<summary><b>Claude Desktop, Cursor and other clients</b></summary>

Add this to `claude_desktop_config.json`, `.cursor/mcp.json` or your client's MCP config:

```json
{
  "mcpServers": {
    "audio-studio": {
      "command": "/path/to/audio-studio-mcp/.venv/bin/audio-studio-mcp"
    }
  }
}
```

On Windows the command is `C:\\path\\to\\audio-studio-mcp\\.venv\\Scripts\\audio-studio-mcp.exe` (backslashes doubled in JSON).
</details>

<details>
<summary><b>Installer options</b></summary>

| macOS | Windows | Effect |
|---|---|---|
| `--model all` | `-Model all` | Also download the small, fast `sm-music` and `sm-sfx` models (+2.6 GB on macOS, +7 GB on Windows) |
| `--skip-weights` | `-SkipWeights` | Don't download now; the first generation downloads them |
| `-y` | `-Yes` | Install `uv` without asking |

On macOS, downloads are anonymous; logging in with `hf auth login` raises Hugging Face's rate limit. On Windows, the PyTorch weights are gated: accept the license on each model page you download ([medium](https://huggingface.co/stabilityai/stable-audio-3-medium), [small-music](https://huggingface.co/stabilityai/stable-audio-3-small-music), [small-sfx](https://huggingface.co/stabilityai/stable-audio-3-small-sfx)) and log in.
</details>

Then just ask:

- "Make a 60-second lo-fi BGM loop at 85 BPM for a cafe scene, give me 3 candidates."
- "I need a heavy wooden door slamming in a stone hallway. Export it as OGG for Godot."
- "Extend this track to 90 seconds and normalize it to −16 LUFS."
- "Read this shop announcement in Japanese in a bright, friendly female voice. Give me 2 versions."

## 🧰 Tools

| Tool | What it does |
|---|---|
| `generate_audio` | Text to BGM, instrument loop/stem or sound effect. 1–4 candidates per call, `bpm`, structured SFX fields |
| `generate_song` | Generate vocals and accompaniment from lyrics and a style with YuE2 |
| `song_status` | Check a song job’s progress and retrieve the result |
| `cancel_song` | Cancel a queued or running song job |
| `generate_speech` | Japanese speech from text with Irodori-TTS: a saved voice, consented reference audio or a voice caption, an optional style caption, 1–4 versions, replay |
| `voices` | Save a voice from consented audio (generated WAVs work too), list saved voices or delete one |
| `edit_audio` | `variation` (re-style the whole clip), `inpaint` (regenerate a time range), `continue` (extend). 1–4 candidates |
| `process_audio` | Trim → trim silence → mono → resample / loudness → seamless loop → fades → peak normalize or ceiling → WAV / OGG / FLAC. Never modifies the input |
| `unload_models` | Free the model memory right away |

<details>
<summary><b>Parameter notes</b></summary>

- **`audio_type`**: `music` / `instrument` / `sfx` / `raw`. The server adds the prefix the model was trained with (`TrackType: Music, VocalType: Instrumental,` …). Without the SFX prefix, sound effects often come out as music.
- **`variations`**: 1–4 candidates with seeds `seed, seed+1, …`. Use `seed: -1` or leave it out for a random seed.
- **`sound_source` / `sound_action` / `sound_material` / `sound_space`**: describe a sound effect by what makes it, how it evolves, its texture and the space it is in.
- **`peak_ceiling_db`** (default −1): a safety ceiling. Louder peaks are turned down and quieter audio is never boosted. Use `process_audio` to normalize.
- **`process_audio` normalization**: `peak` is common for SFX. `loudness` normalizes to a target LUFS: −14 for streaming/video, −16 for game BGM, −23 for broadcast.

- **`generate_speech`**: start `text` with an English delivery tag such as `[calm, measured narration]`. Use one of `voice`, `reference_audio` or `voice_caption`. `precision` is `auto`, `fp32`, `16bit` or `8bit` (Mac only). Details in the [speech guide](docs/speech-generation.md#generate-speech).

Generated files are 44.1 kHz 24-bit stereo WAV (speech: 48 kHz 24-bit mono WAV), written to the output folder (`~/AudioStudio`, or `outputs/` in a source install; see `AUDIO_STUDIO_OUTPUT_DIR`). Each one has a `<name>.json` next to it. Processed files keep the original generation info under `source`.
</details>

## 🌐 Web UI

Prefer clicking to chatting? The same server comes with a local web page. Generate BGM, sound effects, songs and Japanese speech, compare the candidates, edit them (make a variation, replace a part, extend), export them for your game or video, and browse everything you've made in the library.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-generate-en-dark.png">
  <img src="docs/assets/webui-generate-en-light.png" alt="Web UI, Generate page: two versions of a lo-fi track to compare, and a footstep sound effect" width="820">
</picture>
<br><br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-edit-en-dark.png">
  <img src="docs/assets/webui-edit-en-light.png" alt="Web UI, Edit page: a selected part of the waveform will be replaced, with the original and two new versions to compare" width="820">
</picture>
</p>

```bash
uvx --python 3.11 audio-studio-mcp --web 8765
```

Your browser opens http://127.0.0.1:8765/. Add `--no-browser` to start without opening it, or `--preload` to load the model at startup. Press Ctrl+C to stop it. On Windows, add `--torch-backend cu126` after `3.11`. From a source install: `.venv/bin/audio-studio-mcp --web 8765` (Windows: `.venv\Scripts\audio-studio-mcp.exe --web 8765`).

The page and your MCP clients can share one process and one loaded model: the same port also serves MCP at `/mcp`. Register it once and use both at the same time. Requests from the page and from agents wait in one queue.

```bash
claude mcp add --scope user --transport http audio-studio http://127.0.0.1:8765/mcp
```

- Files are written to the output folder (`~/AudioStudio`, `outputs/` in a source install, or `AUDIO_STUDIO_OUTPUT_DIR`). The library shows that folder, and the editor works on the files in it.
- The page is in English, Japanese and Chinese and follows your browser's language. You can change it in the settings.

> [!WARNING]
> The web UI is for your own computer only. It listens on `127.0.0.1` only and has no login. Don't make it reachable from other machines (port forwarding, a reverse proxy or a tunnel): anyone who can open it can use your GPU and write files to your output folder.

### Songs with vocals

The **Songs** tab and the `generate_song` MCP tool can generate vocals and accompaniment from lyrics using the optional YuE2 model on Apple Silicon or Windows x64 with an NVIDIA CUDA GPU. Memory and VRAM readings inform Auto recommendations. You can still try generating with either installed profile. See the [song setup and usage guide](docs/song-generation.md) for the model terms, download sizes, and Auto settings.

### Japanese speech

The **Speech** tab turns Japanese text into speech with the optional Irodori-TTS model. Enter the text (example chips help you start) and choose a voice: **Describe a voice** with a caption, pick a **Saved voice**, or use **Reference audio** from the output folder after confirming the consent checkbox. Add a style caption if you like, choose the precision (Auto, FP32, 16-bit, or 8-bit on a Mac) and make 1–4 versions; the seed and file name are under Advanced. Save a result as a reusable voice, export it, or replay it. The Library has a Speech filter and replays speech with its recorded seed and precision. If speech isn't installed yet, the tab shows the `speech-setup` command to copy. See the [speech guide](docs/speech-generation.md).

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-speech-en-dark.png">
  <img src="docs/assets/webui-speech-en-light.png" alt="Web UI, Speech page: Japanese text with a delivery tag, a described voice and two versions to compare" width="820">
</picture>
</p>

## 💬 Listen in the chat

In clients that support [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview), the results of `generate_audio`, `edit_audio`, `process_audio`, `generate_song` and `generate_speech` appear as a player right in the conversation. You don't have to open the files yourself. A song card shows its progress until the WAV is ready.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/chat-player-en-dark.png">
  <img src="docs/assets/chat-player-en-light.png" alt="In-chat player: three versions of a dungeon loop with waveforms; version 2 is playing, with Use this and Export buttons on each version" width="820">
</picture>
<br><sub>Three versions of a dungeon loop, real model output, shown in the MCP Apps reference host.</sub>
</p>

- **Listen and compare:** waveform, play, pause and seek. Switch versions while one is playing and the next one continues from the same moment. Keys `1`–`9` pick a version, and `0` plays the audio from before an edit.
- **Check loops:** turn on **Loop** and press **Hear the seam** to hear the end run into the start.
- **Pick, export, make more:** **Use this** tells the assistant which version you chose. **Export** saves it for a game or a video with the same presets as the web UI. **2 more versions** runs the same prompt again with the next seeds.
- The player follows the client's language (English, Japanese or Chinese) and its light or dark theme. Nothing leaves your computer: the server sends the player a compressed preview of each file.

| Client | Player |
|---|---|
| Claude Desktop | ✅ |
| VS Code (GitHub Copilot) | ✅ Turn on `chat.mcp.apps.enabled` (experimental) |
| Cursor, Goose and other clients with MCP Apps | ✅ |
| Codex app (desktop) | ✅ |
| Claude Code, Codex CLI and IDE extension, and other clients | Text results, the same as before |
| claude.ai, ChatGPT | ❌ They need a remote server, and this one runs on your computer |

No player, only text? Restart the client after changing its MCP settings. In Claude Desktop, some versions don't show apps from local servers in regular chats ([anthropics/claude-ai-mcp#1069](https://github.com/anthropics/claude-ai-mcp/issues/1069)); an incognito chat shows them. To turn the player off, set `AUDIO_STUDIO_CHAT_PLAYER=off`.

## ⚙️ Configuration

<details>
<summary><b>Environment variables</b></summary>

| Variable | Default | Meaning |
|---|---|---|
| `AUDIO_STUDIO_OUTPUT_DIR` | `~/AudioStudio` (source install: `<repo>/outputs`) | Where audio files are written |
| `AUDIO_STUDIO_IDLE_UNLOAD_MIN` | `10` | Free the models after this many idle minutes (`0` = never) |
| `AUDIO_STUDIO_SA3_MODEL` | `medium` | `medium` (best quality, up to 380 s), `sm-music` or `sm-sfx` (small and fast, up to 120 s) |
| `AUDIO_STUDIO_MLX_CACHE_GB` | `1` | macOS: cap on MLX's buffer cache. Without it, a long generation can leave ~6 GB cached |
| `AUDIO_STUDIO_DEVICE` | `cuda` if available | Windows/Linux: PyTorch device, e.g. `cuda`, `cuda:1` or `cpu` |
| `AUDIO_STUDIO_SA3_DIR` | downloaded by setup (source install: `<repo>/vendor/stable-audio-3`) | Use another stable-audio-3 checkout |
| `AUDIO_STUDIO_HOME` | macOS `~/Library/Application Support/audio-studio-mcp`, Windows `%LOCALAPPDATA%\audio-studio-mcp` | Where setup keeps the Stable Audio 3 runtime (~1 MB). The Stable Audio 3 weights stay in the Hugging Face cache. The Japanese speech model and saved voices are kept here too |
| `AUDIO_STUDIO_BACKEND` | `auto` | `auto`, `sa3-mlx` (Apple Silicon) or `sa3-torch` (PyTorch, NVIDIA) |
| `AUDIO_STUDIO_FFMPEG` | `ffmpeg` on `PATH` | Path to ffmpeg |
| `AUDIO_STUDIO_SPEECH_PRECISION` | `auto` | Japanese speech precision when a call doesn't set one: `auto`, `fp32`, `16bit` or `8bit` (Mac only). Auto picks `16bit`, or `8bit` on a Mac with less than 16 GB of memory |
| `AUDIO_STUDIO_CHAT_PLAYER` | `auto` | [In-chat player](#-listen-in-the-chat): `auto` for clients that announce MCP Apps support, `off` for text only everywhere, `on` also for clients that show MCP Apps without announcing it (clients without MCP Apps then list its helper tool) |

Pass them with `claude mcp add ... -e NAME=value` or in the `env` block of your client config.
</details>

<details>
<summary><b>Share one server between sessions</b></summary>

Each client session normally starts its own server process. Models load on the first call and are freed after the idle timeout. To keep one warm process for every session, run it as a local HTTP server. It only listens on `127.0.0.1`.

```bash
uvx --python 3.11 audio-studio-mcp --http 8765 --preload
claude mcp add --scope user --transport http audio-studio http://127.0.0.1:8765/mcp
```

On Windows, add `--torch-backend cu126` after `3.11`. From a source install, start `.venv/bin/audio-studio-mcp` (Windows: `.venv\Scripts\audio-studio-mcp.exe`) with the same options.

`--web 8765` does the same and adds the [web UI](#-web-ui) on the same port.
</details>

## ⚡ Performance

Medium model on an M1 Mac with 16 GB:

| Task | Time |
|---|---|
| Two 3 s sound effects, cold start | ~13 s |
| 20 s of music, warm | ~10 s (2× real time) |
| Continue to 35 s, incl. loading the encoder | ~27 s |
| 15 s of music with `sm-music`, warm | ~1 s |

Medium model on Windows with an RTX 3060 12 GB:

| Task | Time |
|---|---|
| Two 3 s sound effects, cold start (incl. ~20 s model load) | ~25 s |
| 20 s of music, warm | ~1.3 s |
| Continue to 30 s, warm | ~2.2 s |
| 380 s of music (the maximum), warm | ~15 s |
| 15 s of music with `sm-music`, warm | ~0.7 s |

On a Mac, loaded models use about 5–7 GB of memory. On the RTX 3060, the medium model peaked at about 5.3 GB of VRAM. Models are freed after the idle timeout or by `unload_models`.

Japanese speech uses roughly 2–3.5 GB of memory on a Mac and 5.5–8 GB of VRAM on Windows, depending on the precision. See [Memory and time](docs/speech-generation.md#memory-and-time) in the speech guide.

## 📝 Prompting tips

<details>
<summary><b>From the official Stable Audio 3 prompt guide</b></summary>

1. **English, 1–2 sentences, up to ~45 words.** Avoid vocal words such as vocals, singer or lyrics.
2. **Music:** genre + adjectives → lead instruments → supporting layers → drums/rhythm → mood. Put the tempo in `bpm`.
   > Lo-fi hip-hop chill track with mellow electric piano, soft vinyl crackle, low-pass filtered drums and soft plucked bass for a relaxed, dreamy vibe.
3. **Sound effects:** fill in source, action, material and space.
   > source: glass bottle / action: shattering on impact, fragments scattering / material: thick green glass, sharp bright transient / space: concrete floor, close-up, dry
4. **Match the length to the content:** impacts 1–3 s, actions 3–6 s, ambience 6–15 s+, loops 6–20 s, full tracks 120–300 s (max 380 s).
5. **Timing instructions** like "climax at 15 s" are not followed reliably. Generate first, then use `inpaint` or `continue`.
6. The defaults `steps=8` and `cfg=1.0` are the official settings. For stricter prompt adherence, or to use `negative_prompt`, try `cfg` 3–7 (about 2× slower).
7. Results vary a lot by seed. Ask for 2–4 `variations` and pick the best.

The full guide is also sent to the client as the server's instructions.
</details>

<details>
<summary><b>Japanese speech</b></summary>

1. **Start with an English delivery tag** in square brackets, such as `[calm, measured narration]`. Without one, speech tends to come out flat.
2. **Mark short spans** with paired tags: `<whisper>`, `<emphasis>`, `<soft>`, `<fast>`, `<slow>`, `<stress>` or `<forceful>`, for example `<whisper>ここだけの話です。</whisper>`.
3. **Write voice and style captions in Japanese.**
4. **Fix readings** with kana or ruby: `｜漢字《よみ》`. `¥1,980` is read as `1,980円`. Spell out tricky counters, names and fractions.
5. **Long text** is generated in pieces that continue from each other, split at line breaks and punctuation, and joined into one file.

More in the [speech guide](docs/speech-generation.md#writing-tips).
</details>

## ❓ FAQ

<details>
<summary><b>Does it run on Windows, Linux or Intel Macs?</b></summary>

**Windows:** yes, with an NVIDIA GPU. See [Quick start](#-quick-start).

**Linux:** with an NVIDIA GPU it uses the same PyTorch backend and should work, but it is untested. Use the `cuda` extra: `uvx --python 3.11 --torch-backend cu126 --from "audio-studio-mcp[cuda]" audio-studio-mcp setup`, and log in to Hugging Face as on Windows.

**Intel Macs and AMD GPUs** are not supported.

Japanese speech runs only on Apple Silicon and on Windows with an NVIDIA GPU.
</details>

<details>
<summary><b>"Intel Macs are not supported" on an Apple Silicon Mac?</b></summary>

The environment was built with an x86_64 Python (for example an old Intel Homebrew under `/usr/local`) that runs under Rosetta, so MLX was skipped. With uvx, ask for uv's own arm64 Python, in setup and in your client's config: `uvx --python cpython-3.11-macos-aarch64 audio-studio-mcp`. With the install script, re-run `./install.sh`: it asks uv for an arm64 Python and recreates such a `.venv`. If you set `UV_PYTHON` yourself, point it at an arm64 build: `UV_PYTHON=cpython-3.11-macos-aarch64 ./install.sh`.
</details>

<details>
<summary><b>Can it make songs with vocals?</b></summary>

Yes. Install the optional YuE2 backend and use the Songs tab or `generate_song` to turn lyrics and a style into vocals and accompaniment. Stable Audio 3 handles instrumental music and sound effects. See the [song setup guide](docs/song-generation.md).
</details>

<details>
<summary><b>Can it speak English or other languages?</b></summary>

Speech is made for Japanese. Irodori-TTS accepts English text, but the result is noticeably weaker. Delivery tags are written in English; the text and the captions work best in Japanese.
</details>

<details>
<summary><b>Which speech precision should I choose?</b></summary>

Leave it on Auto unless you have a reason: it uses 16-bit, or 8-bit on a Mac with less than 16 GB. Use 16-bit for finished work, `fp32` when you want the original full-precision weights, and 8-bit on a Mac for drafts or when memory is tight. Replay always uses the precision recorded with the file. Each precision you use must be installed with `speech-setup --precision`.
</details>

<details>
<summary><b>Can I clone a voice from a recording?</b></summary>

Only with the explicit consent of the person whose voice it is. Reference audio and saved voices exist for your own voice, voices you have permission to use, and voices you designed and generated yourself. Impersonation, deepfakes and speech meant to mislead break the model's ethical restrictions. The Web UI asks you to confirm consent before using reference audio. A voice designed from a caption can resemble a real person by chance.
</details>

<details>
<summary><b>Can I use the generated audio commercially?</b></summary>

The project code is MIT. Check the terms for the model used to generate the audio before commercial use: [Stable Audio 3](https://huggingface.co/stabilityai/stable-audio-3-optimized), [YuE2](docs/song-generation.md#install-when-needed) or [Irodori-TTS](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) (MIT, with ethical restrictions on its use).
</details>

<details>
<summary><b>Will an 8 GB Mac work?</b></summary>

It hasn't been tested. The medium model needs about 5–7 GB while loaded, so 16 GB is recommended. The small `sm-music` / `sm-sfx` models are lighter.

Japanese speech is lighter still. On a Mac with less than 16 GB, Auto picks the 8-bit model, which uses about 1.9 GB of worker memory. Loaded Stable Audio 3 models are freed before speech runs. Close other large apps if the speech worker stops.
</details>

<details>
<summary><b>My loop clicks at the seam.</b></summary>

Use WAV or OGG for loops. MP3 adds padding at the start and end, so it can't loop seamlessly. Also try a longer `loop_crossfade_ms`, or ask the model to cut on a bar line.
</details>

## 🗺️ Roadmap

- [x] Apple Silicon backend (Stable Audio 3, MLX)
- [x] Windows backend for NVIDIA GPUs (Stable Audio 3, PyTorch)
- [x] Local web UI (`--web`)
- [x] One-command install with `uvx`
- [x] Listen in the chat (MCP Apps player)
- [x] Local generation of songs with vocals from lyrics (YuE2, macOS Metal and Windows CUDA)
- [x] Local Japanese speech with saved voices (Irodori-TTS, MLX on Apple Silicon and CUDA on Windows)
- [ ] LoRA support (the upstream runtime already has it)

Issues and pull requests are welcome.

## ⭐ Like it? Star it

If Audio Studio made a sound you ended up using, please click **⭐ Star** at the top of the [repository page](https://github.com/kanaworksai-hue/audio-studio-mcp). It's free, takes one second, and helps more than it looks:

- **More people find it.** Stars make the project easier to discover on GitHub, so more game developers and video makers get to use it.
- **It keeps updates coming.** Every star tells me someone finds this useful. That's what keeps me working on the next update, like LoRA support.

Other ways to help: [open an issue](https://github.com/kanaworksai-hue/audio-studio-mcp/issues) for a bug or an idea, or share a sound you made on X and tag [@KanaWorks_AI](https://x.com/KanaWorks_AI).

## 🧩 More free tools from KanaWorks

<a href="https://github.com/kanaworksai-hue/kanaworks-blender-addons/blob/main/README.en.md"><img src="https://raw.githubusercontent.com/kanaworksai-hue/kanaworks-blender-addons/main/docs/assets/banner-en.jpg" width="640" alt="KanaWorks Blender Add-ons"></a>

- **[KanaWorks Blender Add-ons](https://github.com/kanaworksai-hue/kanaworks-blender-addons/blob/main/README.en.md)**: 8 free, open-source add-ons that turn 3D into comics, paintings, pen drawings, crochet dolls or anime backgrounds in one click.
- **[Effekseer VFX Skill](https://github.com/kanaworksai-hue/effekseer-vfx-skill)**: game effects for Godot and Unity, made by asking your AI agent.

## 🛠️ Development

```bash
uv run pytest                              # offline tests, no model needed
.venv/bin/python scripts/smoke_test.py     # end-to-end with the real model (~30 s on an M1)
rm -rf dist && uv build && WHL=$(ls dist/*.whl)   # the same against the built wheel, as uvx runs it:
uvx --python 3.11 --from "$WHL" audio-studio-mcp setup -y
.venv/bin/python scripts/smoke_test.py --server "uvx --python 3.11 --from $WHL audio-studio-mcp"
```

On Windows: `.venv\Scripts\python scripts\smoke_test.py` (~45 s on an RTX 3060, including model loading).

```
src/audio_studio_mcp/
  server.py            MCP tools (backend-independent)
  runtime.py           where the runtime and outputs live; fetches the runtime for uvx installs
  firstrun.py          `audio-studio-mcp setup`
  weights.py           model weights: what is downloaded, downloading
  prompts.py           prompt building and the instructions sent to clients
  speech_setup.py      `audio-studio-mcp speech-setup`
  speech/              Japanese speech: vendored Irodori-TTS and DACVAE inference, MLX and PyTorch backends, saved voices
  post.py              post-processing and export
  backends/base.py     backend interface
  backends/sa3_mlx.py  Stable Audio 3 on Apple Silicon (MLX)
  backends/sa3_torch.py  Stable Audio 3 on NVIDIA GPUs (PyTorch)
  web.py               web UI server (--web) and its JSON API
  static/              web UI (HTML/JS/CSS, no build step)
```

A new platform is added as another backend in `backends/`.

## 📄 License and credits

- **This project:** [MIT](LICENSE).
- **Stable Audio 3 runtime:** downloaded by `setup` (or into `vendor/` by the install scripts) at a pinned commit. It is © Stability AI and MIT-licensed.
- **Stable Audio 3 model weights:** licensed under the [Stability AI Community License](https://huggingface.co/stabilityai/stable-audio-3-optimized). They are downloaded from Hugging Face (macOS: `stable-audio-3-optimized`; Windows: `stable-audio-3-medium` and the small models), not distributed here.
- YuE2 model weights and runtime: installed on demand. See the [YuE2 model terms and setup guide](docs/song-generation.md#install-when-needed).
- **Irodori-TTS:** the inference code in `src/audio_studio_mcp/speech/irodori/` is derived from [Irodori-TTS](https://github.com/Aratako/Irodori-TTS), © 2026 Aratako, MIT. The [Irodori-TTS v5 Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) weights (MIT, with ethical restrictions) are downloaded by `speech-setup`, not distributed here.
- **DACVAE codec:** the modules in `src/audio_studio_mcp/speech/dacvae/` are derived from [DACVAE](https://github.com/facebookresearch/dacvae), © Meta Platforms, Inc. and affiliates, Apache-2.0 (see its `NOTICE`). The [Semantic-DACVAE-Japanese-32dim](https://huggingface.co/Aratako/Semantic-DACVAE-Japanese-32dim/tree/47376ee24834d7a05a48ebabfe3cde29b3c5e214) weights by Aratako (MIT) are downloaded by `speech-setup`.
- **Thanks to [speech.cpp](https://github.com/nyosegawa/speech.cpp)** (MIT) for design ideas: the voice cache, −16 LUFS references and paragraph-wise continuation. No code from it is used.
- **Brand:** the KanaWorks_AI name, logo and the Kana character are © 東京AI映像合同会社 (Tokyo AI Visuals LLC) and are **not** covered by the MIT license. See [docs/brand](docs/brand/README.md).
- **Fonts:** the web UI ships IBM Plex Sans, © IBM Corp., under the SIL Open Font License 1.1 ([`OFL.txt`](src/audio_studio_mcp/static/fonts/OFL.txt)). The Kana images in the web UI ([`static/brand`](src/audio_studio_mcp/static/brand/README.md)) are covered by the Brand note above.
- **Built on:** [Stable Audio 3](https://github.com/Stability-AI/stable-audio-3), [Irodori-TTS](https://github.com/Aratako/Irodori-TTS), [MLX](https://github.com/ml-explore/mlx), [PyTorch](https://pytorch.org) and the [Model Context Protocol](https://modelcontextprotocol.io).

This is an independent project. It is not affiliated with or endorsed by Stability AI, the Irodori-TTS author, Meta, Apple, NVIDIA or Anthropic.

<br>

<div align="center">

<a href="https://x.com/KanaWorks_AI"><img src="docs/brand/kana-wave.png" width="150" alt="Kana, the KanaWorks_AI mascot, waving"></a>

<p><b>Made with ♥ by <a href="https://x.com/KanaWorks_AI">KanaWorks_AI</a></b></p>

<p><sub>If Audio Studio saves you time, a ⭐ keeps the updates coming and helps others find it. More projects: <a href="https://github.com/kanaworksai-hue">github.com/kanaworksai-hue</a></sub></p>

</div>
