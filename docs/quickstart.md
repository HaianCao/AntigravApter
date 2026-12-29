# Quick start

Three steps, about two minutes. You need an API key from any [provider](providers.md).

## 1. Install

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

The installer adds the `agy-ca` command, the local Protoverta gateway and, if missing, the official Antigravity CLI. No administrator rights or `sudo` are needed.

## 2. Connect a provider

Open a **new** terminal (so the updated `PATH` is used) and run:

```bash
agy-ca
```

Your browser opens the setup page. In **1. Provider**:

1. Paste your provider's **Base URL** and **API key**. The base URLs of well-known providers are listed under [Providers](providers.md).
2. Select **Save provider**. Setup finds the API your provider offers and checks the key for free; nothing is generated.

```{image} images/setup-page.png
:alt: The AntigravApter setup page
:class: la-shot
```

## 3. Pick a model and run

In **2. Model**, start typing to search the provider's models (or type the exact model ID), select one, then select **Run Antigravity CLI**. The page closes and Antigravity CLI starts in the terminal.

The first time, Antigravity CLI shows its own welcome screens: the colors, and Google's terms with a box for sharing your data with Google, which you can leave empty. You do not have to sign in.

Your choice is remembered: next time just run `agy-ca` in any project folder. Run `agy-ca setup` to change it.
