"""Sisipkan bagian 8.5 (visualisasi hasil v5 + kurva validasi & loss) ke notebook, idempoten, lalu eksekusi sel-sel
itu saja (nbclient, kernel terpisah) agar output gambar tersimpan di notebook tanpa menjalankan ulang training.
  python tools/add_viz_v5.py [--no-exec]
Sel viz dijaga `if VIZ:` (VIZ = berjalan di kernel Jupyter) supaya run_v5.py hasil ekspor tidak ikut menggambar.
"""
import sys, copy
import nbformat
NB = r"C:\Users\Bertus\Project Deeplearning\Project_Deteksi_Jurnal.ipynb"
TAG = "# VIZ-v5"

MD = """## 8.5 Visualisasi hasil v5 dan kurva training

Semua gambar dibaca dari artefak yang sudah ada, tanpa training ulang:

| Gambar | Sumber data |
|---|---|
| 8.5.1 Perbandingan model (mean ± SD, 5 seed) | `Csv/*_v5_final_results.json` |
| 8.5.2 Sebaran per seed | sama |
| 8.5.3 Confusion matrix agregat @threshold tuned | sama |
| 8.5.4 Trade-off presisi–recall per kebijakan threshold | sama |
| 8.5.5 Kurva validasi per epoch (F1/P/R, 5 seed) | log run final `logs/queue3_*_final.log` |
| 8.5.6 Kurva loss train vs validasi, satu gambar per model | `Csv/train_history_*_v5_hist.json` (run riwayat seed 42) |

**Kurva loss.** Run final v5 tidak menyimpan loss per epoch. Karena itu `train_word3` sekarang mencatat riwayat ke `Csv/train_history_<tag>.json`, dan seed 42 dijalankan ulang dengan konfigurasi final:

```bash
PROTOCOL=v5 SEEDS=42 RUN_TAG=_hist SAVE_CKPT=0 LOG_TEST_LOSS=1 BERT_CKPT=indolem/indobert-base-uncased POS_W_CAP_BERT=0 python run_v5.py
```

Bobot dan angka resmi tidak disentuh. Val loss dihitung dengan bobot yang sama seperti train loss: `pos_weight` dan mask `wmask × learn`, sehingga token unseen tidak ikut. Di val tidak ada downsampling negatif, jadi nilai absolutnya **tidak sebanding** dengan train loss. Yang dibaca adalah bentuk kurvanya.

`LOG_TEST_LOSS=1` menambah garis **test** (putus-putus) dengan bobot yang sama seperti val (token positif tipe unseen dikeluarkan). Test loss hanya diagnostik: tidak dipakai untuk early stopping, pemilihan epoch, maupun threshold. Garis titik-titik abu-abu = epoch dengan F1 val terbaik (bobot yang dipakai).

Run riwayat ini tidak bitwise sama dengan run final. Run final dijalankan sebelum ada flag `DETERMINISTIC`, sehingga operasi GPU-nya tidak deterministik. F1 test seed 42 (final → riwayat):
- M1 0,7163 → 0,7163 (identik)
- M1-Plus 0,7687 → 0,7690
- M2 0,7910 → 0,7844
- M3 0,7943 → 0,7859

Selisih ini masih jauh di bawah variasi antar seed."""

SETUP = TAG + """ setup
import sys, json, re, collections
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
VIZ = "ipykernel" in sys.modules
_CSV, _FIG, _LOG = Path("Csv"), Path("figures_v2"), Path("logs")
MODELS = [("M1 BiLSTM", "m1_bilstm_v5"), ("M1-Plus", "m1plus_noaug_v5"),
          ("M2 IndoBERT", "m2_indobert_v5"), ("M3 Hybrid", "m3_hybrid_v5")]
COLORS = dict(zip([m for m, _ in MODELS], ["#868e96", "#1c7ed6", "#e8590c", "#2f9e44"]))
if VIZ:
    R5 = {m: json.load(open(_CSV / f"{t}_final_results.json", encoding="utf-8")) for m, t in MODELS}
    print({m: len(r) for m, r in R5.items()}, "seed per model")"""

C1 = TAG + """ 8.5.1 perbandingan model
if VIZ:
    metr = [("F1@tuned", lambda r: r["all_tuned"]["f1"]), ("Presisi@tuned", lambda r: r["all_tuned"]["prec"]),
            ("Recall@tuned", lambda r: r["all_tuned"]["rec"]), ("PR-AUC", lambda r: r["pr_auc"]),
            ("Recall unseen@0,5", lambda r: r["unseen_thr05"]["rec"])]
    fig, ax = plt.subplots(figsize=(12, 4.8))
    w = 0.2
    for j, (m, _) in enumerate(MODELS):
        mu = [np.mean([f(r) for r in R5[m]]) for _, f in metr]
        sd = [np.std([f(r) for r in R5[m]], ddof=1) for _, f in metr]
        x = np.arange(len(metr)) + (j - 1.5) * w
        ax.bar(x, mu, w, yerr=sd, capsize=3, label=m, color=COLORS[m])
        for xi, v in zip(x, mu):
            ax.text(xi, v + 0.02, f"{v:.2f}", ha="center", fontsize=7.5)
    ax.set_xticks(range(len(metr)), [n for n, _ in metr]); ax.set_ylim(0, 1.05); ax.set_ylabel("skor")
    ax.set_title("Protokol v5 final — test fold 0, mean ± SD 5 seed"); ax.legend(ncol=4, loc="upper right", fontsize=8)
    ax.grid(axis="y", alpha=.3); plt.tight_layout(); plt.savefig(_FIG / "v5_model_comparison.png", dpi=150); plt.show()"""

C2 = TAG + """ 8.5.2 sebaran per seed
if VIZ:
    fig, axs = plt.subplots(1, 3, figsize=(13, 4))
    for ax, (name, f) in zip(axs, [("F1@tuned", lambda r: r["all_tuned"]["f1"]), ("PR-AUC", lambda r: r["pr_auc"]),
                                   ("Recall unseen@0,5", lambda r: r["unseen_thr05"]["rec"])]):
        for j, (m, _) in enumerate(MODELS):
            v = [f(r) for r in R5[m]]
            ax.scatter(np.full(len(v), j) + np.linspace(-.12, .12, len(v)), v, color=COLORS[m], s=36, zorder=3)
            ax.hlines(np.mean(v), j - .25, j + .25, color="k", lw=1.5)
        ax.set_xticks(range(len(MODELS)), [m.replace(" ", "\\n") for m, _ in MODELS], fontsize=8)
        ax.set_title(name); ax.grid(axis="y", alpha=.3)
    fig.suptitle("Hasil per seed (titik) dan rata-rata (garis) — v5 final"); plt.tight_layout()
    plt.savefig(_FIG / "v5_per_seed.png", dpi=150); plt.show()"""

C3 = TAG + """ 8.5.3 confusion matrix agregat
if VIZ:
    fig, axs = plt.subplots(1, 4, figsize=(15, 3.6))
    for ax, (m, _) in zip(axs, MODELS):
        c = {k: sum(r["all_tuned"][k] for r in R5[m]) for k in ("tp", "fp", "fn", "tn")}
        M = np.array([[c["tn"], c["fp"]], [c["fn"], c["tp"]]], dtype=float)
        Mn = M / M.sum(1, keepdims=True)
        ax.imshow(Mn, cmap="Blues", vmin=0, vmax=1)
        for i in range(2):
            for k in range(2):
                ax.text(k, i, f"{int(M[i, k]):,}\\n({Mn[i, k]:.1%})", ha="center", va="center",
                        color="white" if Mn[i, k] > .5 else "black", fontsize=9)
        ax.set_xticks([0, 1], ["pred baku", "pred tidak baku"], fontsize=8)
        ax.set_yticks([0, 1], ["baku", "tidak baku"], fontsize=8); ax.set_title(m, fontsize=10)
    fig.suptitle("Confusion matrix @threshold tuned — jumlah 5 seed (persentase per baris)"); plt.tight_layout()
    plt.savefig(_FIG / "v5_confusion_matrix.png", dpi=150); plt.show()"""

C4 = TAG + """ 8.5.4 trade-off kebijakan threshold
if VIZ:
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    marks = {"all_thr05": ("o", "@0,5"), "all_tuned": ("s", "@tuned F1"), "all_fbeta": ("^", "@F2"), "all_pfloor": ("D", "@P≥0,80")}
    for m, _ in MODELS:
        pts = [(np.mean([r[k]["rec"] for r in R5[m]]), np.mean([r[k]["prec"] for r in R5[m]])) for k in marks]
        ax.plot(*zip(*pts), color=COLORS[m], alpha=.4)
        for (x, y), (mk, _) in zip(pts, marks.values()):
            ax.scatter(x, y, marker=mk, color=COLORS[m], s=60, zorder=3)
    for m, _ in MODELS:
        ax.plot([], [], color=COLORS[m], lw=6, label=m)
    for mk, lab in marks.values():
        ax.scatter([], [], marker=mk, color="gray", label=lab)
    ax.set_xlabel("recall (semua token)"); ax.set_ylabel("presisi"); ax.grid(alpha=.3)
    ax.set_title("Trade-off presisi–recall per kebijakan threshold (mean 5 seed)"); ax.legend(fontsize=8, ncol=2)
    plt.tight_layout(); plt.savefig(_FIG / "v5_threshold_tradeoff.png", dpi=150); plt.show()"""

C5 = TAG + """ 8.5.5 kurva validasi dari log run final
EP_RE = re.compile(r"epoch (\\d+):.*?val F1=([\\d.]+) P=([\\d.]+) R=([\\d.]+)")

def parse_val_log(path, split_marker=None):
    \"\"\"{model_idx: {seed: [(epoch, f1, p, r)]}} dari log; split_marker memisah dua model dalam satu log.\"\"\"
    out, cur, part = collections.defaultdict(dict), None, 0
    for line in open(path, encoding="utf-8", errors="replace"):
        if split_marker and split_marker in line:
            part += 1
        m = re.match(r"seed (\\d+):", line)
        if m:
            cur = int(m.group(1)); out[part][cur] = []
        m = EP_RE.search(line)
        if m and cur is not None:
            out[part][cur].append(tuple(float(x) for x in m.groups()))
    return out

if VIZ:
    _a = parse_val_log(_LOG / "queue3_m1m1p_final.log", split_marker="m1_bilstm_v5_final_results.json")
    VAL = {"M1 BiLSTM": _a[0], "M1-Plus": _a[1],
           "M2 IndoBERT": parse_val_log(_LOG / "queue3_m2_final.log")[0], "M3 Hybrid": parse_val_log(_LOG / "queue3_m3_final.log")[0]}
    print({m: {s: len(v) for s, v in d.items()} for m, d in VAL.items()}, "epoch per seed")
    fig, axs = plt.subplots(3, 4, figsize=(16, 9.5), sharex="col")
    for j, (m, _) in enumerate(MODELS):
        runs = VAL[m]
        L = max(len(v) for v in runs.values())
        for i, (name, col) in enumerate([("val F1", 1), ("val presisi", 2), ("val recall", 3)]):
            ax = axs[i, j]
            for s, v in runs.items():
                ax.plot([e[0] for e in v], [e[col] for e in v], color=COLORS[m], alpha=.35, lw=1)
            A = np.full((len(runs), L), np.nan)
            for k, v in enumerate(runs.values()):
                A[k, :len(v)] = [e[col] for e in v]
            mu, sd = np.nanmean(A, 0), np.nanstd(A, 0)
            xs = np.arange(1, L + 1)
            ax.plot(xs, mu, color=COLORS[m], lw=2.2, label="rata-rata")
            ax.fill_between(xs, mu - sd, mu + sd, color=COLORS[m], alpha=.15)
            if col == 1:
                for v in runs.values():
                    b = max(v, key=lambda e: e[1]); ax.scatter(b[0], b[1], marker="*", color="k", s=50, zorder=4)
                ax.set_title(m)
            ax.set_ylim(0, 1); ax.grid(alpha=.3)
            if j == 0:
                ax.set_ylabel(name)
            if i == 2:
                ax.set_xlabel("epoch")
    fig.suptitle("Kurva validasi per epoch — run final v5 (garis tipis = seed, tebal = rata-rata ± SD, ★ = epoch terbaik / bobot dipakai)")
    plt.tight_layout(); plt.savefig(_FIG / "v5_val_curves.png", dpi=150); plt.show()"""

C6 = TAG + """ 8.5.6 kurva loss train vs validasi (run riwayat seed 42)
if VIZ:
    HIST = {m: _CSV / f"train_history_{t}_hist.json" for m, t in MODELS}
    have = {m: p for m, p in HIST.items() if p.exists()}
    if not have:
        print("Belum ada Csv/train_history_*_v5_hist.json — jalankan perintah run riwayat di markdown 8.5.")
    # satu gambar per model, gaya sederhana: train (biru) vs validation (oranye) per epoch
    for m, p in have.items():
        H = json.load(open(p, encoding="utf-8"))
        for s, h in H.items():
            ep = [e["epoch"] for e in h["epochs"]]
            plt.figure(figsize=(6.4, 4.8))
            plt.plot(ep, [e["train_loss"] for e in h["epochs"]], label="train")
            plt.plot(ep, [e["val_loss"] for e in h["epochs"]], label="validation")
            if all(e.get("test_loss") is not None for e in h["epochs"]):   # LOG_TEST_LOSS=1 (diagnostik)
                plt.plot(ep, [e["test_loss"] for e in h["epochs"]], label="test", ls="--")
            plt.axvline(h["best_epoch"], color="gray", ls=":", lw=1)
            plt.title(f"Loss — {m} (seed {s})")
            plt.xlabel("epoch"); plt.legend()
            plt.savefig(_FIG / f"v5_loss_{dict(MODELS)[m]}.png", dpi=150); plt.show()"""

CELLS = [("markdown", MD), ("code", SETUP), ("code", C1), ("code", C2), ("code", C3), ("code", C4), ("code", C5), ("code", C6)]

nb = nbformat.read(NB, as_version=4)
nb.cells = [c for c in nb.cells if not (c.source.startswith(TAG) or c.source.startswith("## 8.5 Visualisasi hasil v5"))]
at = next(i for i, c in enumerate(nb.cells) if c.cell_type == "markdown" and c.source.startswith("# 9. Penutup"))
new = [nbformat.v4.new_markdown_cell(s) if t == "markdown" else nbformat.v4.new_code_cell(s) for t, s in CELLS]
nb.cells[at:at] = new

if "--no-exec" not in sys.argv:
    from nbclient import NotebookClient
    mini = copy.deepcopy(nb); mini.cells = copy.deepcopy(new)
    NotebookClient(mini, timeout=600, kernel_name="python3",
                   resources={"metadata": {"path": r"C:\Users\Bertus\Project Deeplearning"}}).execute()
    for dst, src in zip(nb.cells[at:at + len(new)], mini.cells):
        if dst.cell_type == "code":
            dst.outputs, dst.execution_count = src.outputs, src.execution_count
    errs = [o for c in mini.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
    assert not errs, errs[0]["evalue"]
nbformat.write(nb, NB)
print(f"8.5 disisipkan di sel {at} ({len(new)} sel)")
