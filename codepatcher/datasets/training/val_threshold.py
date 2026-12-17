"""
val_threshold.py - choose the scanning threshold for a model using ONLY the validation split (never a test set).

The validation rows are rebuilt exactly as train_v5.py does it (same grouped split, random_state=7).
Rule (fixed before looking at any held-out result):
    pick the threshold with the HIGHEST RECALL on vulnerable functions
    such that the false-alarm rate on ORDINARY functions (source real_ctx) is <= --max-fa (default 20%).

    python val_threshold.py --dataset final_dataset_v7.csv --model saved_model_v7
(stop the server first: the GPU is only 4 GB)
"""
import argparse, json
import numpy as np, pandas as pd, torch
from sklearn.model_selection import GroupShuffleSplit
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", default="final_dataset_v7.csv")
ap.add_argument("--model", default="saved_model_v7")
ap.add_argument("--max-fa", type=float, default=0.20)
ap.add_argument("--max-length", type=int, default=512)
ap.add_argument("--write", action="store_true", help="write the chosen threshold into <model>/threshold.json")
a = ap.parse_args()

df = pd.read_csv(a.dataset)
train_all = df[df["split"] == "train"].reset_index(drop=True)
_, v_idx = next(GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=7).split(train_all, groups=train_all["group_id"]))
val = train_all.iloc[v_idx].reset_index(drop=True)
y = (val["safety"].str.lower() == "vulnerable").to_numpy()
src_col = next(c for c in val.columns if c.lower() in ("source", "dataset", "origin"))
ordinary = (val[src_col] == "real_ctx").to_numpy()
twin_safe = (~y) & (~ordinary)
print(f"validation rows {len(val)}: vulnerable {y.sum()}, fixed-twin safe {twin_safe.sum()}, ordinary {ordinary.sum()}")

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
tok = AutoTokenizer.from_pretrained(a.model)
m = AutoModelForSequenceClassification.from_pretrained(a.model).to(dev).eval()
p = []
with torch.no_grad():
    for i in range(0, len(val), 8):
        enc = tok(list(val["code"][i:i + 8]), truncation=True, padding=True, max_length=a.max_length,
                  return_tensors="pt").to(dev)
        p += torch.softmax(m(**enc).logits, -1)[:, 1].cpu().tolist()
p = np.array(p)

print("\nthreshold  recall(vuln)  false-alarm(ordinary)  false-alarm(fixed twins)  precision")
best = None
for t in np.round(np.arange(0.10, 0.96, 0.05), 2):
    pred = p >= t
    rec = pred[y].mean()
    fa_o = pred[ordinary].mean() if ordinary.any() else float("nan")
    fa_t = pred[twin_safe].mean() if twin_safe.any() else float("nan")
    prec = y[pred].mean() if pred.any() else float("nan")
    ok = fa_o <= a.max_fa
    if ok and (best is None or rec > best[1]):
        best = (float(t), float(rec), float(fa_o), float(fa_t), float(prec))
    print(f"  {t:.2f}      {rec:.3f}         {fa_o:.3f}                 {fa_t:.3f}                    {prec:.3f}" + ("   ok" if ok else ""))

if best is None:
    print(f"\nno threshold keeps false alarms on ordinary code <= {a.max_fa:.0%} on validation")
else:
    t, rec, fa_o, fa_t, prec = best
    print(f"\nCHOSEN threshold {t:.2f}: recall {rec:.3f}, false alarms on ordinary code {fa_o:.3f}, on fixed twins {fa_t:.3f}, precision {prec:.3f}")
    if a.write:
        path = f"{a.model}/threshold.json"
        info = json.load(open(path))
        info["threshold_old"] = info.get("threshold")
        info["threshold"] = t
        info["chosen_by"] = f"validation only: max recall with ordinary-code false alarms <= {a.max_fa}"
        json.dump(info, open(path, "w"), indent=2)
        print("written to", path)  