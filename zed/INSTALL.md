# Install individual Ace Data Cloud tools in Zed

Open Zed settings and merge one `context_servers` entry into your existing settings. For services with both options, choose one transport per key.

- **Local.** Install [uv](https://docs.astral.sh/uv/getting-started/installation/) first. Set `ACEDATACLOUD_API_TOKEN` in the environment used to launch Zed or in the selected server’s `env` object in your personal settings.
- **Hosted.** Open **Settings → AI → MCP Servers → Add Server → Add Remote Server**. Use the exact URL shown and complete the OAuth prompt. An existing service key can also be supplied as an Authorization header in your personal settings.
- After enabling a server, open its tool list to check its scope. Use the corresponding application permissions when you call a tool.

## Profiles

- [Google Search](#google-search) · `ace-google-search`
- [AI Chat](#ai-chat) · `ace-aichat`
- [Grok](#grok) · `ace-grok`
- [GLM](#glm) · `ace-glm`
- [Image to Text](#image-to-text) · `ace-image2text`
- [Short URL](#short-url) · `ace-shorturl`
- [Web Extractor](#web-extractor) · `ace-webextrator`
- [ACE Music](#ace-music) · `ace-music`
- [Suno](#suno) · `ace-suno`
- [Producer](#producer) · `ace-producer`
- [Fish Audio](#fish-audio) · `ace-fish`
- [Nano Banana](#nano-banana) · `ace-nano-banana`
- [GPT Image](#gpt-image) · `ace-gpt-image`
- [OpenAI](#openai) · `ace-openai`
- [Seedream](#seedream) · `ace-seedream`
- [FLUX](#flux) · `ace-flux`
- [Qwen Image](#qwen-image) · `ace-qwen-image`
- [Tripo](#tripo) · `ace-tripo`
- [Seedance](#seedance) · `ace-seedance`
- [Kling](#kling) · `ace-kling`
- [Veo](#veo) · `ace-veo`
- [Hailuo](#hailuo) · `ace-hailuo`
- [HappyHorse](#happyhorse) · `ace-happyhorse`
- [Luma](#luma) · `ace-luma`
- [MiniMax](#minimax) · `ace-minimax`
- [Wan](#wan) · `ace-wan`
- [Digital Human](#digital-human) · `ace-digitalhuman`
- [Maestro](#maestro) · `ace-maestro`

## Google Search

### Local

```json
{
  "context_servers": {
    "ace-google-search": {
      "command": "uvx",
      "args": [
        "mcp-serp"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-google-search": {
      "url": "https://serp.mcp.acedata.cloud/mcp"
    }
  }
}
```

## AI Chat

### Local

```json
{
  "context_servers": {
    "ace-aichat": {
      "command": "uvx",
      "args": [
        "mcp-aichat"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-aichat": {
      "url": "https://aichat.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Grok

### Local

```json
{
  "context_servers": {
    "ace-grok": {
      "command": "uvx",
      "args": [
        "mcp-grok"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-grok": {
      "url": "https://grok.mcp.acedata.cloud/mcp"
    }
  }
}
```

## GLM

### Local

```json
{
  "context_servers": {
    "ace-glm": {
      "command": "uvx",
      "args": [
        "mcp-glm"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-glm": {
      "url": "https://glm.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Image to Text

Image to Text installs from PyPI. The MCP Registry currently has no published Image to Text entry or hosted URL.

### Local

```json
{
  "context_servers": {
    "ace-image2text": {
      "command": "uvx",
      "args": [
        "mcp-image2text"
      ]
    }
  }
}
```

## Short URL

### Local

```json
{
  "context_servers": {
    "ace-shorturl": {
      "command": "uvx",
      "args": [
        "mcp-shorturl"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-shorturl": {
      "url": "https://shorturl.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Web Extractor

### Local

```json
{
  "context_servers": {
    "ace-webextrator": {
      "command": "uvx",
      "args": [
        "mcp-webextrator"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-webextrator": {
      "url": "https://webextrator.mcp.acedata.cloud/mcp"
    }
  }
}
```

## ACE Music

### Local

```json
{
  "context_servers": {
    "ace-music": {
      "command": "uvx",
      "args": [
        "mcp-acemusic"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-music": {
      "url": "https://acemusic.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Suno

### Local

```json
{
  "context_servers": {
    "ace-suno": {
      "command": "uvx",
      "args": [
        "mcp-suno"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-suno": {
      "url": "https://suno.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Producer

### Local

```json
{
  "context_servers": {
    "ace-producer": {
      "command": "uvx",
      "args": [
        "mcp-producer"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-producer": {
      "url": "https://producer.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Fish Audio

### Local

```json
{
  "context_servers": {
    "ace-fish": {
      "command": "uvx",
      "args": [
        "mcp-fish"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-fish": {
      "url": "https://fish.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Nano Banana

### Local

```json
{
  "context_servers": {
    "ace-nano-banana": {
      "command": "uvx",
      "args": [
        "mcp-nanobanana-pro"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-nano-banana": {
      "url": "https://nanobanana.mcp.acedata.cloud/mcp"
    }
  }
}
```

## GPT Image

The local `gpt-image` profile exposes five image tools. For the full hosted OpenAI toolset, use [OpenAI](#openai).

### Local

```json
{
  "context_servers": {
    "ace-gpt-image": {
      "command": "uvx",
      "args": [
        "mcp-openai-pro",
        "--profile",
        "gpt-image"
      ]
    }
  }
}
```

## OpenAI

The hosted endpoint exposes the full OpenAI toolset. If your earlier hosted example used `ace-gpt-image` with this URL, use `ace-openai` when updating that entry.

### Hosted

```json
{
  "context_servers": {
    "ace-openai": {
      "url": "https://openai.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Seedream

### Local

```json
{
  "context_servers": {
    "ace-seedream": {
      "command": "uvx",
      "args": [
        "mcp-seedream-pro"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-seedream": {
      "url": "https://seedream.mcp.acedata.cloud/mcp"
    }
  }
}
```

## FLUX

### Local

```json
{
  "context_servers": {
    "ace-flux": {
      "command": "uvx",
      "args": [
        "mcp-flux-pro"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-flux": {
      "url": "https://flux.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Qwen Image

### Local

```json
{
  "context_servers": {
    "ace-qwen-image": {
      "command": "uvx",
      "args": [
        "mcp-qwen-image"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-qwen-image": {
      "url": "https://qwen-image.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Tripo

### Local

```json
{
  "context_servers": {
    "ace-tripo": {
      "command": "uvx",
      "args": [
        "mcp-tripo"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-tripo": {
      "url": "https://tripo.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Seedance

### Local

```json
{
  "context_servers": {
    "ace-seedance": {
      "command": "uvx",
      "args": [
        "mcp-seedance"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-seedance": {
      "url": "https://seedance.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Kling

### Local

```json
{
  "context_servers": {
    "ace-kling": {
      "command": "uvx",
      "args": [
        "mcp-kling"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-kling": {
      "url": "https://kling.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Veo

### Local

```json
{
  "context_servers": {
    "ace-veo": {
      "command": "uvx",
      "args": [
        "mcp-veo"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-veo": {
      "url": "https://veo.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Hailuo

### Local

```json
{
  "context_servers": {
    "ace-hailuo": {
      "command": "uvx",
      "args": [
        "mcp-hailuo"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-hailuo": {
      "url": "https://hailuo.mcp.acedata.cloud/mcp"
    }
  }
}
```

## HappyHorse

### Local

```json
{
  "context_servers": {
    "ace-happyhorse": {
      "command": "uvx",
      "args": [
        "mcp-happyhorse"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-happyhorse": {
      "url": "https://happyhorse.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Luma

### Local

```json
{
  "context_servers": {
    "ace-luma": {
      "command": "uvx",
      "args": [
        "mcp-luma"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-luma": {
      "url": "https://luma.mcp.acedata.cloud/mcp"
    }
  }
}
```

## MiniMax

### Local

```json
{
  "context_servers": {
    "ace-minimax": {
      "command": "uvx",
      "args": [
        "mcp-minimax"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-minimax": {
      "url": "https://minimax.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Wan

### Local

```json
{
  "context_servers": {
    "ace-wan": {
      "command": "uvx",
      "args": [
        "mcp-wan"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-wan": {
      "url": "https://wan.mcp.acedata.cloud/mcp"
    }
  }
}
```

## Digital Human

Digital Human has a published Python package and a stdio entry in the MCP Registry. Its registry record has no hosted URL.

### Local

```json
{
  "context_servers": {
    "ace-digitalhuman": {
      "command": "uvx",
      "args": [
        "mcp-digitalhuman"
      ]
    }
  }
}
```

## Maestro

### Local

```json
{
  "context_servers": {
    "ace-maestro": {
      "command": "uvx",
      "args": [
        "mcp-maestro"
      ]
    }
  }
}
```

### Hosted

```json
{
  "context_servers": {
    "ace-maestro": {
      "url": "https://maestro.mcp.acedata.cloud/mcp"
    }
  }
}
```
