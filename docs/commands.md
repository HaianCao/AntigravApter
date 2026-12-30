# Commands

`agy-ca` works from any folder after installation. `-p` takes a **provider ID** (see `agy-ca providers`), `-m` an exact **model ID**.

| Command | What it does |
|---|---|
| `agy-ca` | Start Antigravity CLI with the saved provider, model and effort. Opens setup the first time. |
| `agy-ca setup` | Open the setup page. |
| `agy-ca run [-p ID] [-m MODEL] [-e EFFORT] [-- ARGS]` | Start Antigravity CLI with another provider/model for this run. |
| `agy-ca print [-p ID] [-m MODEL] -- "PROMPT"` | Non-interactive run (`agy -p`). |
| `agy-ca resume [-p ID] [-m MODEL] -- CONVERSATION_ID` | Resume a conversation. |
| `agy-ca continue [-p ID] [-m MODEL]` | Continue the most recent conversation. |
| `agy-ca providers` | List saved providers. |
| `agy-ca models -p ID` | List the provider's models. |
| `agy-ca validate` | Check the configuration file. |
| `agy-ca doctor -p ID -m MODEL` | Check a provider and model; see below. |

`-e/--effort` accepts `default`, `low`, `medium`, `high`. Everything after `--` is passed to Antigravity CLI unchanged, for example:

```bash
agy-ca print -p openrouter -m MODEL_ID -- "Explain this repository"
```

The session uses one model, and so do its subagents. To use another one, leave the session and run `agy-ca continue -m MODEL`.

:::{note}
Use `agy-ca continue` or `agy-ca resume` instead of `agy --continue` or `agy --conversation`, or the conversation continues without your provider. Inside a session, `/resume` lists earlier conversations.

The `/model` menu also lists Antigravity's own Gemini models. In a session started with `agy-ca`, choosing one changes only the name shown: your provider and model still answer. To use another model, leave the session and run `agy-ca run -m MODEL`.
:::

## Checking a provider: `doctor`

```bash
agy-ca doctor -p PROVIDER -m MODEL
```

Without `--allow-live`, `doctor` checks your configuration and makes no provider requests. With it, it sends up to eight small real requests, which **may cost money**:

```bash
agy-ca doctor -p PROVIDER -m MODEL --allow-live
```

It checks plain and streamed answers, tool calls, tool results and the conversation history, and prints one line for each.

Run `agy-ca --help` or `agy-ca COMMAND --help` for the full list of options.
