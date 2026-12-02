"""Grafik SVG untuk poster Week 13. Semua angka dibaca dari Csv/v7/*.json (hasil 15 run final tiap model).

  python tools/poster_w13/charts.py   ->  tools/poster_w13/build/*.svg
Teks di SVG tetap teks (svg.fonttype=none), jadi font mengikuti CSS poster dan tetap tajam di PDF.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
V7 = ROOT / "Csv" / "v7"
OUT = Path(__file__).resolve().parent / "build"
MODELS, FOLDS, SEEDS = ("bilstm", "indobert"), (0, 1, 2), (42, 7, 1234, 2024, 99)
NAMA = {"bilstm": "BiLSTM", "indobert": "IndoBERT"}
COL = {"bilstm": "#9aa3b2", "indobert": "#0b3a6e"}
INK, MUTED, GRID = "#1b2433", "#5b6472", "#e3e7ee"

plt.rcParams.update({
    "svg.fonttype": "none", "font.family": "Segoe UI", "font.size": 15, "text.color": INK,
    "axes.edgecolor": "#c9d0da", "axes.labelcolor": MUTED, "axes.titlesize": 16, "axes.titleweight": "bold",
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
})


def J(p):
    return json.loads((V7 / p).read_text(encoding="utf-8"))


def koma(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def save(fig, name):
    fig.savefig(OUT / name, transparent=True, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def metrics(S):
    keys = [("test_f1", "F1"), ("test_prec", "Presisi"), ("test_rec", "Recall"), ("pr_auc", "PR-AUC"),
            ("unseen", "Recall unseen")]
    fig, ax = plt.subplots(figsize=(7.6, 2.8))
    y = np.arange(len(keys))[::-1]
    h = 0.36
    for k, m in enumerate(MODELS):
        mu = [S[m]["mean"][a] for a, _ in keys]
        sd = [S[m]["sd"][a] for a, _ in keys]
        yy = y + (h / 2 if m == "bilstm" else -h / 2)
        ax.barh(yy, mu, h * 0.92, color=COL[m], xerr=sd, error_kw=dict(ecolor=INK, lw=1, capsize=3), label=NAMA[m])
        for v, s, yv in zip(mu, sd, yy):
            ax.text(v + s + 0.015, yv, koma(v), va="center", fontsize=14, color=INK,
                    fontweight="bold" if m == "indobert" else "normal")
    ax.set_yticks(y, [b for _, b in keys], fontsize=15, color=INK)
    ax.set_xlim(0, 1.12)
    ax.set_xticks([0, .25, .5, .75, 1], ["0", "0,25", "0,5", "0,75", "1"])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.legend(loc="lower center", frameon=False, fontsize=14, ncol=2, bbox_to_anchor=(0.5, 0.99))
    save(fig, "metrics.svg")


def paired():
    """Slopegraph 15 run: tiap garis = satu pasangan (fold, seed) yang sama untuk kedua model."""
    R = {m: [J(f"{m}_final_f{f}_s{s}.json") for f in FOLDS for s in SEEDS] for m in MODELS}
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 2.85))
    for ax, (key, title) in zip(axs, [(lambda r: r["test_thr"]["f1"], "F1 data uji"),
                                      (lambda r: r["unseen_thr"], "Recall kata unseen")]):
        a = np.array([key(r) for r in R["bilstm"]])
        b = np.array([key(r) for r in R["indobert"]])
        for u, v in zip(a, b):
            ax.plot([0, 1], [u, v], color="#b8c2d1" if v > u else "#c92a2a", lw=1.2, zorder=1)
        ax.scatter(np.zeros(15), a, s=34, color=COL["bilstm"], zorder=2, edgecolor="white", lw=.6)
        ax.scatter(np.ones(15), b, s=34, color=COL["indobert"], zorder=2, edgecolor="white", lw=.6)
        ax.set_xticks([0, 1], ["BiLSTM", "IndoBERT"], fontsize=14, color=INK)
        ax.set_xlim(-0.35, 1.35)
        ax.set_title(f"{title}\nIndoBERT lebih tinggi di {(b > a).sum()}/15 run", fontsize=15, loc="left")
        ax.grid(axis="y", color=GRID)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: koma(v, 2)))
    fig.tight_layout(w_pad=2.2)
    save(fig, "paired.svg")


def pr(EM):
    fig, ax = plt.subplots(figsize=(4.4, 3.1))
    for m in MODELS:
        d = EM[m]["pr"]
        ax.plot(d["recall"], d["precision"], color=COL[m], lw=2.6, label=f"{NAMA[m]}  AP {koma(d['ap'])}")
    ax.set(xlim=(0, 1), ylim=(0, 1.03), xlabel="Recall", ylabel="Presisi")
    for f in (ax.xaxis, ax.yaxis):
        f.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: koma(v, 1)))
    ax.grid(color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=13, loc="lower left")
    save(fig, "pr.svg")


def by_source(S):
    src = [("eyd_kata_depan", "Kata depan (dimana)"), ("eyd_pun", "Partikel pun (apapun)"),
           ("tbbbi_kan", "Sufiks -kan (menunjukan)"), ("kbbi_btb", "KBBI (semakin)"),
           ("eyd_gabungan", "Gabungan kata (kerjasama)")]
    fig, ax = plt.subplots(figsize=(7.6, 3.5))
    y = np.arange(len(src))[::-1]
    h = 0.36
    for m in MODELS:
        v = [S[m]["by_source"][k]["rec"] for k, _ in src]
        yy = y + (h / 2 if m == "bilstm" else -h / 2)
        ax.barh(yy, v, h * 0.92, color=COL[m], label=NAMA[m])
        for x, yv in zip(v, yy):
            ax.text(x + 0.01, yv, f"{100 * x:.1f}%".replace(".", ","), va="center", fontsize=13,
                    fontweight="bold" if m == "indobert" else "normal")
    ax.set_yticks(y, [b for _, b in src], fontsize=14, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 0.8)
    ax.set_xticks([0, .2, .4, .6, .8], ["0%", "20%", "40%", "60%", "80%"])
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=13, loc="lower right")
    save(fig, "by_source.svg")


def main():
    OUT.mkdir(exist_ok=True)
    S, EM = J("final_summary.json"), J("eval_more.json")
    metrics(S)
    paired()
    pr(EM)
    by_source(S)
    print("svg ->", OUT)


if __name__ == "__main__":
    main()
