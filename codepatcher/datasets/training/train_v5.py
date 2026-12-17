"""
STEP 2 - Retrain with a swappable base model (no 'datasets' library needed).

- Same grouped 80/20 split as tune_threshold_v2.py / diagnose_model.py (seed 42),
  so the test set is identical and results are comparable with saved_model_v3.
- A validation slice is carved out of TRAIN (also grouped) and used for picking the
  best epoch and the threshold. The test set is only used once, at the end.     
- Class-weighted loss, fp16 on GPU, saves model + tokenizer + threshold.json.

Run (from the training folder):
python train_v4.py --base microsoft/codebert-base      --out saved_model_v4_codebert
python train_v4.py --base microsoft/graphcodebert-base --out saved_model_v4_graphcodebert
python train_v4.py --base microsoft/unixcoder-base     --out saved_model_v4_unixcoder
"""
import argparse
import json
import random

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import precision_recall_fscore_support, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup


class CodeDS(Dataset):
    def __init__(self, codes, labels, tok, max_len):
        self.enc = tok(list(codes), truncation=True, padding="max_length",
                       max_length=max_len, return_tensors="pt")
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, i):
        return {"input_ids": self.enc["input_ids"][i],
                "attention_mask": self.enc["attention_mask"][i],
                "labels": self.labels[i]}


def predict_probs(model, loader, dev):
    model.eval()
    out = []
    with torch.no_grad():
        for b in loader:
            b = {k: v.to(dev) for k, v in b.items() if k != "labels"}
            out += torch.softmax(model(**b).logits, dim=-1)[:, 1].cpu().tolist()
    return np.array(out)


def sweep(y, p):
    rows = []
    for t in np.arange(0.05, 0.96, 0.05):
        pred = (p >= t).astype(int)
        pr, rc, f1, _ = precision_recall_fscore_support(y, pred, average="binary", zero_division=0)
        rows.append((round(float(t), 2), (pred == y).mean(), pr, rc, f1))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="final_dataset_v3.csv")
    ap.add_argument("--base", default="microsoft/codebert-base")
    ap.add_argument("--out", default="saved_model_v5")
    ap.add_argument("--epochs", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--max-length", type=int, default=512)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {dev} | base: {args.base}")

    df = pd.read_csv(args.dataset)
    df["y"] = (df["safety"].str.lower() == "vulnerable").astype(int)

    # test set = rows marked split=='test' by build_v3.py (identical to the old 74-row test set).
    # Everything else is train; validation is carved out of train (grouped).
    assert "split" in df.columns, "dataset has no 'split' column - run build_v3.py first"
    train_all = df[df["split"] == "train"].reset_index(drop=True)
    test = df[df["split"] == "test"].reset_index(drop=True)
    a_idx, v_idx = next(GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=7)
                        .split(train_all, groups=train_all["group_id"]))
    train, val = train_all.iloc[a_idx].reset_index(drop=True), train_all.iloc[v_idx].reset_index(drop=True)
    print(f"train={len(train)} val={len(val)} test={len(test)} (test is the frozen old test set)")

    tok = AutoTokenizer.from_pretrained(args.base)
    model = AutoModelForSequenceClassification.from_pretrained(args.base, num_labels=2).to(dev)

    mk = lambda d, shuffle: DataLoader(CodeDS(d["code"], d["y"].tolist(), tok, args.max_length),
                                       batch_size=args.batch, shuffle=shuffle)
    tr_dl, va_dl, te_dl = mk(train, True), mk(val, False), mk(test, False)

    counts = np.bincount(train["y"], minlength=2)
    w = torch.tensor(len(train) / (2.0 * counts), dtype=torch.float).to(dev)
    print(f"class weights (safe, vuln): {w.tolist()}")
    loss_fn = torch.nn.CrossEntropyLoss(weight=w)

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    total = len(tr_dl) * args.epochs
    sched = get_linear_schedule_with_warmup(opt, int(0.1 * total), total)
    scaler = torch.amp.GradScaler("cuda", enabled=dev.type == "cuda")

    best_auc, best_state = -1, None
    for ep in range(1, args.epochs + 1):
        model.train()
        run = 0.0
        for b in tr_dl:
            b = {k: v.to(dev) for k, v in b.items()}
            labels = b.pop("labels")
            opt.zero_grad()
            with torch.autocast(device_type=dev.type, enabled=dev.type == "cuda"):
                logits = model(**b).logits
            loss = loss_fn(logits.float(), labels)
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt); scaler.update(); sched.step()
            run += loss.item()
        pv = predict_probs(model, va_dl, dev)
        auc = roc_auc_score(val["y"], pv) if val["y"].nunique() > 1 else 0.5
        print(f"epoch {ep}/{args.epochs}  train_loss={run / len(tr_dl):.4f}  val_AUC={auc:.4f}")
        if auc > best_auc:
            best_auc = auc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    model.load_state_dict(best_state)
    print(f"\nBest val AUC: {best_auc:.4f}")

    # threshold chosen on VALIDATION (not test)
    pv = predict_probs(model, va_dl, dev)
    vs = sweep(val["y"].to_numpy(), pv)
    best_t = max(vs, key=lambda r: r[4])[0]

    pt = predict_probs(model, te_dl, dev)
    yt = test["y"].to_numpy()
    print(f"\nTEST ROC-AUC: {roc_auc_score(yt, pt):.4f}")
    print("threshold  accuracy  precision  recall    f1")
    for t, acc, pr, rc, f1 in sweep(yt, pt):
        mark = "  <-- chosen on val" if t == best_t else ""
        print(f"  {t:.2f}     {acc:.4f}    {pr:.4f}     {rc:.4f}   {f1:.4f}{mark}")

    pred = (pt >= best_t).astype(int)
    pr, rc, f1, _ = precision_recall_fscore_support(yt, pred, average="binary", zero_division=0)
    print(f"\nFINAL @ threshold {best_t}: accuracy={(pred == yt).mean():.4f} "
          f"precision={pr:.4f} recall={rc:.4f} f1={f1:.4f}")

    if "source" in test.columns:
        print("\nTEST metrics per source (at the chosen threshold):")
        for src, g in test.groupby("source"):
            ix = g.index.to_numpy()
            if len(set(yt[ix])) > 1:
                print(f"  {src:15s} n={len(ix):3d} acc={(pred[ix] == yt[ix]).mean():.3f} AUC={roc_auc_score(yt[ix], pt[ix]):.3f}")

    model.save_pretrained(args.out)
    tok.save_pretrained(args.out)
    json.dump({"threshold": best_t, "base": args.base, "val_auc": best_auc,
               "test_auc": float(roc_auc_score(yt, pt))},
              open(f"{args.out}/threshold.json", "w"), indent=2)
    print(f"\nSaved to {args.out}/  (threshold.json inside has the value to put in main_v2.py)")


if __name__ == "__main__":
    main()
