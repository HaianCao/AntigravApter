<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/AntigravApter_black.png">
    <img src="assets/AntigravApter_white.png" width="224" alt="AntigravApter logo">
  </picture>
  <p><strong>Use Antigravity CLI with the model provider you choose.</strong></p>
  <p>Paste a base URL and an API key, pick a model, and run. AntigravApter never modifies the official Antigravity CLI.</p>
  <p>
    <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-6a43cc?style=flat-square"></a>
    <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776ab?style=flat-square&logo=python&logoColor=white">
    <img alt="Windows, Linux and macOS" src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-0078d4?style=flat-square">
    <a href="https://github.com/HaianCao/AntigravApter/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/HaianCao/AntigravApter/ci.yml?branch=main&style=flat-square&label=tests"></a>
    <a href="https://haiancao.github.io/AntigravApter/"><img alt="Documentation" src="https://img.shields.io/badge/docs-online-6a43cc?style=flat-square"></a>
  </p>
  <p><a href="https://haiancao.github.io/AntigravApter/"><strong>Documentation</strong></a> &middot; <a href="https://haiancao.github.io/AntigravApter/quickstart.html">Quick start</a> &middot; <a href="https://haiancao.github.io/AntigravApter/setup-page.html">Setup page</a> &middot; <a href="https://haiancao.github.io/AntigravApter/troubleshooting.html">Troubleshooting</a></p>
</div>

---

Antigravity CLI speaks only the Gemini API. AntigravApter lets it use any other provider: it finds out which API the provider has (Chat Completions, Responses or Anthropic Messages), starts the official CLI, and lets the local [Protoverta](https://github.com/HaianCao/Protoverta) gateway convert each request and retry, adapt and explain those that fail. Keys stay on your computer. A Google account is not needed for the models of your provider.

## Install

**Windows** (PowerShell):

```powershell
& ([scriptblock]::Create((irm "https://raw.githubusercontent.com/HaianCao/AntigravApter/main/scripts/install.ps1")))
```

**Linux / macOS**:

```bash
curl -fsSL https://raw.githubusercontent.com/HaianCao/AntigravApter/main/scripts/install.sh | bash
```

Requires Python 3.11+ (Windows can install it for you). The official Antigravity CLI is installed if missing. No administrator rights or `sudo`.

## Update

`agy-ca` tells you at start when a new version is out and asks whether to update. You can also run the **same install command again**. Your providers and API keys are kept, and the new version is checked before it replaces the current one, so a failed update leaves `agy-ca` working.

## Uninstall

**Windows** (PowerShell):

```powershell
& ([scriptblock]::Create((irm "https://raw.githubusercontent.com/HaianCao/AntigravApter/main/scripts/uninstall.ps1")))
```

**Linux / macOS**:

```bash
curl -fsSL https://raw.githubusercontent.com/HaianCao/AntigravApter/main/scripts/uninstall.sh | bash
```

This removes AntigravApter and its `PATH` entries, not the official Antigravity CLI. Your settings and keys are kept unless you choose to delete them (Windows asks; on Linux/macOS add `-s -- --delete-data` after `bash`). Options: [Installation](https://haiancao.github.io/AntigravApter/install.html).

## Use

1. Open a **new** terminal and run `agy-ca`. The setup page opens in your browser.
2. Paste your provider's base URL and API key, and select **Save provider**. Base URLs of OpenAI, Anthropic, Google Gemini, DeepSeek, OpenRouter, NVIDIA NIM, Groq and others: [Providers](https://haiancao.github.io/AntigravApter/providers.html).
3. Pick a model and select **Run Antigravity CLI**.

<p align="center"><img src="docs/images/setup-page.png" width="640" alt="AntigravApter setup page"></p>

Next time, `agy-ca` starts with your saved provider and model:

```bash
agy-ca                                # launch with saved defaults
agy-ca setup                          # change provider or model
agy-ca run -p PROVIDER -m MODEL_ID    # another provider/model for one run
agy-ca print -p PROVIDER -m MODEL_ID -- "Explain this repository"
agy-ca providers
agy-ca models -p PROVIDER
```

## Documentation

| | |
|---|---|
| [Setup page](https://haiancao.github.io/AntigravApter/setup-page.html) | Every field, model and effort |
| [Providers](https://haiancao.github.io/AntigravApter/providers.html) | Base URLs of well-known providers, choosing a model |
| [Commands](https://haiancao.github.io/AntigravApter/commands.html) | All `agy-ca` commands and `doctor` checks |
| [How it connects](https://haiancao.github.io/AntigravApter/connections.html) | What setup does for you, what is adapted automatically |
| [Automatic retry](https://haiancao.github.io/AntigravApter/retries.html) | What is retried and how to change it |
| [Configuration file](https://haiancao.github.io/AntigravApter/config-file.html) | `config.toml`, API keys, environment variables |
| [Troubleshooting](https://haiancao.github.io/AntigravApter/troubleshooting.html) | Common errors and fixes |
| [Privacy and security](https://haiancao.github.io/AntigravApter/security.html) | Where keys live and what runs locally |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the setup and checks, and [SECURITY.md](SECURITY.md) to report a security issue.

## License

AntigravApter is licensed under the [MIT License](LICENSE).
