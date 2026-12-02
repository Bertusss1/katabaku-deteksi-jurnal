# LAPORAN EVALUASI DETAIL — deteksi kata tidak baku (token-level)

Label lexicon v3 + Varian B3 · split 75/10/15 berstrata · type-holdout 92/308 tipe · 1 seed

## 1. Confusion matrix AGREGAT (rata-rata seed, @threshold tuned; baris UNSEEN = recall@tuned — headline @0.5 ada di stats_v5)

| View | Model | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|
| SEEN-only | M1 BiLSTM | 520 | 74 | 116 | 170534 | 0.8754 | 0.8176 | 0.8455 |
| SEEN-only | M1-Plus | 562 | 48 | 74 | 170560 | 0.9213 | 0.8836 | 0.9021 |
| SEEN-only | M2 IndoBERT | 574 | 62 | 61 | 169088 | 0.9025 | 0.9039 | 0.9032 |
| SEEN-only | M3 Hybrid | 581 | 76 | 54 | 169074 | 0.8843 | 0.9150 | 0.8994 |
| ALL | M1 BiLSTM | 520 | 74 | 338 | 170534 | 0.8754 | 0.6061 | 0.7163 |
| ALL | M1-Plus | 566 | 48 | 292 | 170560 | 0.9218 | 0.6597 | 0.7690 |
| ALL | M2 IndoBERT | 593 | 62 | 264 | 169088 | 0.9053 | 0.6919 | 0.7844 |
| ALL | M3 Hybrid | 604 | 76 | 253 | 169074 | 0.8882 | 0.7048 | 0.7859 |
| UNSEEN | M1 BiLSTM | 0.0 | — | 222.0 | — | n/a | 0.00% | 0.0000 |
| UNSEEN | M1-Plus | 4.0 | — | 218.0 | — | n/a | 1.80% | 0.0354 |
| UNSEEN | M2 IndoBERT | 19.0 | — | 203.0 | — | n/a | 8.56% | 0.1577 |
| UNSEEN | M3 Hybrid | 23.0 | — | 199.0 | — | n/a | 10.36% | 0.1878 |

## 2. Confusion matrix per seed — ALL (seluruh token test)

| Model | Seed | Thr | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|
| M1 BiLSTM | 42 | 0.7 | 520 | 74 | 338 | 170,534 | 0.8754 | 0.6061 | 0.7163 |
| M1-Plus | 42 | 0.75 | 566 | 48 | 292 | 170,560 | 0.9218 | 0.6597 | 0.7690 |
| M2 IndoBERT | 42 | 0.95 | 593 | 62 | 264 | 169,088 | 0.9053 | 0.6919 | 0.7844 |
| M3 Hybrid | 42 | 0.95 | 604 | 76 | 253 | 169,074 | 0.8882 | 0.7048 | 0.7859 |

## 3. Confusion matrix per seed — SEEN-only (ALL − UNSEEN)

| Model | Seed | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|
| M1 BiLSTM | 42 | 520 | 74 | 116 | 170,534 | 0.8754 | 0.8176 | 0.8455 |
| M1-Plus | 42 | 562 | 48 | 74 | 170,560 | 0.9213 | 0.8836 | 0.9021 |
| M2 IndoBERT | 42 | 574 | 62 | 61 | 169,088 | 0.9025 | 0.9039 | 0.9032 |
| M3 Hybrid | 42 | 581 | 76 | 54 | 169,074 | 0.8843 | 0.9150 | 0.8994 |

## 4. UNSEEN per seed (hanya token positif tipe yang ditahan)

| Model | Seed | TP | FN | Total | Recall |
|---|---|---|---|---|---|
| M1 BiLSTM | 42 | 0 | 222 | 222 | **0.0000** |
| M1-Plus | 42 | 5 | 217 | 222 | **0.0225** |
| M2 IndoBERT | 42 | 36 | 186 | 222 | **0.1622** |
| M3 Hybrid | 42 | 29 | 193 | 222 | **0.1306** |

## 5. Metrik turunan (agregat @tuned, ALL view)

| Model | prec | rec | f1 | spec | f1_neg | macro_p | macro_r | macro_f1 | fpr | fnr | mcc | acc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 BiLSTM | 0.8754 | 0.6061 | 0.7163 | 0.9996 | 0.9988 | 0.9367 | 0.8028 | 0.8575 | 0.0004 | 0.3939 | 0.7273 | 0.9976 |
| M1-Plus | 0.9218 | 0.6597 | 0.7690 | 0.9997 | 0.9990 | 0.9601 | 0.8297 | 0.8840 | 0.0003 | 0.3403 | 0.7789 | 0.9980 |
| M2 IndoBERT | 0.9053 | 0.6919 | 0.7844 | 0.9996 | 0.9990 | 0.9519 | 0.8458 | 0.8917 | 0.0004 | 0.3081 | 0.7906 | 0.9981 |
| M3 Hybrid | 0.8882 | 0.7048 | 0.7859 | 0.9996 | 0.9990 | 0.9434 | 0.8522 | 0.8925 | 0.0004 | 0.2952 | 0.7903 | 0.9981 |

Catatan: `acc` hanya pelengkap — kelas negatif >99%, jadi akurasi selalu terlihat tinggi dan **bukan** metrik utama.
