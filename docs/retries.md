# Automatic retry

When a provider fails with a temporary error, AntigravApter waits and sends the same request again, so you only see an error when it keeps failing. The local gateway does this, and Antigravity CLI only sees the final result.

| Retried by default | Shown at once |
|---|---|
| rate limits, overloaded or unavailable providers, server errors, network failures, streams that fail before any output, backend mismatches, unrecognised errors | rejected key, no credit, unknown model, context too long, content policy, invalid request |

- Output that already reached Antigravity CLI is never sent again.
- Defaults: up to **10 retries**, about **60 s** apart (± 20 %), **30 minutes** at most. If the provider names a time, that is used instead; a short one doubles with each retry, up to 60 s.
- Antigravity CLI keeps showing that it is working while a retry waits.
- An unrecognised error that does not change is shown after 2 retries.
- If a provider takes a request and sends nothing at all, the request is sent once more after two minutes.
- Press **Esc** in Antigravity CLI to cancel; the wait stops too.
- Every decision, with the provider's error message, is written to `retry.log` in the cache folder (`%LOCALAPPDATA%\antigravapter` or `~/.cache/antigravapter`), kept under about 1 MB.

## Changing the behaviour

Add a `[retry]` table to `config.toml` (see [Configuration file](config-file.md)). Every key is optional:

```toml
[retry]
enabled = true             # false: no retries
max_retries = 10           # 0-100
delay_seconds = 60         # 0-3600
jitter = 0.2               # fraction of the delay
max_total_seconds = 1800   # stop waiting after this long
retry_classes = []         # add classes, e.g. ["model_not_found"]
no_retry_classes = []      # remove classes, e.g. ["network"]
```

| Class | Retried by default |
|---|---|
| `rate_limit`, `overloaded`, `server`, `network`, `stream_interrupted`, `backend_mismatch`, `unknown` | yes |
| `auth`, `billing`, `model_not_found`, `context_length`, `content_policy`, `invalid_request` | no |

:::{note}
A `network` retry resends a request whose generation may already have started, which some providers bill. Add `network` to `no_retry_classes` if that matters to you.
:::
