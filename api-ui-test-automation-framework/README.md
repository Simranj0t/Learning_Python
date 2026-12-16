# API and UI Test Automation Framework

Python · Playwright · pytest · Postman · SQL · GitHub Actions

Automated REST API checks and end-to-end UI smoke/regression tests for a small sample shop
(Flask + SQLite, in `app/`). Backend data is validated with SQL, and a GitHub Actions quality
gate runs everything on every push. Test cases, data and scripts were drafted with Claude Code,
then reviewed and verified by hand.

## Layout
| Path | Purpose |
|---|---|
| `app/` | Sample web app (system under test) |
| `tests/api/` | REST API tests (`requests`) |
| `tests/ui/` | Playwright UI smoke + regression tests |
| `tests/db/` | SQL validation of persisted data |
| `postman/` | Postman collection with the same API checks |
| `.github/workflows/ci.yml` | Quality gate |

## Run
```bash
pip install -r requirements.txt
python -m playwright install chromium
python -m pytest                 # everything (app starts automatically)
python -m pytest -m smoke        # fast critical path
python -m pytest -m "api or db"  # no browser needed
python -m pytest --html=report.html --self-contained-html
```
Postman: run `python -m app.app`, import `postman/shop_api.postman_collection.json`
(or `newman run` it).
