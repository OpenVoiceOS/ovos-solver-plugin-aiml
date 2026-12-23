# Docker image

<!-- agent-hint
covers: the persona server image, its contents, ports and requests
source: Dockerfile, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

This page is for a user who wants the chatbot behind an HTTP API.

The image `ghcr.io/openvoiceos/ovos-solver-plugin-aiml` runs
[ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) with
one persona, `AimlBot`. It needs no key.

```bash
docker run -p 8391:8337 ghcr.io/openvoiceos/ovos-solver-plugin-aiml:dev
```

```bash
curl http://localhost:8391/openai/v1/models
curl http://localhost:8391/openai/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{"model": "AimlBot", "messages": [{"role": "user", "content": "hello"}]}'
```

The same service in a compose file:

```yaml
services:
  ovos-aiml-persona:
    image: ghcr.io/openvoiceos/ovos-solver-plugin-aiml:dev
    ports:
      - "8391:8337"
    restart: unless-stopped
```

## Contents of the image

The image installs these requirements from PyPI. It does not install the plugin
from the checkout.

- `ovos-persona>=0.9.0a9`
- `ovos-solver-aiml-plugin>=0.0.2a6`
- `ovos-persona-server[mcp]>=0.17.0a1`

The server listens on port `8337` and mounts an MCP endpoint at `/mcp`.

## Builds

The [`docker` workflow](../.github/workflows/docker.yml) builds the image on a
pull request that changes `Dockerfile`, `.dockerignore`, `pyproject.toml` or the
workflow. It does not push that build. A push to `dev` publishes the `dev` tag.

To build the image yourself, run this in the repository:

```bash
docker build -t ovos-aiml-persona .
```

---
[← Prev](python.md) · [Home](index.md) · [Next →](converters.md)
