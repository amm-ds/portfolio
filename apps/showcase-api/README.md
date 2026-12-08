# showcase-api

FastAPI backend for the portfolio showcase web app (`apps/showcase-web`). Enumerates all 14 case studies from `projects/*/portfolio.yaml` at startup and serves metadata, case-study stories, committed figures, live model endpoints, and the rate-limited contact-unlock route.

## Endpoints

| Route | Purpose |
|---|---|
| `GET /health` | Liveness + committed git SHA (`status`, `git_sha`) |
| `GET /projects` | Registry index of all 14 portfolio projects (`portfolio.yaml`) |
| `GET /projects/{id}` | Single project metadata + committed `metrics.json` |
| `GET /projects/{id}/story` | Structured case-study article (`story.yaml`) |
| `GET /projects/{id}/figures/{name}` | Committed Plotly JSON figure spec |
| `GET /demos` | Interactive demo catalog (`forecast-workbench`, `churn-sandbox`) |
| `POST /projects/{id}/...` | Live serving endpoints (see [SERVING.md](SERVING.md)) |
| `POST /contact/unlock` | Phone unlock endpoint (enabled when `CONTACT_PHONE` is set) |

## Quickstart

Run from the repository root:

```bash
uv run uvicorn showcase_api.main:app --port 8000
```

Set `CONTACT_PHONE` to enable `POST /contact/unlock`. Restart the server after adding or changing a project's `portfolio.yaml`. For live model serving contracts, payload schemas, and bundle loading details, see [SERVING.md](SERVING.md).

## Tests

```bash
uv run pytest apps/showcase-api/tests -q -o addopts="" --import-mode=importlib -p no:cacheprovider
```
