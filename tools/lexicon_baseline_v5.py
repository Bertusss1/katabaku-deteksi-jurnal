"""Baseline Lexicon Lookup v5 pada token test yang sama dengan model (fold 0, 5 seed, MAX_LEN kata).
Kamus = lexicon v3 tanpa tipe UNSEEN (type-holdout), jadi unseen recall lookup = 0 menurut konstruksi.
  (a) murni : token ditandai bila ada di kamus seen
  (b) +B3   : sama seperti pelabel (gerbang kalimat Inggris, guard, nama diri) -> batas atas, FP = 0
  python tools/lexicon_baseline_v5.py   -> Csv/lexicon_baseline_v5.json
"""
import os, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.update(PROTOCOL="v5", RUN_M1="0", RUN_M1P="0", RUN_M2="0", RUN_M3="0", RUN_AUG="0", KMP_DUPLICATE_LIB_OK="TRUE")
G = {"__name__": "__main__", "__file__": str(ROOT / "run_v5.py")}
exec(compile((ROOT / "run_v5.py").read_text(encoding="utf-8"), "run_v5.py", "exec"), G)
DOCS, LEX, U, MAX_LEN, metrics3 = G["DOCS"], G["LEX"], G["UNSEEN_TYPES"], G["MAX_LEN"], G["metrics3"]
SEEN = {w for w in LEX if w not in U}

out = {}
for seed in (42, 7, 1234, 2024, 99):          # seed run final v5
    _, _, te = G["make_split3"](seed)
    toks = [t for i in te for t in DOCS[i][:MAX_LEN]]
    y = np.array([t[1] == 1 for t in toks])
    un = np.array([t[1] == 1 and t[0] in U for t in toks])
    raw = np.array([t[0] in SEEN for t in toks])
    b3 = raw & y                                   # aturan B3 = pelabel; dibatasi ke kamus seen
    res = {}
    for name, p in (("murni", raw), ("b3", b3)):
        m = metrics3(int((p & y).sum()), int((p & ~y).sum()), int((~p & y).sum()), int((~p & ~y).sum()))
        m["unseen_rec"] = float((p & un).sum() / max(un.sum(), 1))
        res[name] = m
    assert res["b3"]["fp"] == 0 and res["b3"]["unseen_rec"] == 0.0   # self-check konstruksi
    res["n_tok"], res["n_pos"], res["n_unseen"] = len(toks), int(y.sum()), int(un.sum())
    out[seed] = res
    print(f"seed {seed}: murni P={res['murni']['prec']:.4f} R={res['murni']['rec']:.4f} F1={res['murni']['f1']:.4f} | "
          f"B3 P={res['b3']['prec']:.4f} R={res['b3']['rec']:.4f} F1={res['b3']['f1']:.4f} | unseen tok {res['n_unseen']}")
for k in ("murni", "b3"):
    for mtr in ("prec", "rec", "f1", "mcc"):
        v = [out[s][k][mtr] for s in out]
        print(f"{k:5s} {mtr}: {np.mean(v):.4f} ± {np.std(v, ddof=1):.4f}")
json.dump(out, open(ROOT / "Csv" / "lexicon_baseline_v5.json", "w", encoding="utf-8"), indent=1)
