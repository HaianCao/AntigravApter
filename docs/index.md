# AntigravApter

::::{container} la-hero

```{image} _static/logo-light.png
:alt: AntigravApter logo
:class: only-light
```

```{image} _static/logo-dark.png
:alt: AntigravApter logo
:class: only-dark
```

```{container} la-tagline
Use **Antigravity CLI** with the model provider you choose. Paste a base URL and an API key, pick a model, and run.
AntigravApter never modifies the official Antigravity CLI.
```

:::{container} la-actions

```{button-ref} quickstart
:color: primary
:ref-type: doc

Get started in 2 minutes
```

```{button-ref} setup-page
:color: secondary
:outline:
:ref-type: doc

Setup page guide
```

```{button-link} https://github.com/HaianCao/AntigravApter
:color: secondary
:outline:

GitHub
```

:::
::::

## What is AntigravApter?

Antigravity CLI is a coding agent that works in your terminal. It works with Google's models, or with a provider that has the Gemini API. AntigravApter converts its requests for all other providers, starts the official Antigravity CLI with your model, and keeps the session going when the provider refuses or fails a request.

```text
Antigravity CLI  ──▶  AntigravApter on your computer  ──▶  the provider and model you choose
```

You keep using Antigravity CLI as before: the same commands, tools and project files.

## Install

::::{tab-set}
:sync-group: os

:::{tab-item} Windows
:sync: windows

In **PowerShell**:

```powershell
& ([scriptblock]::Create((irm "https://raw.githubusercontent.com/HaianCao/AntigravApter/main/scripts/install.ps1")))
```

:::

:::{tab-item} Linux / macOS
:sync: unix

In a terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/HaianCao/AntigravApter/main/scripts/install.sh | bash
```

:::
::::

Then open a **new** terminal and run `agy-ca`. The setup page opens in your browser. Full details: [Installation](install.md).

## What you get

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} {octicon}`browser` Simple setup page
:class-card: la-card
:link: setup-page
:link-type: doc

Two fields: base URL and API key. Everything else is automatic.
:::

:::{grid-item-card} {octicon}`arrow-switch` Three APIs
:class-card: la-card
:link: providers
:link-type: doc

Works with providers that offer Chat Completions, Responses or Anthropic Messages.
:::

:::{grid-item-card} {octicon}`sync` Automatic retries
:class-card: la-card
:link: retries
:link-type: doc

Rate limits and temporary failures are retried for you, without resending output you already saw.
:::

:::{grid-item-card} {octicon}`terminal` One command
:class-card: la-card
:link: commands
:link-type: doc

`agy-ca` launches with your saved provider and model from any folder.
:::

:::{grid-item-card} {octicon}`lock` Keys stay local
:class-card: la-card
:link: security
:link-type: doc

Keys are stored on your computer; the setup page and gateway listen on `127.0.0.1` only.
:::

:::{grid-item-card} {octicon}`tools` Fine control when needed
:class-card: la-card
:link: config-file
:link-type: doc

Every option for your own providers, retries and limits, in one TOML file.
:::
::::

```{toctree}
:hidden:
:caption: Start here

quickstart
install
setup-page
providers
```

```{toctree}
:hidden:
:caption: Use

commands
connections
retries
troubleshooting
```

```{toctree}
:hidden:
:caption: Reference

config-file
advanced
security
development
```
