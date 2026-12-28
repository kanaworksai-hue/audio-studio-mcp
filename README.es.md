<div align="center">

<img src="docs/assets/banner-es.jpg" alt="Audio Studio MCP: generación local de canciones con voz, BGM y efectos de sonido para clientes MCP" width="820">

<p>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-6b4dff?style=flat-square"></a>
  <img alt="macOS Apple Silicon" src="https://img.shields.io/badge/macOS-Apple_Silicon-111?style=flat-square&logo=apple">
  <img alt="Windows NVIDIA GPU" src="https://img.shields.io/badge/Windows-NVIDIA_GPU-76b900?style=flat-square&logo=nvidia&logoColor=white">
  <a href="https://modelcontextprotocol.io"><img alt="MCP server" src="https://img.shields.io/badge/MCP-server-19b8d6?style=flat-square"></a>
  <img alt="Python 3.10 to 3.13" src="https://img.shields.io/badge/python-3.10–3.13-3776ab?style=flat-square&logo=python&logoColor=white">
  <a href="https://github.com/kanaworksai-hue/audio-studio-mcp/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/kanaworksai-hue/audio-studio-mcp/tests.yml?style=flat-square&label=tests"></a>
  <a href="https://github.com/kanaworksai-hue/audio-studio-mcp/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/kanaworksai-hue/audio-studio-mcp?style=flat-square&logo=github&label=stars&color=f5c518"></a>
</p>

<p><a href="https://github.com/kanaworksai-hue"><img src="docs/brand/kanaworks-mark.png" height="22" alt="" align="absmiddle"></a>&nbsp;<a href="https://github.com/kanaworksai-hue"><b>Un proyecto de KanaWorks_AI</b></a></p>

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | **Español**

<!-- mcp-name: io.github.kanaworksai-hue/audio-studio-mcp -->

[🎧 Escucha los ejemplos](https://kanaworksai-hue.github.io/audio-studio-mcp/) · [Inicio rápido](#-inicio-rápido) · [Herramientas](#-herramientas) · [Interfaz web](#-interfaz-web) · [Preguntas frecuentes](#-preguntas-frecuentes) · [⭐ Dale una estrella](#-te-gusta-dale-una-estrella)

</div>

**Audio Studio MCP** le da a Claude Code, Claude Desktop, Cursor y cualquier otro cliente [MCP](https://modelcontextprotocol.io) un estudio de sonido que se ejecuta en tu propia Mac o PC con Windows. Pide música de fondo o un efecto de sonido en lenguaje natural; el modelo lo genera localmente con [Stable Audio 3](https://github.com/Stability-AI/stable-audio-3). Después puedes pedirle que lo convierta en loop, normalice la sonoridad y lo exporte para tu motor de juego o editor de video. No hay servicio en la nube ni clave de API, y generar no cuesta nada.

Para crear canciones con voz, usa el modelo opcional YuE2 e indica la letra y el estilo musical. La voz y el acompañamiento se generan en tu computadora.

Para narraciones y diálogos en japonés, el modelo opcional Irodori-TTS lee tu texto en voz alta con la voz que describas, una voz que hayas guardado o la de una persona que haya dado su consentimiento.

<p align="center">
  <img src="docs/assets/demo-en.png" alt="Una sesión real de Claude Code: una sola petición genera dos opciones de música de fondo lo-fi y un loop OGG sin cortes para Godot" width="820">
  <br><sub>Una sesión real (en inglés), resumida. Claude ajustó el loop a exactamente 11 compases para que el ritmo no se desfase al repetirse.</sub>
</p>

## ✨ Lo más destacado

<table>
<tr>
<td align="center" width="25%"><img src="docs/assets/icon-generate.png" width="72" alt=""><br><b>Generar</b><br><sub>Música de fondo, loops de instrumentos y efectos de sonido a partir de una sola frase, de 1 a 4 opciones por llamada</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-edit.png" width="72" alt=""><br><b>Editar</b><br><sub>Cambia el estilo de un clip entero, regenera un tramo o extiende una pista</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-process.png" width="72" alt=""><br><b>Pulir</b><br><sub>Loops sin cortes, fundidos, sonoridad (LUFS), WAV / OGG / FLAC a 48 kHz</sub></td>
<td align="center" width="25%"><img src="docs/assets/icon-local.png" width="72" alt=""><br><b>Local</b><br><sub>Funciona en Apple Silicon (MLX) o en una GPU NVIDIA (PyTorch). Nada sale de tu computadora</sub></td>
</tr>
</table>

- **Escucha en el chat:** en Claude Desktop y otros clientes con MCP Apps, los resultados aparecen como un reproductor dentro de la conversación. Compara versiones, exporta o pide más sin abrir ningún archivo. Consulta [Escucha en el chat](#-escucha-en-el-chat).
- **Síntesis de voz en japonés:** narraciones, frases de personajes y diálogos para juegos en japonés con Irodori-TTS v5, de forma local con MLX o CUDA. Describe una voz, guárdala y reutilízala. Consulta la [guía de síntesis de voz (en inglés)](docs/speech-generation.md).
- **Reproducible:** cada archivo va acompañado de un `.json` con su prompt, su semilla y su configuración.
- **Prompts integrados:** el servidor le enseña al cliente el formato de prompt oficial de Stable Audio 3, así que una petición como "que suene como una puerta que rechina" se convierte en un prompt que el modelo entiende.
- **La misma salida que el proyecto original:** en una Mac, los resultados con la misma semilla son idénticos bit a bit a los del CLI oficial `sa3`. En Windows, usa directamente la API oficial de PyTorch de Stable Audio 3.

## 🎧 Escúchalo

### Ejemplos de canciones con voz

- [Voz en inglés · Porch Light at Dawn](https://kanaworksai-hue.github.io/audio-studio-mcp/#porch_light_at_dawn)
- [Voz en japonés · 雨上がりの坂道](https://kanaworksai-hue.github.io/audio-studio-mcp/#ameagari_no_sakamichi)

### Música instrumental y efectos de sonido

La música instrumental y los efectos de la tabla se generaron con Stable Audio 3 en una Mac M1, sin edición manual. **[Abrir la página de ejemplos →](https://kanaworksai-hue.github.io/audio-studio-mcp/)**

| | Ejemplo | Prompt |
|---|---|---|
| <img src="docs/samples/lofi_cafe.svg" width="200" alt=""> | [**Café lo-fi**](https://kanaworksai-hue.github.io/audio-studio-mcp/#lofi_cafe)<br><sub>música · 30 s · 85 BPM</sub> | Lo-fi hip-hop chill track with mellow electric piano, soft vinyl crackle, low-pass filtered drums… |
| <img src="docs/samples/epic_orchestral.svg" width="200" alt=""> | [**Orquestal épico**](https://kanaworksai-hue.github.io/audio-studio-mcp/#epic_orchestral)<br><sub>música · 30 s</sub> | Epic cinematic orchestral trailer music with thundering taiko drums, soaring French horns… |
| <img src="docs/samples/chiptune_adventure.svg" width="200" alt=""> | [**Aventura chiptune**](https://kanaworksai-hue.github.io/audio-studio-mcp/#chiptune_adventure)<br><sub>música · 20 s · 150 BPM</sub> | Upbeat 8-bit chiptune adventure theme with a bright square wave lead… |
| <img src="docs/samples/glass_shatter.svg" width="200" alt=""> | [**Vidrio que se rompe**](https://kanaworksai-hue.github.io/audio-studio-mcp/#glass_shatter)<br><sub>efecto · 3 s</sub> | source: glass bottle · action: shattering on impact · material: thick green glass · space: concrete floor |
| <img src="docs/samples/rain_thunder.svg" width="200" alt=""> | [**Lluvia y truenos**](https://kanaworksai-hue.github.io/audio-studio-mcp/#rain_thunder)<br><sub>efecto · 12 s</sub> | source: heavy rain and distant thunder · space: outdoor forest at night, wide stereo |
| <img src="docs/samples/synthwave_drive_extended.svg" width="200" alt=""> | [**Synthwave, extendido**](https://kanaworksai-hue.github.io/audio-studio-mcp/#synthwave_drive_extended)<br><sub>edición · 20 s → 40 s</sub> | `edit_audio` continue: una pista de 20 segundos extendida a 40 segundos |

Los MP3 están en [`docs/samples/`](docs/samples), y los prompts y las semillas, en [`samples.json`](docs/samples/samples.json).

## 🧭 Cómo funciona

```mermaid
flowchart LR
    U["Tú<br/>“crea música de fondo para un café acogedor”"] --> C["Claude Code · Desktop<br/>Cursor · cualquier cliente MCP"]
    C -- "MCP" --> S["audio-studio-mcp<br/>generar · editar · procesar<br/>generate_song · generate_speech"]
    S --> M["Stable Audio 3<br/>MLX en Apple Silicon<br/>PyTorch en GPU NVIDIA"]
    S --> Y["YuE2<br/>Metal / CUDA"]
    S --> I["Irodori-TTS<br/>MLX / CUDA"]
    M --> F["WAV / OGG / FLAC + .json<br/>listo para juegos y video"]
    Y --> F
    I --> F
```

## 🚀 Inicio rápido

Necesitas [uv](https://docs.astral.sh/uv/) 0.9.20 o posterior y [ffmpeg](https://ffmpeg.org). No hay nada que clonar: `uvx` descarga y ejecuta el paquete publicado.

Los pasos de abajo instalan Stable Audio 3 para música instrumental y efectos. Para generar canciones con voz, ejecuta `song-setup` siguiendo la [guía de instalación de YuE2 (en inglés)](docs/song-generation.md#install-when-needed). Para la síntesis de voz en japonés, ejecuta `speech-setup` (consulta [más abajo](#opcional-habilitar-la-síntesis-de-voz-en-japonés)).

| | macOS | Windows |
|---|---|---|
| **Hardware** | Apple Silicon (M1 o posterior), se recomiendan 16 GB de RAM | GPU NVIDIA con 8 GB de VRAM o más y un controlador actualizado. Probado en una RTX 3060 de 12 GB |
| **Disco** | Unos 8 GB (modelo ~6.9 GB) | Unos 14 GB (modelo ~10.4 GB, PyTorch) |
| **uv y ffmpeg** | `brew install uv ffmpeg` | `winget install astral-sh.uv` y `winget install Gyan.FFmpeg` |
| **Licencia del modelo** | No hay que hacer nada | Necesitas una cuenta gratuita de [Hugging Face](https://huggingface.co): abre [stabilityai/stable-audio-3-medium](https://huggingface.co/stabilityai/stable-audio-3-medium) y acepta la licencia una vez |

**1. Configúralo una sola vez, en una terminal.** El comando revisa tu computadora, descarga el runtime oficial de Stable Audio 3 fijado en un commit probado, te dice cuánto pesa el modelo y te pregunta antes de descargarlo. Puedes volver a ejecutarlo sin problema: lo que ya se descargó se conserva.

```bash
# macOS
uvx --python 3.11 audio-studio-mcp setup
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp setup
```

`--torch-backend cu126` hace que uv instale la versión de PyTorch con CUDA (en PyPI solo está la versión para CPU en Windows), y `--python 3.11` evita que uv elija un Python que PyTorch todavía no admite. Si uvx responde `unexpected argument '--torch-backend'`, tu versión de uv es demasiado antigua: actualízala con `winget upgrade astral-sh.uv` (o `uv self update`). En Windows, si aún no has iniciado sesión en Hugging Face, setup te indica los pasos: acepta la licencia en la página del modelo, luego inicia sesión **en tu propia terminal** con `uvx --from huggingface_hub hf auth login` y vuelve a ejecutar setup.

De forma predeterminada, setup descarga el modelo **medium**. Si quieres los modelos pequeños y rápidos, agrega `--model sm-music`, `--model sm-sfx` o `--model all`, y define `AUDIO_STUDIO_SA3_MODEL` en la configuración de tu cliente (consulta [Configuración](#️-configuración)).

**2. Regístralo en tu cliente MCP.** Usa el mismo comando sin `setup`:

```bash
# Claude Code, macOS
claude mcp add --scope user audio-studio -- uvx --python 3.11 audio-studio-mcp
# Claude Code, Windows
claude mcp add --scope user audio-studio -- uvx --python 3.11 --torch-backend cu126 audio-studio-mcp
```

<details>
<summary><b>Claude Desktop, Codex, VS Code, Cursor y otros clientes</b></summary>

En Windows, agrega `"--torch-backend", "cu126"` después de `"3.11"` en todos los ejemplos de abajo.

**Claude Desktop** (`claude_desktop_config.json`), **Cursor** (`.cursor/mcp.json`) y la mayoría de los demás clientes:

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

Si el cliente no encuentra `uvx`, pon la ruta completa en `command` (`which uvx` en macOS, `where uvx` en Windows). Reinicia Claude Desktop después de editar el archivo.

**Codex** (`~/.codex/config.toml`). De forma predeterminada, Codex solo espera 10 segundos a que arranque un servidor y 60 segundos a que termine una llamada a una herramienta; las pistas largas necesitan más tiempo:

```toml
[mcp_servers.audio-studio]
command = "uvx"
args = ["--python", "3.11", "audio-studio-mcp"]
startup_timeout_sec = 60
tool_timeout_sec = 900
```

**VS Code** (`.vscode/mcp.json`, o **MCP: Open User Configuration**):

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

Los archivos generados se guardan en `~/AudioStudio` (define `AUDIO_STUDIO_OUTPUT_DIR` para cambiarlo). uvx se queda con la versión que instaló; para actualizar, ejecuta `uv cache clean audio-studio-mcp` y luego corre setup de nuevo.

### Opcional: habilitar canciones con voz

Audio Studio MCP 1.3.0 o posterior permite instalar YuE2 por separado de Stable Audio 3. Los pesos Q4_0 y Q8_0 se rigen por las condiciones de uso de YuE2. En macOS necesitas Apple Silicon y Xcode con el compilador de Metal. En Windows x64 necesitas una GPU NVIDIA compatible con CUDA. Consulta los controladores compatibles, las condiciones de uso del modelo y los tamaños de descarga en la [guía de instalación de YuE2 (en inglés)](docs/song-generation.md#install-when-needed).

```bash
# macOS
uvx --python 3.11 audio-studio-mcp song-setup
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp song-setup
```

Ejecuta el comando de tu plataforma y revisa las condiciones de uso del modelo cuando aparezcan. Agrega `--check` al mismo comando para verificar el entorno de ejecución, los pesos y el dispositivo sin descargar archivos. Basta con registrar el servidor MCP una sola vez para usar ambos modelos.

### Opcional: habilitar la síntesis de voz en japonés

La síntesis de voz en japonés usa Irodori-TTS v5 Small (licencia MIT) en Macs con Apple Silicon o en Windows con una GPU NVIDIA CUDA. No necesita Stable Audio 3 ni YuE2. Primero, comprueba tu equipo y los archivos instalados sin descargar nada:

```bash
# macOS
uvx --python 3.11 audio-studio-mcp speech-setup --check
```

```powershell
# Windows
uvx --python 3.11 --torch-backend cu126 audio-studio-mcp speech-setup --check
```

Después, ejecuta el mismo comando sin `--check`. El instalador muestra las restricciones éticas del modelo y solo instala si escribes `yes`. La descarga ocupa unos 5.2 GB. En modo Auto se usa precisión de 16 bits, o de 8 bits en Macs con menos de 16 GB de memoria. Para elegirla tú, agrega `--precision` (`fp32`, `16bit` o, en Mac, `8bit`). Consulta los detalles de precisión, memoria y espacio en disco en la [guía de síntesis de voz (en inglés)](docs/speech-generation.md). No necesitas volver a registrar el servidor MCP.

> [!IMPORTANT]
> La [ficha del modelo Irodori-TTS v5 Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) establece cuatro restricciones éticas, y el instalador te pide que las aceptes:
> 1. No clones ni suplantes la voz de nadie sin su consentimiento explícito.
> 2. No crees deepfakes ni voces sintéticas pensadas para engañar o difundir desinformación.
> 3. Una voz generada a partir de texto o descripciones puede parecerse por casualidad a la de una persona real. El modelo no se entrenó para imitar la voz de personas concretas.
> 4. Los desarrolladores no asumen ninguna responsabilidad por un mal uso. Eres responsable de cumplir las leyes del lugar donde vives.

> [!TIP]
> **Deja que tu agente lo instale.** Pega esto en Claude Code:
> *"Instala Audio Studio MCP (https://github.com/kanaworksai-hue/audio-studio-mcp) siguiendo las instrucciones de su README, incluidas las notas para agentes de IA."*
>
> Si también quieres canciones con voz o síntesis de voz en japonés, indícalo en tu solicitud.
>
> **Notas para agentes de IA:**
> - Si el usuario necesita BGM instrumental o efectos de sonido, instala Stable Audio 3 con el comando `setup -y` de su sistema operativo. Deja tiempo suficiente para la descarga.
> - En Windows, los pesos de Stable Audio 3 tienen acceso restringido y requieren que el usuario inicie sesión con su propia cuenta de Hugging Face. Si setup se detiene y muestra los pasos para iniciar sesión, pásaselos al usuario y espera a que te confirme que terminó; luego vuelve a ejecutar setup. Nunca le pidas al usuario que pegue su token en el chat.
> - Para canciones con voz, ejecuta primero el comando `song-setup` de la plataforma con `--check`. Si hay que instalar YuE2, muestra al usuario las condiciones de uso del modelo y el tamaño de la descarga. En una sesión no interactiva, agrega `--accept-license` solo después de que el usuario acepte las condiciones de YuE2. Vuelve a ejecutar `--check` al terminar.
> - Para la síntesis de voz en japonés, ejecuta primero el comando `speech-setup` de la plataforma con `--check`. Si hay que instalarla, muestra al usuario las restricciones éticas que imprime `speech-setup` y el tamaño de la descarga. Nunca las aceptes en nombre del usuario: agrega `--accept-terms` solo después de que el propio usuario las haya leído y haya dicho que las acepta. Vuelve a ejecutar `--check` al terminar.
> - Registra el servidor MCP una sola vez para cualquiera de estas opciones. Usa `generate_audio` para BGM y efectos. Para canciones con voz, pasa la letra original y el estilo a `generate_song` y consulta `song_status` con el ID devuelto hasta que indique `done`, `error` o `cancelled`. El WAV está disponible en `done`. Para la síntesis de voz en japonés, usa `generate_speech` y empieza el texto con una etiqueta de interpretación en inglés, como `[calm, measured narration]`.

### Alternativa: instalar desde el código fuente

Los scripts de instalación de las versiones anteriores siguen funcionando: clonan el repositorio, dejan el runtime en `vendor/` y el audio en `outputs/` dentro del propio repositorio, y todo se ejecuta desde `.venv/`.

#### macOS (Apple Silicon)

**Requisitos:**

- Mac con Apple Silicon (M1 o posterior), se recomiendan 16 GB de RAM
- Unos 8 GB de disco (modelo ~6.9 GB)
- `git` y [`ffmpeg`](https://ffmpeg.org) (`brew install ffmpeg`)

```bash
git clone https://github.com/kanaworksai-hue/audio-studio-mcp.git
cd audio-studio-mcp
./install.sh
```

El instalador instala [`uv`](https://docs.astral.sh/uv/) si hace falta, clona en `vendor/` el runtime oficial de Stable Audio 3 fijado en un commit probado, crea `.venv/` y descarga el modelo **medium** (1.4B, ~6.9 GB) desde [Hugging Face](https://huggingface.co/stabilityai/stable-audio-3-optimized). Al terminar, muestra el comando exacto para registrar el servidor:

```bash
claude mcp add --scope user audio-studio -- /path/to/audio-studio-mcp/.venv/bin/audio-studio-mcp
```

#### Windows (GPU NVIDIA)

**Requisitos:**

- Windows 10 u 11 de 64 bits con una GPU NVIDIA (8 GB de VRAM o más) y un controlador actualizado. Probado en una RTX 3060 de 12 GB
- Unos 14 GB de disco para el modelo y PyTorch
- `git` (`winget install Git.Git`) y [`ffmpeg`](https://ffmpeg.org) (`winget install Gyan.FFmpeg`)
- Una cuenta gratuita de [Hugging Face](https://huggingface.co). Los pesos de PyTorch tienen acceso restringido: abre [stabilityai/stable-audio-3-medium](https://huggingface.co/stabilityai/stable-audio-3-medium) y acepta la licencia una vez

```powershell
git clone https://github.com/kanaworksai-hue/audio-studio-mcp.git
cd audio-studio-mcp
powershell -ExecutionPolicy Bypass -File install.ps1
```

El instalador sigue los mismos pasos que en macOS, pero instala PyTorch con CUDA y descarga el checkpoint oficial de PyTorch del modelo **medium** (~10.4 GB). Si aún no has iniciado sesión en Hugging Face, te pide un token de acceso con permiso de lectura ([créalo aquí](https://huggingface.co/settings/tokens)). Si se ejecuta sin consola (por ejemplo, cuando lo inicia un agente de IA), no pregunta nada: muestra los pasos para iniciar sesión y se detiene; cuando hayas iniciado sesión, vuelve a ejecutarlo. Al terminar, muestra el comando para registrar el servidor:

```powershell
claude mcp add --scope user audio-studio -- "C:\path\to\audio-studio-mcp\.venv\Scripts\audio-studio-mcp.exe"
```

No hace falta Flash Attention: sin él, el runtime usa la implementación de atención integrada en PyTorch.

<details>
<summary><b>Claude Desktop, Cursor y otros clientes</b></summary>

Agrega esto a `claude_desktop_config.json`, `.cursor/mcp.json` o la configuración MCP de tu cliente:

```json
{
  "mcpServers": {
    "audio-studio": {
      "command": "/path/to/audio-studio-mcp/.venv/bin/audio-studio-mcp"
    }
  }
}
```

En Windows, el comando es `C:\\path\\to\\audio-studio-mcp\\.venv\\Scripts\\audio-studio-mcp.exe` (con las barras invertidas duplicadas en JSON).
</details>

<details>
<summary><b>Opciones del instalador</b></summary>

| macOS | Windows | Qué hace |
|---|---|---|
| `--model all` | `-Model all` | Descarga también los modelos pequeños y rápidos `sm-music` y `sm-sfx` (+2.6 GB en macOS, +7 GB en Windows) |
| `--skip-weights` | `-SkipWeights` | No descarga los pesos ahora; se descargan en la primera generación |
| `-y` | `-Yes` | Instala `uv` sin preguntar |

En macOS, las descargas son anónimas; iniciar sesión con `hf auth login` aumenta el límite de solicitudes de Hugging Face. En Windows, los pesos de PyTorch tienen acceso restringido: acepta la licencia en la página de cada modelo que descargues ([medium](https://huggingface.co/stabilityai/stable-audio-3-medium), [small-music](https://huggingface.co/stabilityai/stable-audio-3-small-music), [small-sfx](https://huggingface.co/stabilityai/stable-audio-3-small-sfx)) e inicia sesión.
</details>

Después, solo tienes que pedírselo:

- "Hazme un loop lo-fi de 60 segundos a 85 BPM como música de fondo para una escena en una cafetería. Dame 3 opciones."
- "Necesito el sonido de una puerta de madera pesada que se cierra de golpe en un pasillo de piedra. Expórtalo en OGG para Godot."
- "Alarga esta pista a 90 segundos y normalízala a −16 LUFS."
- "Lee este anuncio de la tienda en japonés con una voz femenina alegre y cercana. Dame 2 versiones."

## 🧰 Herramientas

| Herramienta | Qué hace |
|---|---|
| `generate_audio` | Genera a partir de texto música de fondo, un loop/stem de instrumento o un efecto de sonido. De 1 a 4 opciones por llamada, `bpm` y campos estructurados para efectos de sonido |
| `generate_song` | Genera voz y acompañamiento con YuE2 a partir de una letra y un estilo |
| `song_status` | Consulta el progreso de la generación y obtiene la canción cuando está lista |
| `cancel_song` | Cancela una tarea de generación en cola o en curso |
| `generate_speech` | Genera voz hablada en japonés a partir de texto con Irodori-TTS: con una voz guardada, un audio de referencia usado con consentimiento o una descripción de la voz, y opcionalmente una descripción del estilo. De 1 a 4 versiones y replay |
| `voices` | Guarda una voz a partir de un audio usado con consentimiento (también sirven los WAV generados), muestra las voces guardadas o elimina una |
| `edit_audio` | `variation` (cambia el estilo del clip entero), `inpaint` (regenera un tramo), `continue` (extiende la pista). De 1 a 4 opciones |
| `process_audio` | Recorte → recorte de silencios → mono → remuestreo / sonoridad → loop sin cortes → fundidos → normalización de picos o techo → WAV / OGG / FLAC. Nunca modifica el archivo de entrada |
| `unload_models` | Libera de inmediato la memoria de los modelos |

<details>
<summary><b>Notas sobre los parámetros</b></summary>

- **`audio_type`**: `music` / `instrument` / `sfx` / `raw`. El servidor agrega el prefijo con el que se entrenó el modelo (`TrackType: Music, VocalType: Instrumental,` …). Sin el prefijo de SFX, los efectos de sonido suelen salir como música.
- **`variations`**: de 1 a 4 opciones, con las semillas `seed, seed+1, …`. Usa `seed: -1` u omite `seed` para obtener una semilla aleatoria.
- **`sound_source` / `sound_action` / `sound_material` / `sound_space`**: describen un efecto de sonido según qué lo produce, cómo evoluciona, su textura y el espacio en el que suena.
- **`peak_ceiling_db`** (predeterminado −1): un techo de seguridad. Los picos que lo superan se bajan y el audio más silencioso nunca se amplifica. Usa `process_audio` para normalizar.
- **Normalización de `process_audio`**: `peak` es lo habitual para efectos de sonido. `loudness` normaliza a un valor objetivo en LUFS: −14 para streaming/video, −16 para música de fondo de juegos, −23 para TV y radio (broadcast).

- **`generate_speech`**: empieza `text` con una etiqueta de interpretación en inglés, como `[calm, measured narration]`. Usa solo uno de estos: `voice`, `reference_audio` o `voice_caption`. `precision` admite `auto`, `fp32`, `16bit` o `8bit` (solo en Mac). Más detalles en la [guía de síntesis de voz (en inglés)](docs/speech-generation.md#generate-speech).

Los archivos generados son WAV estéreo de 44.1 kHz y 24 bits (los de síntesis de voz son WAV mono de 48 kHz y 24 bits), y se guardan en la carpeta de salida (`~/AudioStudio`, o `outputs/` en una instalación desde el código fuente; consulta `AUDIO_STUDIO_OUTPUT_DIR`). Junto a cada uno hay un `<name>.json`. Los archivos procesados conservan la información de generación original en `source`.
</details>

## 🌐 Interfaz web

¿Prefieres hacer clic en lugar de chatear? El mismo servidor incluye una página web local donde puedes generar música de fondo, efectos de sonido, canciones y voz hablada en japonés, comparar las opciones, editarlas (crear una variación, reemplazar una parte, extenderlas), exportarlas para tu juego o video y explorar en la biblioteca todo lo que has creado.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-generate-en-dark.png">
  <img src="docs/assets/webui-generate-en-light.png" alt="Interfaz web, página de generación: dos versiones de una pista lo-fi para comparar y un efecto de sonido de pasos" width="820">
</picture>
<br><br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-edit-en-dark.png">
  <img src="docs/assets/webui-edit-en-light.png" alt="Interfaz web, página de edición: una parte seleccionada de la forma de onda, lista para reemplazarse, con el original y dos versiones nuevas para comparar" width="820">
</picture>
</p>

```bash
uvx --python 3.11 audio-studio-mcp --web 8765
```

Se abre http://127.0.0.1:8765/ en tu navegador. Agrega `--no-browser` para iniciarlo sin abrir el navegador, o `--preload` para cargar el modelo al arrancar. Presiona Ctrl+C para detenerlo. En Windows, agrega `--torch-backend cu126` después de `3.11`. Si instalaste desde el código fuente: `.venv/bin/audio-studio-mcp --web 8765` (Windows: `.venv\Scripts\audio-studio-mcp.exe --web 8765`).

La página y tus clientes MCP pueden compartir un solo proceso y un solo modelo cargado: el mismo puerto también expone MCP en `/mcp`. Regístralo una vez y usa ambos al mismo tiempo. Las solicitudes de la página y las de los agentes comparten la misma cola.

```bash
claude mcp add --scope user --transport http audio-studio http://127.0.0.1:8765/mcp
```

- Los archivos se guardan en la carpeta de salida (`~/AudioStudio`, `outputs/` en una instalación desde el código fuente, o `AUDIO_STUDIO_OUTPUT_DIR`). La biblioteca muestra esa carpeta y el editor trabaja con los archivos que contiene.
- La interfaz web está disponible en inglés, japonés y chino, y usa el idioma de tu navegador; puedes cambiarlo en la configuración. Las capturas están en inglés porque la interfaz no está disponible en español.

> [!WARNING]
> La interfaz web es solo para uso en tu propia computadora: solo escucha en `127.0.0.1` y no pide iniciar sesión. No la expongas a otras máquinas (con redirección de puertos, un proxy inverso o un túnel): cualquiera que pueda abrirla puede usar tu GPU y escribir archivos en tu carpeta de salida.

### Canciones con voz

La pestaña **Songs** de la interfaz web y la herramienta MCP `generate_song` generan voz y acompañamiento a partir de una letra con el modelo opcional YuE2, en Macs con Apple Silicon o en Windows x64 con una GPU NVIDIA CUDA. El modo Auto usa los valores de RAM y VRAM para recomendar un perfil. Puedes probar manualmente cualquiera de los perfiles instalados. Consulta los términos del modelo, los tamaños de descarga y los ajustes del modo Auto en la [guía de instalación y uso de canciones (en inglés)](docs/song-generation.md).

### Síntesis de voz en japonés

La pestaña **Speech** convierte texto japonés en voz hablada con el modelo opcional Irodori-TTS. Escribe el texto (los ejemplos te ayudan a empezar) y define la voz: descríbela, selecciona una voz guardada o, tras marcar la casilla de consentimiento, usa un audio de referencia de la carpeta de salida. Si quieres, agrega una descripción del estilo y elige la precisión (Auto, FP32, 16 bits o, en Mac, 8 bits). Luego genera de 1 a 4 versiones; la semilla y el nombre del archivo están en las opciones avanzadas. Puedes guardar un resultado como voz reutilizable, exportarlo o volver a generarlo con replay. La biblioteca incluye un filtro Speech y permite volver a generar la voz con la semilla y la precisión registradas. Si la síntesis de voz aún no está instalada, la pestaña muestra el comando `speech-setup`, listo para copiar. Consulta la [guía de síntesis de voz (en inglés)](docs/speech-generation.md).

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/webui-speech-en-dark.png">
  <img src="docs/assets/webui-speech-en-light.png" alt="Interfaz web, página Speech: texto en japonés con una etiqueta de interpretación, una descripción de la voz y dos versiones para comparar" width="820">
</picture>
</p>

## 💬 Escucha en el chat

En los clientes compatibles con [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview), los resultados de `generate_audio`, `edit_audio`, `process_audio`, `generate_song` y `generate_speech` aparecen como un reproductor directamente en la conversación. No necesitas abrir los archivos tú mismo. La tarjeta de una canción muestra el progreso hasta que el WAV está listo.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/chat-player-en-dark.png">
  <img src="docs/assets/chat-player-en-light.png" alt="Reproductor en el chat: tres versiones de un loop para una mazmorra con sus formas de onda; la versión 2 se está reproduciendo y cada versión tiene los botones Use this y Export" width="820">
</picture>
<br><sub>Tres versiones de un loop para una mazmorra, salida real del modelo, en el host de referencia de MCP Apps.</sub>
</p>

- **Escucha y compara:** forma de onda, reproducir, pausar y moverte por la pista. Si cambias de versión mientras suena una, la siguiente continúa desde el mismo instante. Las teclas `1`–`9` eligen una versión y `0` reproduce el audio de antes de la edición.
- **Revisa los loops:** activa **Loop** y presiona **Hear the seam** para oír cómo el final empalma con el principio.
- **Elige, exporta, genera más:** **Use this** le dice al asistente qué versión elegiste. **Export** la guarda para un juego o un video con los mismos ajustes predefinidos que la interfaz web. **2 more versions** vuelve a ejecutar el mismo prompt con las semillas siguientes.
- El reproductor usa el idioma del cliente (inglés, japonés o chino) y su tema claro u oscuro; como no está disponible en español, se muestra en inglés. Nada sale de tu computadora: el servidor le envía al reproductor una vista previa comprimida de cada archivo.

| Cliente | Reproductor |
|---|---|
| Claude Desktop | ✅ |
| VS Code (GitHub Copilot) | ✅ Activa `chat.mcp.apps.enabled` (experimental) |
| Cursor, Goose y otros clientes con MCP Apps | ✅ |
| App de Codex (escritorio) | ✅ |
| Claude Code, Codex CLI y extensión para IDE, y otros clientes | Resultados en texto, igual que antes |
| claude.ai, ChatGPT | ❌ Necesitan un servidor remoto, y este se ejecuta en tu computadora |

¿No ves el reproductor, solo texto? Reinicia el cliente después de cambiar su configuración de MCP. En algunas versiones de Claude Desktop, las apps de servidores locales no aparecen en los chats normales ([anthropics/claude-ai-mcp#1069](https://github.com/anthropics/claude-ai-mcp/issues/1069)); en un chat incógnito sí aparecen. Para desactivar el reproductor, define `AUDIO_STUDIO_CHAT_PLAYER=off`.

## ⚙️ Configuración

<details>
<summary><b>Variables de entorno</b></summary>

| Variable | Valor predeterminado | Descripción |
|---|---|---|
| `AUDIO_STUDIO_OUTPUT_DIR` | `~/AudioStudio` (instalación desde el código fuente: `<repo>/outputs`) | Carpeta donde se guardan los archivos de audio |
| `AUDIO_STUDIO_IDLE_UNLOAD_MIN` | `10` | Minutos de inactividad antes de liberar los modelos (`0` = nunca) |
| `AUDIO_STUDIO_SA3_MODEL` | `medium` | `medium` (mejor calidad, hasta 380 s), `sm-music` o `sm-sfx` (pequeños y rápidos, hasta 120 s) |
| `AUDIO_STUDIO_MLX_CACHE_GB` | `1` | macOS: límite de la caché de búferes de MLX. Sin él, una generación larga puede dejar ~6 GB en caché |
| `AUDIO_STUDIO_DEVICE` | `cuda` si está disponible | Windows/Linux: dispositivo de PyTorch, p. ej. `cuda`, `cuda:1` o `cpu` |
| `AUDIO_STUDIO_SA3_DIR` | lo descarga setup (instalación desde el código fuente: `<repo>/vendor/stable-audio-3`) | Usa otro checkout de stable-audio-3 |
| `AUDIO_STUDIO_HOME` | macOS `~/Library/Application Support/audio-studio-mcp`, Windows `%LOCALAPPDATA%\audio-studio-mcp` | Dónde guarda setup el runtime de Stable Audio 3 (~1 MB). Los pesos de Stable Audio 3 se quedan en la caché de Hugging Face. Aquí también se almacenan el modelo de síntesis de voz en japonés y las voces guardadas |
| `AUDIO_STUDIO_BACKEND` | `auto` | `auto`, `sa3-mlx` (Apple Silicon) o `sa3-torch` (PyTorch, NVIDIA) |
| `AUDIO_STUDIO_FFMPEG` | `ffmpeg` en `PATH` | Ruta a ffmpeg |
| `AUDIO_STUDIO_SPEECH_PRECISION` | `auto` | Precisión de la síntesis de voz en japonés cuando la llamada no indica ninguna: `auto`, `fp32`, `16bit` u `8bit` (solo en Mac). Auto elige `16bit`, u `8bit` en Macs con menos de 16 GB de memoria |
| `AUDIO_STUDIO_CHAT_PLAYER` | `auto` | [Reproductor en el chat](#-escucha-en-el-chat): `auto` para los clientes que anuncian compatibilidad con MCP Apps, `off` para usar solo texto en todos, `on` también para los clientes que muestran MCP Apps sin anunciarlo (en ese caso, los clientes sin MCP Apps muestran su herramienta auxiliar en la lista de herramientas) |

Pásalas con `claude mcp add ... -e NAME=value` o en el bloque `env` de la configuración de tu cliente.
</details>

<details>
<summary><b>Compartir un servidor entre sesiones</b></summary>

Normalmente, cada sesión de cliente inicia su propio proceso de servidor. Los modelos se cargan en la primera llamada y se liberan después del tiempo de inactividad. Para tener un único proceso con el modelo ya cargado para todas las sesiones, ejecútalo como servidor HTTP local. Solo escucha en `127.0.0.1`.

```bash
uvx --python 3.11 audio-studio-mcp --http 8765 --preload
claude mcp add --scope user --transport http audio-studio http://127.0.0.1:8765/mcp
```

En Windows, agrega `--torch-backend cu126` después de `3.11`. Si instalaste desde el código fuente, inicia `.venv/bin/audio-studio-mcp` (Windows: `.venv\Scripts\audio-studio-mcp.exe`) con las mismas opciones.

`--web 8765` hace lo mismo y además agrega la [interfaz web](#-interfaz-web) en el mismo puerto.
</details>

## ⚡ Rendimiento

Modelo medium en una Mac M1 con 16 GB:

| Tarea | Tiempo |
|---|---|
| Dos efectos de sonido de 3 s, arranque en frío | ~13 s |
| 20 s de música, en caliente | ~10 s (2× tiempo real) |
| Continuar hasta 35 s, incl. la carga del codificador | ~27 s |
| 15 s de música con `sm-music`, en caliente | ~1 s |

Modelo medium en Windows con una RTX 3060 de 12 GB:

| Tarea | Tiempo |
|---|---|
| Dos efectos de sonido de 3 s, arranque en frío (incl. ~20 s de carga del modelo) | ~25 s |
| 20 s de música, en caliente | ~1.3 s |
| Continuar hasta 30 s, en caliente | ~2.2 s |
| 380 s de música (el máximo), en caliente | ~15 s |
| 15 s de música con `sm-music`, en caliente | ~0.7 s |

En una Mac, los modelos cargados usan unos 5–7 GB de memoria. En la RTX 3060, el modelo medium alcanzó un pico de unos 5.3 GB de VRAM. Los modelos se liberan tras el tiempo de inactividad o con `unload_models`.

La síntesis de voz en japonés usa unos 2–3.5 GB de memoria en Mac y 5.5–8 GB de VRAM en Windows, según la precisión. Consulta la sección [Memory and time (en inglés)](docs/speech-generation.md#memory-and-time) de la guía de síntesis de voz.

## 📝 Consejos para escribir prompts

<details>
<summary><b>De la guía oficial de prompts de Stable Audio 3</b></summary>

1. **En inglés, 1–2 oraciones, hasta ~45 palabras.** Evita palabras relacionadas con la voz, como vocals, singer o lyrics.
2. **Música:** género + adjetivos → instrumentos principales → capas de apoyo → batería/ritmo → estado de ánimo. Indica el tempo en `bpm`.
   > Lo-fi hip-hop chill track with mellow electric piano, soft vinyl crackle, low-pass filtered drums and soft plucked bass for a relaxed, dreamy vibe.
3. **Efectos de sonido:** completa la fuente (source), la acción (action), el material (material) y el espacio (space).
   > source: glass bottle / action: shattering on impact, fragments scattering / material: thick green glass, sharp bright transient / space: concrete floor, close-up, dry
4. **Ajusta la duración al contenido:** impactos 1–3 s, acciones 3–6 s, ambientes 6–15 s o más, loops 6–20 s, pistas completas 120–300 s (máx. 380 s).
5. **El modelo no siempre respeta las indicaciones de tiempo**, como "clímax a los 15 s". Genera primero y luego usa `inpaint` o `continue`.
6. Los valores predeterminados `steps=8` y `cfg=1.0` son la configuración oficial. Para que el resultado siga el prompt con más fidelidad, o para usar `negative_prompt`, prueba `cfg` entre 3 y 7 (aprox. 2× más lento).
7. Los resultados varían mucho según la semilla. Pide 2–4 `variations` y elige la mejor.

La guía completa también se envía al cliente como parte de las instrucciones del servidor.
</details>

<details>
<summary><b>Síntesis de voz en japonés</b></summary>

1. **Empieza con una etiqueta de interpretación en inglés** entre corchetes, como `[calm, measured narration]`. Sin ella, la voz suele sonar plana.
2. **Marca fragmentos cortos** con etiquetas de apertura y cierre: `<whisper>`, `<emphasis>`, `<soft>`, `<fast>`, `<slow>`, `<stress>` o `<forceful>`, por ejemplo `<whisper>ここだけの話です。</whisper>`.
3. **Escribe en japonés las descripciones de la voz y del estilo.**
4. **Corrige la lectura** con kana o con ruby: `｜漢字《よみ》`. `¥1,980` se lee como `1,980円`. Escribe los contadores, nombres y fracciones difíciles tal como se pronuncian.
5. **Los textos largos** se dividen en partes por los saltos de línea y la puntuación; cada parte continúa la anterior y al final todas se unen en un solo archivo.

Más detalles en la [guía de síntesis de voz (en inglés)](docs/speech-generation.md#writing-tips).
</details>

## ❓ Preguntas frecuentes

<details>
<summary><b>¿Funciona en Windows, Linux o Mac con Intel?</b></summary>

**Windows:** sí, con una GPU NVIDIA. Consulta [Inicio rápido](#-inicio-rápido).

**Linux:** con una GPU NVIDIA usa el mismo backend de PyTorch y debería funcionar, pero no se ha probado. Usa el extra `cuda`: `uvx --python 3.11 --torch-backend cu126 --from "audio-studio-mcp[cuda]" audio-studio-mcp setup`, e inicia sesión en Hugging Face igual que en Windows.

**Las Mac con Intel y las GPU AMD** no son compatibles.

La síntesis de voz en japonés solo funciona en Apple Silicon y en Windows con una GPU NVIDIA.
</details>

<details>
<summary><b>¿Aparece "Intel Macs are not supported" en una Mac con Apple Silicon?</b></summary>

El entorno se creó con un Python x86_64 (por ejemplo, un Homebrew antiguo para Intel en `/usr/local`) que se ejecuta bajo Rosetta, así que MLX no se instaló. Con uvx, pide el Python arm64 propio de uv, tanto en setup como en la configuración de tu cliente: `uvx --python cpython-3.11-macos-aarch64 audio-studio-mcp`. Con el script de instalación, vuelve a ejecutar `./install.sh`: le pide a uv un Python arm64 y vuelve a crear ese `.venv`. Si defines `UV_PYTHON` por tu cuenta, haz que apunte a una compilación arm64: `UV_PYTHON=cpython-3.11-macos-aarch64 ./install.sh`.
</details>

<details>
<summary><b>¿Puede crear canciones con voz?</b></summary>

Sí. Instala el modelo opcional YuE2 y usa la pestaña Songs o la herramienta `generate_song` para crear voz y acompañamiento a partir de una letra y un estilo. Stable Audio 3 genera la música instrumental y los efectos de sonido. Consulta la [guía de instalación de YuE2 (en inglés)](docs/song-generation.md).
</details>

<details>
<summary><b>¿La síntesis de voz funciona en inglés u otros idiomas?</b></summary>

La síntesis de voz está pensada para el japonés. Irodori-TTS acepta texto en inglés, pero el resultado es claramente peor. Las etiquetas de interpretación se escriben en inglés; el texto y las descripciones funcionan mejor en japonés.
</details>

<details>
<summary><b>¿Qué precisión elijo para la síntesis de voz?</b></summary>

Déjala en Auto salvo que tengas un motivo para cambiarla: Auto usa 16 bits, u 8 bits en Macs con menos de 16 GB. Usa 16 bits para el trabajo final, `fp32` si quieres los pesos originales con precisión completa y 8 bits en Mac para borradores o cuando tengas poca memoria. El replay siempre usa la precisión registrada junto con el archivo. Instala con `speech-setup --precision` cada precisión que vayas a usar.
</details>

<details>
<summary><b>¿Puedo clonar una voz a partir de una grabación?</b></summary>

Solo con el consentimiento explícito de la persona a quien pertenece la voz. El audio de referencia y las voces guardadas sirven para tu propia voz, para voces que tienes permiso de usar y para voces que tú mismo diseñaste y generaste. Suplantar a alguien, crear deepfakes o generar voces para engañar incumple las restricciones éticas del modelo. La interfaz web te pide confirmar el consentimiento antes de usar un audio de referencia. Una voz creada a partir de una descripción puede parecerse por casualidad a la de una persona real.
</details>

<details>
<summary><b>¿Puedo usar el audio generado con fines comerciales?</b></summary>

El código del proyecto tiene licencia MIT. Antes de usar el audio comercialmente, consulta las condiciones del modelo con el que lo generaste: [Stable Audio 3](https://huggingface.co/stabilityai/stable-audio-3-optimized), [YuE2 (en inglés)](docs/song-generation.md#install-when-needed) o [Irodori-TTS](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) (MIT, con restricciones éticas).
</details>

<details>
<summary><b>¿Funciona en una Mac de 8 GB?</b></summary>

No se ha probado. El modelo medium necesita unos 5–7 GB mientras está cargado, así que se recomiendan 16 GB. Los modelos pequeños `sm-music` / `sm-sfx` son más ligeros.

La síntesis de voz en japonés es todavía más ligera. En Macs con menos de 16 GB, Auto elige el modelo de 8 bits, que ocupa unos 1.9 GB de memoria en su proceso de trabajo. Antes de sintetizar, se liberan los modelos de Stable Audio 3 que estén cargados. Si ese proceso se detiene, cierra otras aplicaciones pesadas.
</details>

<details>
<summary><b>Se escucha un clic donde el loop vuelve a empezar.</b></summary>

Usa WAV u OGG para los loops. El MP3 agrega silencio de relleno al principio y al final, así que no se puede repetir sin cortes. También puedes probar un `loop_crossfade_ms` más largo, o pedirle al modelo que corte justo al final de un compás.
</details>

## 🗺️ Hoja de ruta

- [x] Backend para Apple Silicon (Stable Audio 3, MLX)
- [x] Backend para Windows con GPU NVIDIA (Stable Audio 3, PyTorch)
- [x] Interfaz web local (`--web`)
- [x] Instalación con un solo comando con `uvx`
- [x] Escucha en el chat (reproductor con MCP Apps)
- [x] Generación local de canciones con voz a partir de letras (YuE2, Metal en macOS y CUDA en Windows)
- [x] Síntesis de voz local en japonés con voces guardadas (Irodori-TTS, MLX en Apple Silicon y CUDA en Windows)
- [ ] Compatibilidad con LoRA (el runtime original ya es compatible)

Los issues y los pull requests son bienvenidos.

## ⭐ ¿Te gusta? Dale una estrella

Si terminaste usando algún sonido creado con Audio Studio, haz clic en **⭐ Star** en la parte superior de la [página del repositorio](https://github.com/kanaworksai-hue/audio-studio-mcp). Es gratis, toma un segundo y ayuda más de lo que parece:

- **Más gente lo descubre.** Las estrellas hacen que el proyecto sea más fácil de encontrar en GitHub, así que más desarrolladores de juegos y creadores de video pueden usarlo.
- **Me anima a seguir actualizándolo.** Cada estrella me confirma que a alguien le resulta útil. Eso es lo que me motiva a seguir trabajando en la próxima actualización, como la compatibilidad con LoRA.

Otras formas de ayudar: [abre un issue](https://github.com/kanaworksai-hue/audio-studio-mcp/issues) para reportar un error o proponer una idea, o comparte en X un sonido que hayas creado y etiqueta a [@KanaWorks_AI](https://x.com/KanaWorks_AI).

## 🧩 Más herramientas gratuitas de KanaWorks

<a href="https://github.com/kanaworksai-hue/kanaworks-blender-addons/blob/main/README.es.md"><img src="https://raw.githubusercontent.com/kanaworksai-hue/kanaworks-blender-addons/main/docs/assets/banner-es.jpg" width="640" alt="KanaWorks Blender Add-ons"></a>

- **[KanaWorks Blender Add-ons](https://github.com/kanaworksai-hue/kanaworks-blender-addons/blob/main/README.es.md)**: 8 complementos gratuitos y de código abierto que convierten el 3D en cómics, pinturas, dibujos a tinta, muñecos de ganchillo o fondos de anime con un clic.
- **[Effekseer VFX Skill](https://github.com/kanaworksai-hue/effekseer-vfx-skill)**: efectos para juegos en Godot y Unity; solo pídeselo a tu agente de IA.

## 🛠️ Desarrollo

```bash
uv run pytest                              # pruebas sin conexión, no necesitan el modelo
.venv/bin/python scripts/smoke_test.py     # de extremo a extremo con el modelo real (~30 s en una M1)
rm -rf dist && uv build && WHL=$(ls dist/*.whl)   # lo mismo con el wheel compilado, tal como lo ejecuta uvx:
uvx --python 3.11 --from "$WHL" audio-studio-mcp setup -y
.venv/bin/python scripts/smoke_test.py --server "uvx --python 3.11 --from $WHL audio-studio-mcp"
```

En Windows: `.venv\Scripts\python scripts\smoke_test.py` (~45 s en una RTX 3060, incluida la carga del modelo).

```
src/audio_studio_mcp/
  server.py            herramientas MCP (independientes del backend)
  runtime.py           dónde están el runtime y las salidas; descarga el runtime en instalaciones con uvx
  firstrun.py          `audio-studio-mcp setup`
  weights.py           pesos del modelo: qué está descargado y cómo se descarga
  prompts.py           construcción de prompts y las instrucciones que se envían a los clientes
  speech_setup.py      `audio-studio-mcp speech-setup`
  speech/              síntesis de voz en japonés: inferencia de Irodori-TTS y DACVAE incluida en el proyecto, backends MLX y PyTorch, voces guardadas
  post.py              posprocesamiento y exportación
  backends/base.py     interfaz de backend
  backends/sa3_mlx.py  Stable Audio 3 en Apple Silicon (MLX)
  backends/sa3_torch.py  Stable Audio 3 en GPU NVIDIA (PyTorch)
  web.py               servidor de la interfaz web (--web) y su API JSON
  static/              interfaz web (HTML/JS/CSS, sin paso de compilación)
```

Para agregar una plataforma nueva, crea otro backend en `backends/`.

## 📄 Licencia y créditos

- **Este proyecto:** [MIT](LICENSE).
- **Runtime de Stable Audio 3:** lo descarga `setup` (o los scripts de instalación, en `vendor/`) en un commit fijo. Es © Stability AI y tiene licencia MIT.
- **Pesos de Stable Audio 3:** están bajo la [Stability AI Community License](https://huggingface.co/stabilityai/stable-audio-3-optimized). Se descargan desde Hugging Face (macOS: `stable-audio-3-optimized`; Windows: `stable-audio-3-medium` y los modelos pequeños) y no se distribuyen aquí.
- Los pesos y el entorno de ejecución de YuE2 se instalan cuando los necesitas. Consulta las [condiciones y la guía de instalación (en inglés)](docs/song-generation.md#install-when-needed).
- **Irodori-TTS:** el código de inferencia de `src/audio_studio_mcp/speech/irodori/` deriva de [Irodori-TTS](https://github.com/Aratako/Irodori-TTS), © 2026 Aratako, licencia MIT. Los pesos de [Irodori-TTS v5 Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small/blob/4d96f8a7c51ae62c70b89ee34b735e521eb074c6/README.md) (MIT, con restricciones éticas) los descarga `speech-setup`; no se distribuyen aquí.
- **Códec DACVAE:** los módulos de `src/audio_studio_mcp/speech/dacvae/` derivan de [DACVAE](https://github.com/facebookresearch/dacvae), © Meta Platforms, Inc. and affiliates, Apache-2.0 (consulta el `NOTICE` de esa carpeta). Los pesos de [Semantic-DACVAE-Japanese-32dim](https://huggingface.co/Aratako/Semantic-DACVAE-Japanese-32dim/tree/47376ee24834d7a05a48ebabfe3cde29b3c5e214), de Aratako (MIT), los descarga `speech-setup`.
- **Gracias a [speech.cpp](https://github.com/nyosegawa/speech.cpp)** (MIT) por las ideas de diseño: la caché de voces, las referencias normalizadas a −16 LUFS y la continuación párrafo a párrafo. No se usa nada de su código.
- **Marca:** el nombre KanaWorks_AI, el logotipo y el personaje Kana son © 東京AI映像合同会社 (Tokyo AI Visuals LLC) y **no** están cubiertos por la licencia MIT. Consulta [docs/brand](docs/brand/README.md).
- **Fuentes:** la interfaz web incluye IBM Plex Sans, © IBM Corp., bajo la SIL Open Font License 1.1 ([`OFL.txt`](src/audio_studio_mcp/static/fonts/OFL.txt)). Las imágenes de Kana en la interfaz web ([`static/brand`](src/audio_studio_mcp/static/brand/README.md)) están cubiertas por la nota sobre la marca de arriba.
- **Basado en:** [Stable Audio 3](https://github.com/Stability-AI/stable-audio-3), [Irodori-TTS](https://github.com/Aratako/Irodori-TTS), [MLX](https://github.com/ml-explore/mlx), [PyTorch](https://pytorch.org) y el [Model Context Protocol](https://modelcontextprotocol.io).

Este es un proyecto independiente. No está afiliado a Stability AI, al autor de Irodori-TTS, a Meta, Apple, NVIDIA ni Anthropic, ni cuenta con su respaldo.

<br>

<div align="center">

<a href="https://x.com/KanaWorks_AI"><img src="docs/brand/kana-wave.png" width="150" alt="Kana, la mascota de KanaWorks_AI, saludando con la mano"></a>

<p><b>Hecho con ♥ por <a href="https://x.com/KanaWorks_AI">KanaWorks_AI</a></b></p>

<p><sub>Si Audio Studio te ahorra tiempo, una ⭐ me anima a seguir actualizándolo y ayuda a que otros lo encuentren. Más proyectos: <a href="https://github.com/kanaworksai-hue">github.com/kanaworksai-hue</a></sub></p>

</div>
