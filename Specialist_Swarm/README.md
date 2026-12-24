# Dataset Insight Swarm — Lab 8

Three specialist LLM agents collaborate under a deterministic LangGraph Supervisor. Python calculates exact CSV statistics; Ollama qwen2.5:3b interprets them, writes a report and reviews it. Conditional edges route rejected drafts back to the writer, with at most three attempts. SQLite checkpoints persist state per thread across processes.

## Windows PowerShell
From this folder:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull qwen2.5:3b
python LangGraph/src/agent.py --thread lab8 --task "Summarize sales, identify missing values, and recommend next steps."
```
Ollama must be running (start the desktop app or run `ollama serve` in another terminal if needed).

Outputs: `results/latest_run.log`, `results/approved_report.md` (on approval), `results/memory.sqlite`. Reuse the same thread to demonstrate persistent memory; use a new thread for independent tasks. The log is overwritten each run. An earlier approved report remains if a later run fails. Use `--dataset path/to/file.csv` for another CSV.

## Submission
Upload this source folder to GitHub (exclude `.venv` and SQLite database), submit its URL, `architecture.png`, and the actual successful `results/latest_run.log`. No successful LLM run is included: the build environment lacks Ollama and LangGraph installation access. Run locally to generate genuine evidence. Sample CSV is synthetic. Reviewer approval is an LLM judgment, not a guarantee of correctness.
