# AGENTS.md

Teaching repo: a 14-lesson Python course for medical students (Chinese). Each lesson under `lessons/lessonNN_*/` is a standalone runnable script; `docs/lessonNN.md` holds the prose. Keep examples beginner-friendly and self-contained.

## Commands

- Setup: `uv sync` (uses `uv`, not pip; deps locked in `pyproject.toml` + `uv.lock`).
- Run any lesson script: `uv run python lessons/lessonNN_.../script.py` (never invoke `python` directly — deps live in the uv venv).
- Streamlit apps: `uv run streamlit run lessons/lesson07_streamlit/dashboard.py` and `uv run streamlit run site/Home.py`.
- Lint/format: `uv run ruff check .` / `uv run ruff format .` (line-length 100).
- Tests: `uv run pytest -q`. Tests exist **only** in `lessons/lesson14_capstone/tests/`.

## Data flow between lessons

- Shared synthetic data: `data/patients_sample.csv`. Scripts locate it via `Path(__file__).resolve().parents[2] / "data" / ...` — preserve this relative-path pattern, do not hardcode absolute paths.
- Lessons are sequential: lesson05 consumes the cleaned output of lesson04 (`patients_clean.csv`). Run lessons in order when reproducing.
- All patient data is synthetic. Never wire real/PII data into online LLM calls.

## Capstone quirk (lesson14)

- Modules import each other by **bare module name** (`from search import ...`, not `from .search import ...`), so scripts only run from inside `lessons/lesson14_capstone/` or via the tests' `sys.path.insert(0, parents[1])` shim. Keep this pattern when editing capstone modules and their tests.
- The pipeline is designed to **degrade, never crash**: missing API key skips LLM summary, missing full text falls back to abstract, per-article failure is skipped and annotated. Preserve the try/except degradation when modifying `research_assistant.py`.

## LLM config (lessons 10, 11, 14)

- Loaded via `python-dotenv` (`load_dotenv()`) from a root `.env`; copy `.env.example`. Reads `OPENAI_API_KEY`, optional `OPENAI_BASE_URL` (OpenAI-compatible endpoints) and `OPENAI_MODEL`.
- Never commit `.env`. Generated artifacts (`*.png`, `*.pdf`, `*.joblib`, `patients_clean.csv`, `report.md`, `downloads/`) are gitignored — don't commit them.

## Conventions

- Docstrings, comments, and printed output are in Chinese; match the existing style.
- Each script has a module docstring with its exact `uv run` command — keep it accurate if you change how a script is invoked.
- `openspec/`, `.cursor/`, `.codex/` hold OpenSpec workflow tooling, not course content.
