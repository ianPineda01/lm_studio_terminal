# LM Studio API Endpoints

Base URL: `http://<host>:<port>` (default: `http://localhost:1234`)

Authentication (optional): `Authorization: Bearer <token>`
Generate a token from the Developer page in LM Studio.

---

## Native v1 API — `/api/v1/*`

Recommended for new projects. Supports stateful chats, MCP via API, and model management.

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/chat` | Chat inference with stateful conversations, remote MCPs, and streaming load events |
| `GET`  | `/api/v1/models` | List all downloaded and loaded models |
| `POST` | `/api/v1/models/load` | Load a model into memory |
| `POST` | `/api/v1/models/unload` | Unload a model from memory |
| `POST` | `/api/v1/models/download` | Download a model |
| `GET`  | `/api/v1/models/download/status` | Check the progress of an active download |

---

## Legacy v0 API — `/api/v0/*`

Deprecated but still available. Includes enhanced inference stats (tokens/sec, TTFT).

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/api/v0/models` | List all models with architecture, quantization, and load state |
| `GET`  | `/api/v0/models/{model}` | Get info on a specific model |
| `POST` | `/api/v0/chat/completions` | Chat completions with perf stats (tok/s, TTFT) |
| `POST` | `/api/v0/completions` | Raw text completions |
| `POST` | `/api/v0/embeddings` | Generate embedding vectors |

---

## OpenAI-Compatible — `/v1/*`

Drop-in replacement for the OpenAI API. Use existing OpenAI clients by pointing `base_url` at LM Studio.

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/v1/models` | List available models |
| `POST` | `/v1/chat/completions` | Chat completions (supports tool/function calling) |
| `POST` | `/v1/completions` | Legacy text completions |
| `POST` | `/v1/embeddings` | Generate embeddings |
| `POST` | `/v1/responses` | OpenAI Responses API (added in LM Studio v0.3.29) |

**Python example:**
```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
```

---

## Anthropic-Compatible

Drop-in replacement for the Anthropic Messages API. Added in LM Studio v0.4.1.

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/v1/messages` | Anthropic Messages API format |

---

## Sources

- https://lmstudio.ai/docs/developer/rest
- https://lmstudio.ai/docs/developer/rest/endpoints
- https://lmstudio.ai/docs/developer/openai-compat
- https://lmstudio.ai/docs/developer
