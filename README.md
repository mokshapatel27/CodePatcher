# CodePatcher (SecuTransformer)

CodePatcher is a VS Code extension that finds security vulnerabilities in Python code and suggests fixes.
I built it as my final-year project. It combines a classic static analyser (Bandit) with a transformer model
that I fine-tuned to tell vulnerable Python functions apart from safe ones. When you ask for a fix, an LLM
writes the patch, and the patch is then checked again by Bandit and Semgrep before you see it.

It works, but it is not perfect. The results section below shows where it does well and where it doesn't.

## How it works

```
VS Code extension (TypeScript)
        |  HTTP, localhost:8000
        v
FastAPI server (server/main_v2.py)
   /analyze  -> Bandit  +  fine-tuned UniXcoder model (saved_model_v7)   = "dual detector"
   /scan     -> scans every Python file in the workspace
   /patch    -> LLM (GPT-4.1 / Gemini / Groq) writes a fix -> re-checked with Bandit + Semgrep
   /lesson   -> short explanation of each vulnerability type
```

- **Detection:** Bandit runs on the code, and the transformer scores each function. Long files are split
  into chunks (`fast_analysis.py`). The model's threshold (0.55) is in `threshold.json`, chosen on the
  validation split only.
- **Patching:** small files are patched in one go. Files over 150 lines are patched region by region
  (`patch_regions.py`), because an LLM can't retype a whole big file without being cut off. Every patch goes
  through `patch_checks.py`, which checks that it parses, doesn't drop code, and actually removes the finding.

## Project layout

```
server/                     FastAPI server, unit tests, benchmark scripts
codepatcher/                VS Code extension (src/extension.ts, package.json, ...)
codepatcher/datasets/training/
    final_dataset_v7.csv    training data (train / test / test_real / test_ctx splits)
    build_v7.py             builds the v7 dataset
    train_v5.py             training script used for the final model (v7)
    val_threshold.py        picks the decision threshold on the validation split
file_bench/, file_bench2/   two 60-file end-to-end benchmarks (files, labels, runner, results)
break_it/                   edge cases (syntax errors, empty files, big files, ...)
demo/                       demo files used in the presentation
docs/                       final report and presentation
```

## Model download

The trained model (`saved_model_v7`, about 480 MB) is too big for GitHub, so it is not in this repo.

1. Download it from here: **[saved_model_v7 – download link](TODO-add-link-here)**
2. Unzip it so the folder sits at:
   ```
   codepatcher/datasets/training/saved_model_v7/
       config.json
       model.safetensors
       tokenizer.json
       tokenizer_config.json
       threshold.json
   ```
   The server loads the model from exactly this path (`server/main_v2.py`). If the download doesn't include
   `threshold.json`, copy `server/threshold.json` into that folder.

To try a different model folder without editing code, set `$env:CODEPATCHER_MODEL = "<folder name>"` before
starting the server.

## Installation

You need Python 3.10+, Node.js and VS Code. I developed it on Windows with PowerShell. An NVIDIA GPU helps,
but the model also runs on the CPU, just more slowly.

```powershell
cd server
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

For fixes (`/patch`) you need at least one LLM API key. Copy the template and fill it in:

```powershell
copy keys_template.ps1 keys.ps1     # then edit keys.ps1 - it is in .gitignore, never commit it
```

Detection works without any keys. Only patching needs them.

## Running the server

```powershell
cd server
.\start_server.ps1
```

This activates the venv, loads your keys if `keys.ps1` exists, and starts the server on
`http://127.0.0.1:8000`. To check that it's running, open `http://127.0.0.1:8000/health`.

## Running the extension

```powershell
cd codepatcher
npm install
```

Then open the `codepatcher` folder in VS Code and press **F5**. A second VS Code window (the Extension
Development Host) opens with the extension loaded. Open a Python file there, or run
**"CodePatcher: Scan Workspace"** from the command palette. The server has to be running first.

The files in `demo/` are good to try it on: one vulnerability, several vulnerabilities, a large file, and a
large mixed file.

## Tests

There are 35 unit tests for the checking code. They don't need a GPU, API keys or the server:

```powershell
cd server
python -m unittest discover -s tests -v
```

## Results (honest version)

**Detection on file_bench2** (60 new files, made after the rule was fixed): is the file vulnerable or clean?

| Detector | Accuracy |
|---|---|
| **Full system** (Bandit + model, final rule in `main_v2.py`) | **98.3%** (59/60) |
| Bandit Medium/High only | 91.7% |
| Old rule | 81.7% |
| Bandit any finding | 78.3% |
| Model alone | 76.7% (46/60) |

**Twin test** (`test_real` split of `final_dataset_v7.csv`, 860 functions): the model alone has to tell a real
vulnerable function from its own fixed version (430 pairs from real CVE fixes). Result: **54.7%**.

What these numbers mean:

- At the file level the full system is reliable. Bandit does most of the work, and combining it with the
  model gives the best result.
- The twin test is the hard one. The vulnerable and fixed versions often differ by a single line, and the
  model is only a little better than a coin flip at telling them apart. So the model **cannot** be trusted to
  confirm that a fix is correct by itself. That's why patches are re-checked with Bandit and Semgrep instead.
- The first 60-file benchmark (`file_bench/`) is where I chose the final rule, so I don't report it as a
  clean result. `file_bench2/` was made afterwards to test that rule on files it hadn't seen.

To re-run a benchmark (with the server running):

```powershell
python file_bench2/file_bench_eval.py
```

Other scripts in `server/`: `repair_benchmark.py` (how often the LLM patch removes the finding),
`review_patches.py` (manually score patches), `bench_large.py` (speed on large files) and `thread_test.py`
(concurrent requests).

## Limitations

- Python only.
- The model was trained on a fairly small dataset (about 6,300 training functions), so it doesn't catch subtle
  logic bugs.
- Patching depends on an external LLM API, so it needs a key and an internet connection.
- I've only tested it on Windows.
