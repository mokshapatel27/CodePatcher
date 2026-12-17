# CodePatcher (SecuTransformer)

Real-time Python vulnerability detection inside VS Code, combining a
rule-based static analyzer (Bandit) with a fine-tuned transformer
classifier (CodeBERT) — a "Dual Detector" that flags issues as you
type and surfaces disagreements between the two approaches.

Final Year Project — Project I (BTCO16706), SCET Computer Engineering.

## Architecture

Three independent pieces, each runnable on its own:

```
┌────────────────┐      HTTP       ┌──────────────────┐
│  VS Code        │  ───────────►  │  Detection Server │
│  Extension      │  ◄───────────  │  (FastAPI)         │
│  (src/)         │   diagnostics   │  (../server/)      │
└────────────────┘                 └─────────┬──────────┘
                                              │ loads
                                              ▼
                                    ┌──────────────────────┐
                                    │  Trained Model         │
                                    │  (datasets/training/   │
                                    │   saved_model_v3/)     │
                                    └──────────────────────┘
```

1. **Extension** (`src/extension.ts`) — watches open Python files,
   debounces text changes, sends code to the server, renders results
   as inline diagnostics. Shows a status bar indicator if the server
   is unreachable.
2. **Server** (`../server/main_v2.py`) — runs Bandit and the
   transformer on each request, returns both results plus a
   disagreement flag.
3. **Dataset & training pipeline** (`datasets/`) — see
   [`datasets/README.md`](./datasets/README.md) for the full
   methodology: how the training data was built, two real data-quality
   bugs that were found and fixed along the way, and current model
   performance. Worth reading before presenting this project — it's
   the strongest part of the work.

## Running it

**1. Start the detection server** (from `../server/`):
```powershell
cd ../server
venv\Scripts\activate
uvicorn main_v2:app --reload --port 8000
```
Wait for `Transformer model loaded.` before continuing.

**2. Run the extension** (from this folder, `codepatcher/`):
- Open this folder in VS Code
- Press `F5` to launch the Extension Development Host
- Open any `.py` file — detection starts automatically
- Check the bottom-right status bar for `CodePatcher: active`

**3. (Optional) Retrain or inspect the model** — see
[`datasets/README.md`](./datasets/README.md) for the full pipeline
(`preprocess_v2.py` → `generate_synthetic_data_v2.py` →
`merge_final.py` → `train_v3.py` → `tune_threshold.py`).

## Current status (honest, as of last update)

- **Bandit detection**: fully working, reliable.
- **Transformer classifier**: working and wired in, but weak —
  ~51% test accuracy, F1 0.61 (high recall, low precision). Threshold
  tuning was investigated and did not improve on the default 0.5 cutoff
  — see `datasets/README.md` for why.
- **LLM-based patch suggestion / refinement loop**: not yet started.
  This is the largest remaining piece of the original project scope.
- **CodeQL / Semgrep cross-validation**: not yet integrated — Bandit
  and the transformer are the only two detectors currently live.

## Folder structure

```
codepatcher/
├── src/                          extension source (TypeScript)
├── datasets/
│   ├── CVEFixes/                 raw data (unused in final training — see README)
│   ├── PatchEval/                raw data (used)
│   ├── archive/                  superseded scripts/outputs, kept for reference
│   ├── training/
│   │   ├── preprocess_v2.py      [canonical] Python filtering + CVEFixes cleaning
│   │   ├── generate_synthetic_data_v2.py  [canonical] 69 hand-crafted pairs
│   │   ├── merge_final.py        [canonical] combines PatchEval + synthetic
│   │   ├── final_dataset_v2.csv  [canonical] training input
│   │   ├── train_v3.py           [canonical] class-weighted fine-tuning
│   │   ├── tune_threshold.py     [canonical] threshold sweep (confirmed 0.5 is best)
│   │   ├── diagnose.py           diagnostic tool used during development
│   │   ├── inspect_samples.py    diagnostic tool used during development
│   │   └── saved_model_v3/       [canonical] trained model checkpoint
│   ├── merged_python_dataset_v2.csv
│   └── README.md                 full methodology writeup
├── package.json / tsconfig.json / esbuild.js   extension build config
└── README.md                     this file
```

`../server/` (sibling folder, not shown above) contains the FastAPI
detection server — `main.py` (Bandit-only, superseded) and
`main_v2.py` (current, dual-detector).