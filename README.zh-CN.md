<div align="center">

<img src="docs/assets/banner-zh.jpg" alt="Audio Studio MCP：在 MCP 客户端本地生成人声歌曲、BGM 和音效" width="820">

<p>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-6b4dff?style=flat-square"></a>
  <img alt="macOS Apple Silicon" src="https://img.shields.io/badge/macOS-Apple_Silicon-111?style=flat-square&logo=apple">
  <img alt="Windows NVIDIA GPU" src="https://img.shields.io/badge/Windows-NVIDIA_GPU-76b900?style=flat-square&logo=nvidia&logoColor=white">
  <a href="https://modelcontextprotocol.io"><img alt="MCP server" src="https://img.shields.io/badge/MCP-server-19b8d6?style=flat-square"></a>
  <img alt="Python 3.10 to 3.13" src="https://img.shields.io/badge/python-3.10–3.13-3776ab?style=flat-square&logo=python&logoColor=white">
  <a href="https://github.com/kanaworksai-hue/audio-studio-mcp/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/kanaworksai-hue/audio-studio-mcp/tests.yml?style=flat-square&label=tests"></a>
  <a href="https://github.com/kanaworksai-hue/audio-studio-mcp/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/kanaworksai-hue/audio-studio-mcp?style=flat-square&logo=github&label=stars&color=f5c518"></a>
</p>

<p><a href="https://github.com/kanaworksai-hue"><img src="docs/brand/kanaworks-mark.png" height="22" alt="" align="absmiddle"></a>&nbsp;<a href="https://github.com/kanaworksai-hue"><b>KanaWorks_AI 出品</b></a></p>

[English](README.md) | **简体中文** | [日本語](README.ja.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Español](README.es.md)

<!-- mcp-name: io.github.kanaworksai-hue/audio-studio-mcp -->

[🎧 试听样例](https://kanaworksai-hue.github.io/audio-studio-mcp/) · [快速开始](#-快速开始) · [工具](#-工具) · [Web UI](#-web-ui) · [常见问题](#-常见问题) · [⭐ 点个 Star](#-点个-star-支持一下)

</div>

**Audio Studio MCP** 给 Claude Code、Claude Desktop、Cursor 以及任何 [MCP](https://modelcontextprotocol.io) 客户端配上一个在你自己的 Mac 或 Windows 电脑上运行的音频工作室。用自然语言要一段 BGM 或一个音效，模型就会用 [Stable Audio 3](https://github.com/Stability-AI/stable-audio-3) 在本机生成。之后还能做成循环、统一响度，导出给游戏引擎或剪辑软件。不用云服务，不需要 API Key，生成不花钱。

想做带人声的歌，可以使用可选模型 YuE2。输入歌词和曲风，就能在本机生成人声和伴奏。

需要日语旁白或台词时，可以使用可选模型 Irodori-TTS。它可以用文字描述的声音、保存过的声音，或者经本人同意使用的真人声音，把文本读出来。

<p align="center">
  <img src="docs/assets/demo-zh.png" alt="真实的 Claude Code 会话：一句话生成两个 lo-fi BGM 候选，并导出 Godot 用的无缝循环 OGG" width="820">
  <br><sub>真实会话（有删减）。Claude 把循环长度定成正好 11 小节，这样循环时节拍不会乱。</sub>
</p>

## ✨ 亮点

<table>
<tr>
<td align="center" width="25%"><img src="docs/assets/icon-generate.png" width="72" alt=""><br><b>生成</b><br><sub>一句话生成 BGM、乐器 loop 和音效，每次 1–4 个候选</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-edit.png" width="72" alt=""><br><b>编辑</b><br><sub>整段换风格、重绘某个时间段、续写延长</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-process.png" width="72" alt=""><br><b>后期</b><br><sub>无缝循环、淡入淡出、响度（LUFS）、48 kHz WAV / OGG / FLAC</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-local.png" width="72" alt=""><br><b>本机运行</b><br><sub>在 Apple Silicon（MLX）或 NVIDIA 显卡（PyTorch）上运行，不上传任何东西</sub></td>
</tr>
</table>

- **在聊天里直接试听：** 在 Claude Desktop 等支持 MCP Apps 的客户端里，结果会以播放器的形式出现在对话中。不用打开文件，就能对比版本、导出，或者让它再多生成几个。见[在聊天里试听](#-在聊天里试听)。
- **日语语音合成：** 用 Irodori-TTS v5 在本机（MLX 或 CUDA）生成日语旁白、角色台词和游戏对白。可以用文字描述想要的声音，存下来反复使用。详见[语音合成指南（英文）](docs/speech-generation.md)。
- **可复现：** 每个文件都带一个 `.json`，记录 prompt、seed 和参数。
- **内置 prompt 指南：** 服务器会把官方 Stable Audio 3 的 prompt 格式告诉客户端，“来个吱呀作响的木门”这种说法会被改写成模型能理解的 prompt。
- **结果和官方一致：** 在 Mac 上，同一个 seed 的输出和官方 `sa3` 命令行逐位相同；在 Windows 上直接调用官方的 Stable Audio 3 PyTorch API。

## 🎧 试听

### 带人声的歌曲试听

- [英文演唱 · Porch Light at Dawn](https://kanaworksai-hue.github.io/audio-studio-mcp/#porch_light_at_dawn)
- [日文演唱 · 雨上がりの坂道](https://kanaworksai-hue.github.io/audio-studio-mcp/#ameagari_no_sakamichi)

### 纯音乐和音效

下表的纯音乐和音效由 Stable Audio 3 在 M1 Mac 上生成，没有人工编辑。 **[打开试听页面 →](https://kanaworksai-hue.github.io/audio-studio-mcp/)**

| | 样例 | Prompt |
|---|---|---|
| <img src="docs/samples/lofi_cafe.svg" width="200" alt=""> | [**Lo-fi 咖啡馆**](https://kanaworksai-hue.github.io/audio-studio-mcp/#lofi_cafe)<br><sub>音乐 · 30 秒 · 85 BPM</sub> | Lo-fi hip-hop chill track with mellow electric piano, soft vinyl crackle, low-pass filtered drums… |
| <img src="docs/samples/epic_orchestral.svg" width="200" alt=""> | [**史诗管弦乐**](https://kanaworksai-hue.github.io/audio-studio-mcp/#epic_orchestral)<br><sub>音乐 · 30 秒</sub> | Epic cinematic orchestral trailer music with thundering taiko drums, soaring French horns… |
| <img src="docs/samples/chiptune_adventure.svg" width="200" alt=""> | [**8-bit 冒险**](https://kanaworksai-hue.github.io/audio-studio-mcp/#chiptune_adventure)<br><sub>音乐 · 20 秒 · 150 BPM</sub> | Upbeat 8-bit chiptune adventure theme with a bright square wave lead… |
| <img src="docs/samples/glass_shatter.svg" width="200" alt=""> | [**玻璃碎裂**](https://kanaworksai-hue.github.io/audio-studio-mcp/#glass_shatter)<br><sub>音效 · 3 秒</sub> | source: glass bottle · action: shattering on impact · material: thick green glass · space: concrete floor |
| <img src="docs/samples/rain_thunder.svg" width="200" alt=""> | [**雨声和雷声**](https://kanaworksai-hue.github.io/audio-studio-mcp/#rain_thunder)<br><sub>音效 · 12 秒</sub> | source: heavy rain and distant thunder · space: outdoor forest at night, wide stereo |
| <img src="docs/samples/synthwave_drive_extended.svg" width="200" alt=""> | [**Synthwave 续写**](https://kanaworksai-hue.github.io/audio-studio-mcp/#synthwave_drive_extended)<br><sub>编辑 · 20 秒 → 40 秒</sub> | `edit_audio` continue：把 20 秒的曲子续写到 40 秒 |

MP3 文件在 [`docs/samples/`](docs/samples)，prompt 和 seed 在 [`samples.json`](docs/samples/samples.json) 里。

## 🧭 工作原理

```mermaid
flowchart LR
    U["你<br/>“做一段温馨咖啡馆 BGM”"] --> C["Claude Code · Desktop<br/>Cursor · 任何 MCP 客户端"]
    C -- "MCP" --> S["audio-studio-mcp<br/>生成 · 编辑 · 后期<br/>generate_song · generate_speech"]
    S --> M["Stable Audio 3<br/>Apple Silicon 上的 MLX<br/>NVIDIA 显卡上的 PyTorch"]
    S --> Y["YuE2<br/>Metal / CUDA"]
    S --> I["Irodori-TTS<br/>MLX / CUDA"]
    M --> F["WAV / OGG / FLAC + .json<br/>直接用于游戏和视频"]
    Y --> F
    I --> F
```

## 🚀 快速开始

只需要 [uv](https://docs.astral.sh/uv/) 0.9.20 或更新版本和 [ffmpeg](https://ffmpeg.org)。不用 clone 仓库：`uvx` 会下载并运行已发布的包。

下面的步骤安装用于纯音乐和音效的 Stable Audio 3。要生成带人声的歌曲，按 [YuE2 安装指南（英文）](docs/song-generation.md#install-when-needed)运行 `song-setup`。要使用日语语音合成，运行[下文](#可选启用日语语音合成)介绍的 `speech-setup`。

| | macOS | Windows |
|---|---|---|
| **硬件** | Apple Silicon（M1 及以后），建议 16 GB 内存 | 显存 8 GB 以上的 NVIDIA 显卡和较新的驱动。在 RTX 3060 12 GB 上测试过 |
| **磁盘** | 约 8 GB（模型约 6.9 GB） | 约 14 GB（模型约 10.4 GB，加上 PyTorch） |
| **uv 和 ffmpeg** | `brew install uv ffmpeg` | `winget install astral-sh.uv` 和 `winget install Gyan.FFmpeg` |
| **模型许可** | 无需操作 | 需要免费的 [Hugging Face](https://huggingface.co) 账号：打开 [stabilityai/stable-audio-3-medium](https://huggingface.co/stabilityai/stable-audio-3-medium)，同意一次许可 |

**1. 在终端里运行一次 setup。** 它会检查你的电脑，按测试过的 commit 取得官方 Stable Audio 3 运行时，告诉你模型要下载多大，询问后再下载。重复运行也没关系，已经下载完的文件会保留。

```bash
# macOS
uvx --python 3.11 audio-studio-mcp setup
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp setup
```

`--torch-backend cu126` 让 uv 安装 CUDA 版的 PyTorch（PyPI 上 Windows 只有 CPU 版），`--python 3.11` 避免 uv 选中 PyTorch 还不支持的新版 Python。如果 uvx 提示 `unexpected argument '--torch-backend'`，说明 uv 太旧，用 `winget upgrade astral-sh.uv`（或 `uv self update`）更新。在 Windows 上如果还没登录 Hugging Face，setup 会打印步骤：在模型页面同意许可，然后**在你自己的终端里**运行 `uvx --from huggingface_hub hf auth login` 登录，再运行一次 setup。

setup 默认下载 **medium** 模型。要用小而快的模型，加上 `--model sm-music`、`--model sm-sfx` 或 `--model all`，并在客户端配置里设置 `AUDIO_STUDIO_SA3_MODEL`（见[配置](#️-配置)）。

**2. 注册到 MCP 客户端。** 用同一条命令，去掉 `setup`：

```bash
# Claude Code，macOS
claude mcp add --scope user audio-studio -- uvx --python 3.11 audio-studio-mcp
# Claude Code，Windows
claude mcp add --scope user audio-studio -- uvx --python 3.11 --torch-backend cu126 audio-studio-mcp
```

<details>
<summary><b>Claude Desktop、Codex、VS Code、Cursor 等客户端</b></summary>

在 Windows 上，下面每个例子都要在 `"3.11"` 后面加上 `"--torch-backend", "cu126"`。

**Claude Desktop**（`claude_desktop_config.json`）、**Cursor**（`.cursor/mcp.json`）和大多数客户端：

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

如果客户端提示找不到 `uvx`，就在 `command` 里写完整路径（macOS 用 `which uvx`，Windows 用 `where uvx` 查看）。修改后重启 Claude Desktop。

**Codex**（`~/.codex/config.toml`）。Codex 默认只等服务器启动 10 秒、工具调用 60 秒，生成长曲子需要更长时间：

```toml
[mcp_servers.audio-studio]
command = "uvx"
args = ["--python", "3.11", "audio-studio-mcp"]
startup_timeout_sec = 60
tool_timeout_sec = 900
```

**VS Code**（`.vscode/mcp.json`，或命令 **MCP: Open User Configuration**）：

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

生成的文件保存在 `~/AudioStudio`（要改的话设置 `AUDIO_STUDIO_OUTPUT_DIR`）。uvx 会一直用第一次装的版本；要更新，先运行 `uv cache clean audio-studio-mcp`，再运行一次 setup。

### 可选：生成带人声的歌曲

Audio Studio MCP 1.3.0 起，YuE2 可以独立于 Stable Audio 3 安装。Q4_0 和 Q8_0 权重都适用 YuE2 的模型条款。macOS 需要 Apple Silicon 和带 Metal 编译器的 Xcode。Windows x64 需要受支持的 NVIDIA CUDA 显卡。驱动要求、模型条款和下载大小见 [YuE2 安装指南（英文）](docs/song-generation.md#install-when-needed)。

```bash
# macOS
uvx --python 3.11 audio-studio-mcp song-setup
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp song-setup
```

运行对应平台的命令，按提示阅读模型条款。在同一条命令末尾加 `--check`，可以检查运行时、权重和设备是否就绪，检查过程无需下载。MCP 服务器只需注册一次，两个模型都可以使用。

### 可选：启用日语语音合成

日语语音合成用的是 Irodori-TTS v5 Small（MIT 许可证），支持 Apple Silicon 的 Mac，以及配备 NVIDIA CUDA 显卡的 Windows。不需要先安装 Stable Audio 3 或 YuE2。先检查本机环境和已安装的文件，这一步不会下载任何东西：

```bash
# macOS
uvx --python 3.11 audio-studio-mcp speech-setup --check
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp speech-setup --check
```

然后去掉 `--check` 再运行同一条命令。setup 会打印模型的伦理使用限制，只有输入 `yes` 才会安装。下载量约 5.2 GB。精度选 Auto 时用 16-bit，内存不足 16 GB 的 Mac 上用 8-bit；想自己指定就加 `--precision`（`fp32`、`16bit`，Mac 上还可以用 `8bit`）。精度、内存和磁盘空间的说明见[语音合成指南（英文）](docs/speech-generation.md)。MCP 服务器不用重新注册。

> [!IMPORTANT]
> [Irodori-TTS v5 Small 的模型卡](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md)规定了以下四条伦理使用限制，setup 会要求你同意：
> 1. 未经本人明确同意，不得克隆或冒充任何人的声音。
> 2. 不得制作深度伪造或合成语音来误导他人或传播虚假信息。
> 3. 根据文本或描述生成的声音可能碰巧与真实人物相似。模型并不是为了模仿特定人物而训练的。
> 4. 开发者对任何滥用概不负责。使用者须自行遵守所在地的法律法规。

> [!TIP]
> **让 AI 帮你装。** 把这句话贴给 Claude Code：
> *“按照 Audio Studio MCP 服务器（https://github.com/kanaworksai-hue/audio-studio-mcp）的 README（包括写给 AI agent 的说明）安装它。”*
>
> 如果还需要生成人声歌曲或日语语音，在请求里注明。
>
> **写给 AI agent 的说明：**
> - 用户需要不含人声的 BGM 或音效时，运行对应平台的 `setup -y` 安装 Stable Audio 3。给模型下载留足时间。
> - 在 Windows 上，下载 Stable Audio 3 权重时，用户需要登录自己的 Hugging Face 账号。如果 setup 打印登录步骤后停止，请把步骤转告用户，等用户说完成后再运行 setup。不要让用户把 token 贴到聊天里。
> - 用户需要人声歌曲时，先在对应平台的 `song-setup` 命令末尾加上 `--check`，再执行命令。如果需要安装 YuE2，把模型条款和下载大小告诉用户。非交互安装时，等用户接受 YuE2 条款后再加 `--accept-license`。安装完成后再运行一次 `--check`。
> - 用户需要日语语音时，先运行对应平台的 `speech-setup` 命令，末尾加上 `--check`。如果需要安装，把 `speech-setup` 打印的伦理使用限制和下载大小告诉用户。不得替用户表示同意：只有用户本人读过这些限制并明确同意后，才能加 `--accept-terms`。安装完成后再运行一次 `--check`。
> - 无论使用哪种模型，MCP 服务都只需注册一次。 BGM 和音效用 `generate_audio`。人声歌曲用 `generate_song`，传入原歌词和曲风，再用返回的任务 ID 调用 `song_status`，直到状态为 `done`、`error` 或 `cancelled`。状态为 `done` 时可获取 WAV。日语语音用 `generate_speech`，文本开头加上 `[calm, measured narration]` 这样的英文语气标签。

### 其他方式：从源码安装

旧版本的安装脚本仍然可以用。它们会 clone 仓库，把运行时放在仓库里的 `vendor/`、音频放在 `outputs/`，并从 `.venv/` 运行。

#### macOS（Apple Silicon）

**环境要求：**

- Apple Silicon Mac（M1 及以上），建议 16 GB 内存
- 约 8 GB 磁盘（模型约 6.9 GB）
- `git` 和 [`ffmpeg`](https://ffmpeg.org)（`brew install ffmpeg`）

```bash
git clone https://github.com/kanaworksai-hue/audio-studio-mcp.git
cd audio-studio-mcp
./install.sh
```

安装脚本会做这些事：

1. 需要时安装 [`uv`](https://docs.astral.sh/uv/)。
2. 把官方 Stable Audio 3 运行时 clone 到 `vendor/`，固定在测试过的 commit。
3. 创建 `.venv/`。
4. 从 [Hugging Face](https://huggingface.co/stabilityai/stable-audio-3-optimized) 下载 **medium** 模型（1.4B，约 6.9 GB）。

最后会打印出注册用的完整命令：

```bash
claude mcp add --scope user audio-studio -- /path/to/audio-studio-mcp/.venv/bin/audio-studio-mcp
```

#### Windows（NVIDIA 显卡）

**环境要求：**

- 64 位 Windows 10 或 11，NVIDIA 显卡（显存 8 GB 以上）和较新的驱动。已在 RTX 3060 12 GB 上测试
- 模型和 PyTorch 约占 14 GB 磁盘
- `git`（`winget install Git.Git`）和 [`ffmpeg`](https://ffmpeg.org)（`winget install Gyan.FFmpeg`）
- 一个免费的 [Hugging Face](https://huggingface.co) 账号。PyTorch 版权重需要先同意许可：打开 [stabilityai/stable-audio-3-medium](https://huggingface.co/stabilityai/stable-audio-3-medium)，同意一次许可即可

```powershell
git clone https://github.com/kanaworksai-hue/audio-studio-mcp.git
cd audio-studio-mcp
powershell -ExecutionPolicy Bypass -File install.ps1
```

安装脚本的步骤和 macOS 相同，区别是会安装带 CUDA 的 PyTorch，并下载 **medium** 模型的官方 PyTorch 权重（约 10.4 GB）。如果还没登录 Hugging Face，它会让你粘贴一个 read 权限的 access token（[在这里创建](https://huggingface.co/settings/tokens)）。在没有控制台的环境里（例如由 AI agent 运行），它不会等待输入，而是打印登录步骤后停止；登录后重新运行即可。最后同样会打印注册命令：

```powershell
claude mcp add --scope user audio-studio -- "C:\path\to\audio-studio-mcp\.venv\Scripts\audio-studio-mcp.exe"
```

不需要安装 Flash Attention。没有它时，运行时会自动改用 PyTorch 自带的注意力实现。

<details>
<summary><b>Claude Desktop、Cursor 等客户端</b></summary>

把下面这段加到 `claude_desktop_config.json`、`.cursor/mcp.json` 或客户端的 MCP 配置里：

```json
{
  "mcpServers": {
    "audio-studio": {
      "command": "/path/to/audio-studio-mcp/.venv/bin/audio-studio-mcp"
    }
  }
}
```

Windows 上 command 写成 `C:\\path\\to\\audio-studio-mcp\\.venv\\Scripts\\audio-studio-mcp.exe`（JSON 里反斜杠要写两个）。
</details>

<details>
<summary><b>安装选项</b></summary>

| macOS | Windows | 作用 |
|---|---|---|
| `--model all` | `-Model all` | 额外下载小而快的 `sm-music` 和 `sm-sfx` 模型（macOS 多 2.6 GB，Windows 多 7 GB） |
| `--skip-weights` | `-SkipWeights` | 先不下载，第一次生成时再下载 |
| `-y` | `-Yes` | 不询问，直接安装 `uv` |

macOS 上下载不需要登录，用 `hf auth login` 登录后 Hugging Face 的限速会更宽松。Windows 上的 PyTorch 权重需要先同意许可：在要下载的每个模型页面同意许可（[medium](https://huggingface.co/stabilityai/stable-audio-3-medium)、[small-music](https://huggingface.co/stabilityai/stable-audio-3-small-music)、[small-sfx](https://huggingface.co/stabilityai/stable-audio-3-small-sfx)），并登录。
</details>

然后直接提要求就行：

- “做一段 60 秒、85 BPM 的咖啡馆 lo-fi BGM loop，给我 3 个候选。”
- “要一个厚重木门在石头走廊里猛地关上的音效，导出成 Godot 用的 OGG。”
- “把这首曲子续写到 90 秒，再把响度标准化到 −16 LUFS。”
- “用明亮亲切的女声，把这段店内广播用日语读出来，给我 2 个版本。”

## 🧰 工具

| 工具 | 用途 |
|---|---|
| `generate_audio` | 文本生成 BGM、乐器 loop/分轨或音效。每次 1–4 个候选，支持 `bpm` 和结构化音效字段 |
| `generate_song` | 用 YuE2 根据歌词和曲风生成人声及伴奏 |
| `song_status` | 查询歌曲生成进度并获取结果 |
| `cancel_song` | 取消排队中或运行中的歌曲生成任务 |
| `generate_speech` | 用 Irodori-TTS 把文本合成为日语语音。声音可选已保存的声音、已取得同意的参考音频或文字描述，还可以另加说话风格描述；每次 1–4 个候选，支持复现（replay） |
| `voices` | 把已取得同意的音频（也可以是生成的 WAV）保存为声音，或者列出、删除已保存的声音 |
| `edit_audio` | `variation`（整段换风格）、`inpaint`（重绘某个时间段）、`continue`（续写延长），同样 1–4 个候选 |
| `process_audio` | 裁剪 → 去首尾静音 → 单声道 → 重采样/响度 → 无缝循环 → 淡入淡出 → 峰值归一化或峰值上限 → WAV / OGG / FLAC。不修改原文件 |
| `unload_models` | 立刻释放模型占用的内存 |

<details>
<summary><b>参数说明</b></summary>

- **`audio_type`**：`music` / `instrument` / `sfx` / `raw`。服务器会自动加上模型训练时用的前缀（`TrackType: Music, VocalType: Instrumental,` 等）。不加 SFX 前缀的话，音效经常会被生成成音乐。
- **`variations`**：1–4 个候选，seed 依次为 `seed, seed+1, …`。`seed` 不传或传 `-1` 时随机。
- **`sound_source` / `sound_action` / `sound_material` / `sound_space`**：分别描述音效的声源、触发方式和变化、材质音色、所处空间。
- **`peak_ceiling_db`**（默认 −1）：安全上限。峰值超过就整体压低，低于的不会提升。需要标准化时用 `process_audio`。
- **`process_audio` 的标准化**：音效常用 `peak`；`loudness` 会标准化到目标 LUFS，−14 用于流媒体和视频，−16 用于游戏 BGM，−23 用于广播。

- **`generate_speech`**：`text` 开头加上英文语气标签，例如 `[calm, measured narration]`。声音从 `voice`、`reference_audio`、`voice_caption` 中三选一。`precision` 可选 `auto`、`fp32`、`16bit` 或 `8bit`（仅限 Mac）。详见[语音合成指南（英文）](docs/speech-generation.md#generate-speech)。

生成的文件是 44.1 kHz 24-bit 立体声 WAV（语音为 48 kHz 24-bit 单声道 WAV），写到输出目录（`~/AudioStudio`，从源码安装时是 `outputs/`；可用 `AUDIO_STUDIO_OUTPUT_DIR` 修改），旁边各有一个 `<文件名>.json`。处理后的文件会在 `source` 里保留原始生成信息。
</details>

## 🌐 Web UI

比起聊天更想直接点按钮？同一个服务器还自带一个本地网页：生成 BGM、音效、歌曲和日语语音，对比候选，编辑（生成变体、替换其中一段、延长），导出给游戏或视频使用，还能在作品库里浏览做过的所有声音。

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-generate-zh-dark.png">
  <img src="docs/assets/webui-generate-zh-light.png" alt="Web UI 生成页：对比 lo-fi 曲子的两个版本，以及一段脚步声音效" width="820">
</picture>
<br><br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-edit-zh-dark.png">
  <img src="docs/assets/webui-edit-zh-light.png" alt="Web UI 编辑页：替换波形中选中的一段，并对比原始声音和两个新版本" width="820">
</picture>
</p>

```bash
uvx --python 3.11 audio-studio-mcp --web 8765
```

浏览器会打开 http://127.0.0.1:8765/。加 `--no-browser` 可以只启动不打开浏览器，加 `--preload` 会在启动时加载模型。按 Ctrl+C 停止。Windows 上在 `3.11` 后面加 `--torch-backend cu126`。从源码安装时用 `.venv/bin/audio-studio-mcp --web 8765`（Windows：`.venv\Scripts\audio-studio-mcp.exe --web 8765`）启动。

同一个端口的 `/mcp` 也提供 MCP 服务，所以网页和 MCP 客户端可以共用一个进程和已加载的模型。注册一次就能同时使用两者，网页和 agent 的请求在同一个队列里依次处理。

```bash
claude mcp add --scope user --transport http audio-studio http://127.0.0.1:8765/mcp
```

- 文件写入输出目录（`~/AudioStudio`，从源码安装时是 `outputs/`，或 `AUDIO_STUDIO_OUTPUT_DIR`）。作品库显示的就是这个目录，编辑的也是其中的文件。
- 界面支持英文、日文和中文，默认跟随浏览器语言，也可以在设置里切换。

> [!WARNING]
> Web UI 只适合在自己的电脑上使用：它只监听 `127.0.0.1`，没有登录验证。不要通过端口转发、反向代理或隧道让其他机器访问它，否则任何能打开页面的人都能使用你的 GPU，并向你的输出目录写入文件。

### 带人声的歌曲

Web UI 的 **歌曲** 标签页和 MCP 工具 `generate_song` 可以借助可选的 YuE2 模型，根据歌词生成人声和伴奏。支持 Apple Silicon 的 Mac，以及配备 NVIDIA CUDA 显卡的 Windows x64。Auto 根据内存和显存读数推荐档位。两个档位只要已安装，都可以手动尝试生成。模型许可、下载大小和 Auto 设置见[歌曲安装与使用指南（英文）](docs/song-generation.md)。

### 日语语音合成

**语音** 标签页用可选的 Irodori-TTS 模型朗读日语文本。输入文本（也可以点一个示例直接开始），再选声音来源：用文字描述一个声音、从已保存的声音里选一个，或者用输出目录里的参考音频。使用参考音频前，必须先勾选确认已取得同意。还可以加一段说话风格描述、选择精度（Auto、FP32、16-bit，Mac 上还有 8-bit），一次生成 1–4 个版本；seed 和文件名在高级设置里。生成结果可以存成声音反复使用，也可以导出或复现。作品库新增了“语音”筛选，可以按记录的 seed 和精度复现语音。如果还没装语音合成，页面上会显示一条可以直接复制的 `speech-setup` 命令。详见[语音合成指南（英文）](docs/speech-generation.md)。

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-speech-zh-dark.png">
  <img src="docs/assets/webui-speech-zh-light.png" alt="Web UI 语音页：带语气标签的日语文本、用文字描述的声音，以及两个可对比的版本" width="820">
</picture>
</p>

## 💬 在聊天里试听

在支持 [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview) 的客户端里，`generate_audio`、`edit_audio`、`process_audio`、`generate_song` 和 `generate_speech` 的结果会直接以播放器的形式显示在对话中，不用自己去打开文件。歌曲卡片会一直显示生成进度，直到 WAV 文件生成完成。

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/chat-player-zh-dark.png">
  <img src="docs/assets/chat-player-zh-light.png" alt="聊天内播放器：地牢循环音乐的三个版本及其波形，正在播放版本 2，每个版本都有“用这个”和“导出”按钮" width="820">
</picture>
<br><sub>地牢循环音乐的三个版本，均为模型的实际输出，显示在 MCP Apps 的参考宿主中。</sub>
</p>

- **试听对比：** 显示波形，可以播放、暂停和拖动进度。播放时切换版本，新版本会从同一时刻接着播放。按 `1`–`9` 选择版本，按 `0` 播放编辑前的声音。
- **检查循环：** 打开“循环”，再点“试听接缝”，就能听到结尾接回开头的效果。
- **选定、导出、再来几个：** 点“用这个”会告诉 AI 你选了哪个版本。“导出”用和 Web UI 相同的预设，保存成适合游戏或视频的文件。“再生成 2 个版本”会用同样的 prompt 和接下来的 seed 再生成一次。
- 播放器跟随客户端的语言（英文、日文或中文）和浅色/深色主题。音频不会离开你的电脑：服务器发给播放器的是每个文件的压缩预览。

| 客户端 | 播放器 |
|---|---|
| Claude Desktop | ✅ |
| VS Code（GitHub Copilot） | ✅ 需开启 `chat.mcp.apps.enabled`（实验性功能） |
| Cursor、Goose 等支持 MCP Apps 的客户端 | ✅ |
| Codex 桌面应用 | ✅ |
| Claude Code、Codex CLI 和 IDE 插件等其他客户端 | 和以前一样返回文字结果 |
| claude.ai、ChatGPT | ❌ 它们需要远程服务器，而本服务器运行在你自己的电脑上 |

没有播放器，只有文字？修改 MCP 设置后请重启客户端。部分版本的 Claude Desktop 在普通对话里不显示本地服务器的应用（[anthropics/claude-ai-mcp#1069](https://github.com/anthropics/claude-ai-mcp/issues/1069)），在无痕对话里可以显示。要关闭播放器，设置 `AUDIO_STUDIO_CHAT_PLAYER=off`。

## ⚙️ 配置

<details>
<summary><b>环境变量</b></summary>

| 环境变量 | 默认值 | 说明 |
|---|---|---|
| `AUDIO_STUDIO_OUTPUT_DIR` | `~/AudioStudio`（从源码安装：`<repo>/outputs`） | 音频输出目录 |
| `AUDIO_STUDIO_IDLE_UNLOAD_MIN` | `10` | 闲置多少分钟后释放模型（`0` = 不释放） |
| `AUDIO_STUDIO_SA3_MODEL` | `medium` | `medium`（质量最好，最长 380 秒）、`sm-music` 或 `sm-sfx`（小而快，最长 120 秒） |
| `AUDIO_STUDIO_MLX_CACHE_GB` | `1` | macOS：MLX 缓冲区缓存上限。不设的话，生成长曲子后可能多占约 6 GB |
| `AUDIO_STUDIO_DEVICE` | 有 CUDA 时为 `cuda` | Windows/Linux：PyTorch 设备，例如 `cuda`、`cuda:1` 或 `cpu` |
| `AUDIO_STUDIO_SA3_DIR` | 由 setup 下载（从源码安装：`<repo>/vendor/stable-audio-3`） | 使用别处的 stable-audio-3 checkout |
| `AUDIO_STUDIO_HOME` | macOS `~/Library/Application Support/audio-studio-mcp`，Windows `%LOCALAPPDATA%\audio-studio-mcp` | setup 存放 Stable Audio 3 运行时（约 1 MB）的位置，日语语音模型和保存的声音也放在这里。Stable Audio 3 的权重在 Hugging Face 缓存里 |
| `AUDIO_STUDIO_BACKEND` | `auto` | `auto`、`sa3-mlx`（Apple Silicon）或 `sa3-torch`（PyTorch，NVIDIA） |
| `AUDIO_STUDIO_FFMPEG` | `PATH` 里的 `ffmpeg` | ffmpeg 路径 |
| `AUDIO_STUDIO_SPEECH_PRECISION` | `auto` | 日语语音的默认精度（调用时未指定才生效）：`auto`、`fp32`、`16bit` 或 `8bit`（仅限 Mac）。Auto 使用 `16bit`，内存不足 16 GB 的 Mac 上使用 `8bit` |
| `AUDIO_STUDIO_CHAT_PLAYER` | `auto` | [聊天内播放器](#-在聊天里试听)：`auto` 只对声明支持 MCP Apps 的客户端启用，`off` 在所有客户端都只返回文字，`on` 对没有声明、但能显示 MCP Apps 的客户端也启用（这时不支持 MCP Apps 的客户端会在工具列表里看到播放器的辅助工具） |

用 `claude mcp add ... -e 名称=值` 传入，或写在客户端配置的 `env` 里。
</details>

<details>
<summary><b>多个会话共用一个服务器</b></summary>

默认情况下，每个客户端会话都会启动自己的服务器进程，第一次调用时加载模型，闲置后释放。想让所有会话共用一个常驻的进程，可以作为本机 HTTP 服务运行，只监听 `127.0.0.1`：

```bash
uvx --python 3.11 audio-studio-mcp --http 8765 --preload
claude mcp add --scope user --transport http audio-studio http://127.0.0.1:8765/mcp
```

Windows 上在 `3.11` 后面加 `--torch-backend cu126`。从源码安装时，用同样的参数启动 `.venv/bin/audio-studio-mcp`（Windows：`.venv\Scripts\audio-studio-mcp.exe`）。

`--web 8765` 的效果相同，并在同一端口提供 [Web UI](#-web-ui)。
</details>

## ⚡ 性能

M1 Mac 16 GB，medium 模型：

| 场景 | 耗时 |
|---|---|
| 冷启动，2 个 3 秒音效 | 约 13 秒 |
| 热状态，20 秒音乐 | 约 10 秒（2 倍实时） |
| 续写到 35 秒（含首次加载编码器） | 约 27 秒 |
| `sm-music` 热状态，15 秒音乐 | 约 1 秒 |

Windows + RTX 3060 12 GB，medium 模型：

| 场景 | 耗时 |
|---|---|
| 冷启动，2 个 3 秒音效（含约 20 秒模型加载） | 约 25 秒 |
| 热状态，20 秒音乐 | 约 1.3 秒 |
| 热状态，续写到 30 秒 | 约 2.2 秒 |
| 热状态，380 秒音乐（最长） | 约 15 秒 |
| `sm-music` 热状态，15 秒音乐 | 约 0.7 秒 |

在 Mac 上，模型加载后占用约 5–7 GB 内存；在 RTX 3060 上，medium 模型的显存峰值约 5.3 GB。闲置超时或调用 `unload_models` 后释放。

日语语音合成的占用取决于精度：Mac 上约 2–3.5 GB 内存，Windows 上约 5.5–8 GB 显存。详见语音合成指南的 [Memory and time（英文）](docs/speech-generation.md#memory-and-time)。

## 📝 Prompt 技巧

<details>
<summary><b>来自官方 Stable Audio 3 prompt 指南</b></summary>

1. **英文，1–2 句，最多约 45 词。** 不要写 vocals、singer、lyrics 这类人声词。
2. **音乐：** 曲风 + 形容词 → 主奏乐器 → 辅助层 → 鼓和节奏 → 情绪。速度放在 `bpm` 参数里。
   > Lo-fi hip-hop chill track with mellow electric piano, soft vinyl crackle, low-pass filtered drums and soft plucked bass for a relaxed, dreamy vibe.
3. **音效：** 填好声源、动作、材质、空间四个字段。
   > source: glass bottle / action: shattering on impact, fragments scattering / material: thick green glass, sharp bright transient / space: concrete floor, close-up, dry
4. **时长要和内容匹配：** 撞击 1–3 秒，动作 3–6 秒，环境声 6–15 秒以上，loop 6–20 秒，完整曲子 120–300 秒（上限 380 秒）。
5. **按秒的结构指令**（比如“15 秒处到高潮”）执行得不可靠。先生成，再用 `inpaint` 或 `continue` 调整。
6. 默认 `steps=8`、`cfg=1.0` 是官方设定。想更贴合 prompt，或让 `negative_prompt` 生效，就把 `cfg` 调到 3–7，速度会慢一倍左右。
7. 不同 seed 差别很大：要 2–4 个 `variations`，再挑最好的。

完整指南也会作为服务器说明（instructions）发送给客户端。
</details>

<details>
<summary><b>日语语音合成</b></summary>

1. **开头加英文语气标签**，用方括号写，例如 `[calm, measured narration]`。不加的话，读出来往往很平淡。
2. **局部改变说话方式**：用成对的标签把文字包起来，可用 `<whisper>`、`<emphasis>`、`<soft>`、`<fast>`、`<slow>`、`<stress>` 或 `<forceful>`，例如 `<whisper>ここだけの話です。</whisper>`。
3. **声音描述和风格描述用日语写。**
4. **指定读音**：写成假名，或用注音 `｜漢字《よみ》`。`¥1,980` 会读成 `1,980円`。容易读错的量词、人名和分数，请直接写出读音。
5. **长文本**会在换行和标点处分成几段，按顺序逐段生成，每段都接着上一段往下读，最后合成一个文件。

更多内容见[语音合成指南（英文）](docs/speech-generation.md#writing-tips)。
</details>

## ❓ 常见问题

<details>
<summary><b>能在 Windows、Linux 或 Intel Mac 上用吗？</b></summary>

**Windows：** 可以，需要 NVIDIA 显卡，见[快速开始](#-快速开始)。

**Linux：** 有 NVIDIA 显卡时用的是同一个 PyTorch 后端，理论上能用，但没有测试过。请用 `cuda` extra：`uvx --python 3.11 --torch-backend cu126 --from "audio-studio-mcp[cuda]" audio-studio-mcp setup`，Hugging Face 登录和 Windows 一样。

**Intel Mac 和 AMD 显卡**不支持。

日语语音合成只支持 Apple Silicon 的 Mac 和配备 NVIDIA 显卡的 Windows。
</details>

<details>
<summary><b>明明是 Apple Silicon Mac，却提示「Intel Macs are not supported」？</b></summary>

环境是用 Rosetta 下运行的 x86_64 版 Python（例如 `/usr/local` 里旧的 Intel 版 Homebrew）建的，所以没有装上 MLX。用 uvx 时，在 setup 和客户端配置里都指定 uv 自带的 arm64 版 Python：`uvx --python cpython-3.11-macos-aarch64 audio-studio-mcp`。用安装脚本时，现在的 `install.sh` 会让 uv 使用 arm64 的 Python，并重建这样的 `.venv`，重新运行 `./install.sh` 即可。如果你自己设置了 `UV_PYTHON`，请改成 arm64 版：`UV_PYTHON=cpython-3.11-macos-aarch64 ./install.sh`。
</details>

<details>
<summary><b>能生成带人声的歌吗？</b></summary>

可以。安装可选的 YuE2 后，在 Web UI 的「歌曲」标签页或通过 `generate_song` 输入歌词和曲风，即可生成人声及伴奏。纯音乐和音效由 Stable Audio 3 生成。详见 [YuE2 安装指南（英文）](docs/song-generation.md)。
</details>

<details>
<summary><b>能说英语或其他语言吗？</b></summary>

语音合成是专为日语设计的。Irodori-TTS 也能输入英文，但效果明显差一些。效果最好的写法是：语气标签用英文，文本和描述用日语。
</details>

<details>
<summary><b>语音合成该选哪种精度？</b></summary>

没有特别需求就保持 Auto：一般用 16-bit，内存不足 16 GB 的 Mac 上用 8-bit。出成品用 16-bit；想用原始的全精度权重就选 `fp32`；在 Mac 上打草稿或内存紧张时选 8-bit。复现（replay）时总是使用文件里记录的精度。要用哪种精度，都得先用 `speech-setup --precision` 装好。
</details>

<details>
<summary><b>能用一段录音克隆声音吗？</b></summary>

只有在本人明确同意的情况下才可以。参考音频和保存声音功能只适用于你自己的声音、已获授权的声音，以及你自己设计生成的声音。冒充他人、深度伪造和意在误导他人的语音，都违反模型的伦理使用限制。Web UI 在使用参考音频前会要求你确认已取得同意。用文字描述生成的声音也可能碰巧与真实人物相似。
</details>

<details>
<summary><b>生成的音频可以商用吗？</b></summary>

本项目代码采用 MIT 许可证。商用前请查看实际使用的模型条款：[Stable Audio 3](https://huggingface.co/stabilityai/stable-audio-3-optimized)、[YuE2（英文）](docs/song-generation.md#install-when-needed) 或 [Irodori-TTS](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md)（MIT 许可证，另须遵守其伦理使用限制）。
</details>

<details>
<summary><b>8 GB 内存的 Mac 能用吗？</b></summary>

没有测试过。medium 模型加载后需要约 5–7 GB，所以建议 16 GB。小模型 `sm-music` / `sm-sfx` 会轻一些。

日语语音合成更轻。内存不足 16 GB 的 Mac 上，Auto 会选 8-bit 模型，worker 进程约占 1.9 GB 内存。开始合成语音前，会先释放已加载的 Stable Audio 3 模型。如果语音 worker 中途停止，请关掉其他占内存多的应用。
</details>

<details>
<summary><b>循环的接缝处有咔哒声。</b></summary>

循环请用 WAV 或 OGG。MP3 会在头尾加入填充，没法无缝循环。也可以把 `loop_crossfade_ms` 调长一些，或者让模型在小节线上裁切。
</details>

## 🗺️ 路线图

- [x] Apple Silicon 后端（Stable Audio 3、MLX）
- [x] 面向 NVIDIA 显卡的 Windows 后端（Stable Audio 3、PyTorch）
- [x] 本地 Web UI（`--web`）
- [x] 用一条 `uvx` 命令安装
- [x] 在聊天里试听（MCP Apps 播放器）
- [x] 用歌词在本地生成带人声的歌曲（YuE2，macOS Metal 和 Windows CUDA）
- [x] 本地日语语音合成，可保存声音（Irodori-TTS，Apple Silicon 上的 MLX 和 Windows 上的 CUDA）
- [ ] LoRA 支持（上游运行时已经支持）

欢迎提 Issue 和 Pull Request。

## ⭐ 点个 Star 支持一下

如果 Audio Studio 帮你做出了真正用上的声音，请在[仓库页面](https://github.com/kanaworksai-hue/audio-studio-mcp)顶部点一下 **⭐ Star**。免费，只要一秒，作用却不小：

- **让更多人发现它。** Star 越多，项目在 GitHub 上越容易被看到，更多做游戏、做视频的人就能用上。
- **让更新更有动力。** 每一个 Star 都在告诉我“这个东西有人在用”。这就是我继续做下一版（比如 LoRA 支持）的动力。

其他支持方式：遇到问题或有新想法，欢迎[提 Issue](https://github.com/kanaworksai-hue/audio-studio-mcp/issues)；也欢迎在 X 上分享你做的声音，并 @[KanaWorks_AI](https://x.com/KanaWorks_AI)。

## 🧩 KanaWorks 的其他免费工具

<a href="https://github.com/kanaworksai-hue/kanaworks-blender-addons/blob/main/README.zh-CN.md"><img src="https://raw.githubusercontent.com/kanaworksai-hue/kanaworks-blender-addons/main/docs/assets/banner-zh.jpg" width="640" alt="KanaWorks Blender Add-ons"></a>

- **[KanaWorks Blender Add-ons](https://github.com/kanaworksai-hue/kanaworks-blender-addons/blob/main/README.zh-CN.md)**：一键把 3D 变成漫画、手绘画、钢笔线稿、钩针玩偶或动画背景，共 8 款，免费开源。
- **[Effekseer VFX Skill](https://github.com/kanaworksai-hue/effekseer-vfx-skill)**：对 AI 智能体说一句，就能做出 Godot 和 Unity 用的游戏特效。

## 🛠️ 开发

```bash
uv run pytest                              # 离线测试，不需要模型
.venv/bin/python scripts/smoke_test.py     # 用真实模型的端到端测试（M1 上约 30 秒）
rm -rf dist && uv build && WHL=$(ls dist/*.whl)   # 用构建好的 wheel 做同样的测试（和 uvx 的运行方式一样）：
uvx --python 3.11 --from "$WHL" audio-studio-mcp setup -y
.venv/bin/python scripts/smoke_test.py --server "uvx --python 3.11 --from $WHL audio-studio-mcp"
```

Windows 上：`.venv\Scripts\python scripts\smoke_test.py`（RTX 3060 上约 45 秒，含模型加载）。

```
src/audio_studio_mcp/
  server.py            MCP 工具（与后端无关）
  runtime.py           运行时和输出的位置；uvx 安装时负责取得运行时
  firstrun.py          `audio-studio-mcp setup`
  weights.py           模型权重：检查是否已下载、下载
  prompts.py           prompt 拼接，以及发给客户端的说明
  speech_setup.py      `audio-studio-mcp speech-setup`
  speech/              日语语音合成：内置的 Irodori-TTS 和 DACVAE 推理代码、MLX 与 PyTorch 后端、声音保存
  post.py              后期处理和导出
  backends/base.py     后端接口
  backends/sa3_mlx.py  Apple Silicon 上的 Stable Audio 3（MLX）
  backends/sa3_torch.py  NVIDIA 显卡上的 Stable Audio 3（PyTorch）
  web.py               Web UI 服务（--web）及其 JSON API
  static/              Web UI（HTML/JS/CSS，无需构建）
```

新平台以新后端的形式加到 `backends/` 里。

## 📄 许可证与致谢

- **本项目：** [MIT](LICENSE)。
- **Stable Audio 3 运行时：** 由 `setup`（安装脚本则是 `vendor/`）按固定的 commit 下载，© Stability AI，MIT 协议。
- **Stable Audio 3 模型权重：** 适用 [Stability AI Community License](https://huggingface.co/stabilityai/stable-audio-3-optimized)。权重从 Hugging Face 下载（macOS：`stable-audio-3-optimized`；Windows：`stable-audio-3-medium` 及小模型），本项目不分发。
- YuE2 模型权重和运行时：按需安装。详见 [YuE2 条款与安装指南（英文）](docs/song-generation.md#install-when-needed)。
- **Irodori-TTS：** `src/audio_studio_mcp/speech/irodori/` 中的推理代码基于 [Irodori-TTS](https://github.com/Aratako/Irodori-TTS)，© 2026 Aratako，MIT 许可证。[Irodori-TTS v5 Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) 的权重（MIT 许可证，附伦理使用限制）由 `speech-setup` 下载，本项目不分发。
- **DACVAE 编解码器：** `src/audio_studio_mcp/speech/dacvae/` 中的模块基于 [DACVAE](https://github.com/facebookresearch/dacvae)，© Meta Platforms, Inc. and affiliates，Apache-2.0（见该目录的 `NOTICE`）。Aratako 发布的 [Semantic-DACVAE-Japanese-32dim](https://huggingface.co/Aratako/Semantic-DACVAE-Japanese-32dim/tree/47376ee24834d7a05a48ebabfe3cde29b3c5e214) 权重（MIT 许可证）由 `speech-setup` 下载。
- **感谢 [speech.cpp](https://github.com/nyosegawa/speech.cpp)**（MIT 许可证）提供的设计思路：声音缓存、把参考音频标准化到 −16 LUFS、按段落接续生成。本项目没有使用它的代码。
- **品牌：** KanaWorks_AI 名称、logo 和 Kana 形象版权归东京AI映像合同会社所有，**不在** MIT 授权范围内。详见 [docs/brand](docs/brand/README.md)。
- **字体：** Web UI 附带 IBM Plex Sans 字体，© IBM Corp.，采用 SIL Open Font License 1.1（[`OFL.txt`](src/audio_studio_mcp/static/fonts/OFL.txt)）。Web UI 中的 Kana 图片（[`static/brand`](src/audio_studio_mcp/static/brand/README.md)）适用上面“品牌”一条。
- **基于：** [Stable Audio 3](https://github.com/Stability-AI/stable-audio-3)、[Irodori-TTS](https://github.com/Aratako/Irodori-TTS)、[MLX](https://github.com/ml-explore/mlx)、[PyTorch](https://pytorch.org) 和 [Model Context Protocol](https://modelcontextprotocol.io)。

本项目是独立项目，与 Stability AI、Irodori-TTS 作者、Meta、Apple、NVIDIA、Anthropic 都没有关联，也未获其背书。

<br>

<div align="center">

<a href="https://x.com/KanaWorks_AI"><img src="docs/brand/kana-wave.png" width="150" alt="KanaWorks_AI 的吉祥物 Kana 在挥手"></a>

<p><b><a href="https://x.com/KanaWorks_AI">KanaWorks_AI</a> 用 ♥ 制作</b></p>

<p><sub>如果 Audio Studio 帮你省了时间，点个 ⭐ 就是对更新最好的鼓励，也能让更多人看到它。更多项目：<a href="https://github.com/kanaworksai-hue">github.com/kanaworksai-hue</a></sub></p>

</div>
