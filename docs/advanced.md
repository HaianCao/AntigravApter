# Advanced

## Antigravity CLI's own options

Everything after `--` goes to Antigravity CLI unchanged:

```bash
agy-ca run -- --mode plan
agy-ca run -- --add-dir ../library
```

Your own Antigravity CLI settings, permissions, MCP servers, rules and skills are used as usual. `--settings`, `--server` and `--remote-agent` are refused, because the session would no longer use your provider.

## Diagnostics

Set [`diagnostics_dir`](config-file.md#gateway-runtime) to record per-session diagnostics. Diagnostics never include prompts or keys; reopen setup and open **Recorded sessions** to view the last report. For checks against the real provider, see [`doctor`](commands.md#checking-a-provider-doctor).

## Connection details

```text
Antigravity CLI ──Gemini API──▶ Protoverta (127.0.0.1) ──▶ provider
```

Antigravity CLI speaks the Gemini API. The local [Protoverta](https://haiancao.github.io/Protoverta/) gateway converts its requests to the API of your provider and the answers back. It also retries failed requests, leaves out what the provider refuses, repairs broken answers and explains final failures. It starts and stops with the session. Antigravity CLI gets only a temporary local token.

For the session, AntigravApter adds your model with `--settings`, sets `GEMINI_API_KEY` to the local token and `GOOGLE_GEMINI_BASE_URL` to the gateway, and ignores your own values of these and of `GOOGLE_API_KEY`. The session runs with `--no-server`, because a shared server would keep the address of an earlier one. Nothing is changed outside the session.

### Model limits

Antigravity CLI is given the limits from the provider's model list. When it reports none, 128,000 tokens are assumed. Antigravity CLI shortens a long conversation only by this number, so set the right one if the model has less. Values in [`model_limits`](config-file.md#example) always win.

### What adaptation leaves out

1. When a provider refuses a request as invalid, the request is sent again at once with only its essential parts: the conversation, the tools and their results.
2. If that works, the optional parts are tried again one at a time in later requests. Only what this model refuses stays out.
3. When the session ends, one line in the terminal says what was left out. Every step is in `retry.log`.

Pictures are left out only as a last resort, and a note in the conversation tells the model that a picture is missing. An output limit above the provider's maximum, or above the room left beside the conversation, is lowered to fit.

## Google features

Every request of a session goes to your provider and the model you chose, also those for titles and subagents. Features that run at Google, such as its web search, remote agents and usage quotas, are not available. To search the web, add an MCP server with a search tool.
