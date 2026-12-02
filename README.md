# Perbandingan IndoBERT dan BiLSTM untuk Deteksi Penggunaan Kata Tidak Baku pada Abstrak Manuskrip Jurnal Berbahasa Indonesia

Implementasi PyTorch proyek **"Perbandingan IndoBERT dan BiLSTM untuk Deteksi Penggunaan Kata Tidak Baku pada Abstrak Manuskrip Jurnal Berbahasa Indonesia"** (IS794 Deep Learning, kelas E, Program Studi Sistem Informasi, Universitas Multimedia Nusantara; dosen pengampu: Dr. Dinar Ajeng Kristiyanti, S.Kom., M.Kom.).

---

## 📋 Overview

Abstrak adalah bagian naskah yang pertama dibaca editor jurnal, tetapi kata tidak baku seperti *semakin* (baku: *makin*), *dimana* (*di mana*), dan *menunjukan* (*menunjukkan*) masih sering lolos. Dari 7.040 abstrak berbahasa Indonesia yang kami kumpulkan, **55,5%** memuat minimal satu kata tidak baku. Pemeriksa ejaan berbasis kamus hanya menangkap kata yang sudah ada di daftarnya.

**Tujuan:**
1. Membangun data berlabel kata tidak baku dari abstrak jurnal asli, dengan leksikon KBBI dan aturan EYD V.
2. Membandingkan BiLSTM dan IndoBERT untuk menandai kata tidak baku per token (*sequence labeling*).
3. Mengukur kemampuan kedua model pada kata tidak baku yang tidak pernah muncul saat pelatihan (*unseen*).

**Data:** 10.000 rekaman abstrak diambil sendiri lewat OpenAlex API, lalu dikurasi menjadi 7.040 abstrak (1.235.940 token). Label dibuat otomatis dari leksikon 3.182 pasangan (KBBI, EYD V, TBBBI) dan 5 aturan konteks.

**Metode:** BiLSTM + CharCNN (4,39 juta parameter) dan IndoBERT `indolem/indobert-base-uncased` (110,6 juta parameter), dilatih dengan binary cross-entropy berbobot. Evaluasi memakai protokol *type-holdout* 3 fold × 5 seed (15 run per model).

**Hasil utama:** IndoBERT mencapai F1 0,751 (BiLSTM 0,698) dan recall kata unseen 25,6% (BiLSTM 3,5%), lebih tinggi di 15 dari 15 pasangan run.

### Key Features

- **Deteksi per token**: setiap kata dalam abstrak diberi skor tidak baku, lalu dibandingkan dengan threshold yang dipilih di data validasi.
- **Label yang bisa dilacak**: setiap label menyebut sumbernya (kolom bentuk tidak baku KBBI, aturan kata depan dan partikel *pun* EYD V, gabungan kata, sufiks *-kan*, prefiks *meN-*), dan aturan konteks mengecualikan kalimat bahasa Inggris, judul, dan singkatan.
- **Uji generalisasi ke kata baru**: 30% tipe kata tidak baku (170 tipe) disembunyikan dari pelatihan dan hanya muncul di data uji, sehingga terukur apakah model hanya menghafal daftar kata.
- **Dua arsitektur deep learning**: BiLSTM dengan embedding kata + CharCNN + fitur ringan, dan IndoBERT dengan gabungan representasi subword pertama dan terakhir.
- **Aplikasi web Cek Kebakuan** (Streamlit): tempel teks atau unggah `.docx`, `.pdf`, `.txt`, lalu kata tidak baku ditandai beserta bentuk bakunya, indeks ketidakbakuan, dan tombol umpan balik Benar/Salah.
- **Efisiensi latih**: korpus di-cache, batch dikelompokkan per panjang, AMP bf16; BiLSTM sekitar 4 detik per epoch dan IndoBERT sekitar 77 detik per epoch pada RTX 3050 6 GB.

---

## 🎯 Key Contributions

- **Dataset primer berlabel** kata tidak baku pada abstrak jurnal berbahasa Indonesia, dikumpulkan sendiri dari OpenAlex dan dilabeli dengan leksikon yang sumbernya jelas (KBBI dan EYD V edisi kelima).
- **Protokol evaluasi type-holdout** yang memisahkan kemampuan menghafal dari kemampuan mengenali kata tidak baku baru, ditambah split sadar grup nyaris duplikat (TF-IDF > 0,85) agar abstrak mirip tidak bocor antara data latih dan uji.
- **Perbandingan yang adil**: kedua model dituning hanya di data validasi fold 0 (Optuna untuk BiLSTM, grid bertahap untuk IndoBERT), threshold dipilih di validasi, dan data uji tidak dipakai memilih apa pun. Perbedaan diuji dengan uji t berpasangan 15 run.
- **Temuan**: IndoBERT unggul paling jauh pada pola kata depan unseen (recall 64,0% lawan 8,7%), sedangkan kata tidak baku dari KBBI yang unseen tetap sulit bagi kedua model (8,0% lawan 1,0%).
- **Dampak praktis**: aplikasi Cek Kebakuan yang bisa dipakai penulis dan editor sebelum naskah dikirim.

---

## Project Architecture / Research Workflow

Alur penelitian mengikuti CRISP-DM, dari pemahaman masalah sampai aplikasi.

<p align="center">
  <img src="figures_v7/architecture_crispdm.png" alt="Arsitektur CRISP-DM proyek deteksi kata tidak baku">
</p>

| Tahap | Input | Proses | Output |
|---|---|---|---|
| Pengumpulan | OpenAlex API | `filter=language:id,type:article`, paginasi cursor, susun ulang `abstract_inverted_index` | 10.000 rekaman |
| Kurasi | 10.000 rekaman | buang abstrak kosong / < 30 kata, bahasa Inggris dan lain, duplikat, nyaris duplikat | 7.040 abstrak |
| Pelabelan | 7.040 abstrak + KBBI | leksikon 3.182 pasangan + 5 aturan konteks | 8.057 token tidak baku (0,65%) |
| Split | data berlabel | 75/10/15 per abstrak, type-holdout 3 fold | 15 kombinasi fold × seed |
| Pelatihan | split | BiLSTM dan IndoBERT, BCE berbobot, early stopping F1 validasi | bobot + threshold validasi |
| Evaluasi | data uji | presisi, recall, F1, MCC, PR-AUC, recall unseen, uji t berpasangan | `Csv/v7/final_summary.json` |
| Deployment | bobot IndoBERT | Streamlit + lapisan leksikon | aplikasi Cek Kebakuan |

---

## 🚀 Installation

### Requirements

- Python 3.13 (versi yang dipakai: 3.13.9)
- PyTorch 2.x dengan CUDA (diuji pada PyTorch 2.14.1 + CUDA 12.6)
- Hugging Face Transformers (diuji pada 5.19.0)
- scikit-learn, pandas, numpy, matplotlib, Optuna (tuning), pyarrow
- Streamlit, python-docx, pypdf (aplikasi)
- GPU NVIDIA minimal 6 GB untuk IndoBERT (diuji pada RTX 3050 6 GB Laptop). BiLSTM bisa dilatih di CPU, tetapi lebih lambat.

### Setup

1. Salin folder proyek (repositori belum dipublikasikan):
```bash
cd "Project Deeplearning"
```

2. Buat environment conda:
```bash
conda create -n katabaku python=3.13
conda activate katabaku
```

3. Pasang dependensi:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu126
pip install transformers scikit-learn pandas numpy matplotlib optuna pyarrow streamlit python-docx pypdf
```

Di Windows dengan Anaconda, jalankan dengan `KMP_DUPLICATE_LIB_OK=TRUE` agar OpenMP tidak bentrok.

---

## 📊 Dataset Preparation

### Abstrak Jurnal Berbahasa Indonesia (OpenAlex)

Dataset ini **data primer** yang kami kumpulkan sendiri lewat API (API collection), bukan diunduh dari repositori lain.

- **Sumber:** OpenAlex, katalog terbuka karya ilmiah (Priem dkk., 2022), lisensi data CC0.
- **Cara pengambilan:** `GET https://api.openalex.org/works?filter=language:id,type:article&per-page=100&cursor=*`
- **Contoh rekaman asli:** [openalex.org/W2979658080](https://openalex.org/W2979658080) (2019), memuat kata tidak baku *semakin*, *dibidang*, *dimana*, dan *menunjukan*.
- **Format:** CSV (UTF-8).

| Tahap kurasi | Jumlah | Dibuang |
|---|---:|---:|
| Rekaman mentah dari API | 10.000 | |
| Buang abstrak kosong / < 30 kata | 8.095 | 1.905 |
| Buang duplikat | 8.070 | 25 |
| Buang bahasa Inggris | 7.076 | 994 |
| Buang bahasa lain | 7.066 | 10 |
| Buang nyaris duplikat (TF-IDF > 0,85) | **7.040** | 26 |

| Statistik label | Nilai |
|---|---:|
| Abstrak | 7.040 |
| Token | 1.235.940 |
| Token tidak baku | 8.057 (0,65%, rasio 1 : 152) |
| Tipe kata tidak baku | 569 |
| Abstrak dengan ≥ 1 kata tidak baku | 3.904 (55,5%) |
| Pasangan leksikon | 3.182 |

Sumber label: KBBI bentuk tidak baku 62,7%, EYD V kata depan 24,5%, EYD V gabungan kata 5,7%, TBBBI sufiks *-kan* 5,0%, EYD V partikel *pun* 1,7%, TBBBI prefiks *meN-* 0,5%.

**Struktur data** (`Dataset/final_abstract_dataset.csv`, 7.040 baris × 18 kolom): `openalex_id`, `title`, `abstract`, `publication_year`, `publication_date`, `doi`, `type`, `language`, `cited_by_count`, `language_detected`, `language_confidence`, `is_mixed_language`, `word_count`, `char_count`, `sentence_count`, `unique_word_count`, `type_token_ratio`, `abstract_normalized`.

**Contoh sampel** (label otomatis, kata tidak baku dicetak tebal):

> … Dengan kemajuan teknologi yang **semakin** canggih dan kurangnya tenaga ahli **dibidang** mata … menggunakan metode Certainty Factor **dimana** metode CF **menunjukan** nilai kepastian …

### Download

**Dataset dapat diperoleh dengan:** menjalankan ulang sel pengumpulan data di `Project_Deteksi_Jurnal_v7.ipynb` (OpenAlex API tidak memerlukan kunci), atau meminta berkas CSV kepada ketua kelompok.

**Download links:**
**Datasets**: [belum diunggah ke repositori publik; isi tautan Kaggle/Mendeley/Drive bila sudah diunggah]

Setelah diperoleh, susun berkas sebagai berikut:
```
Project Deeplearning/
├── Dataset/
│   ├── raw_abstract_jurnal_10000.csv     # 10.000 rekaman mentah dari OpenAlex
│   ├── final_abstract_dataset.csv        # 7.040 abstrak hasil kurasi
│   ├── kbbi/kbbi_train.parquet           # dump KBBI (Hugging Face: Lyon28/kamus-besar-bahasa-indonesia)
│   └── english_words.txt                 # daftar kata Inggris untuk aturan konteks
└── Csv/
    ├── lexicon_v7.csv                    # 3.182 pasangan salah -> benar + sumber + bukti
    └── english_words_v7.txt
```

---

## 🏋️ Training

Semua run ditulis ke `Csv/v7/<tag>_f<fold>_s<seed>.json` (metrik, riwayat loss, threshold, konfigurasi).

```bash
# 1. bangun leksikon dari KBBI + aturan EYD V/TBBBI
python tools/build_lexicon_v7.py

# 2. uji cepat (smoke test)
python run_v7.py --model bilstm --config "{}" --folds 0 --seeds 42 --tag smoke --quick

# 3. tuning hanya di validasi fold 0 (resumable, status Optuna di SQLite)
python tools/tune_v7.py --model bilstm --stage A
python tools/tune_v7.py --model indobert --stage 1

# 4. run final 3 fold x 5 seed per model, ringkasan, dan gambar
python tools/final_v7.py --run
python tools/final_v7.py --summarize
python tools/final_v7.py --figs

# atau satu model langsung dari konfigurasi terbaik
python run_v7.py --model indobert --config Csv/v7/best_indobert.json --folds 0,1,2 --seeds 42,7,1234,2024,99 --tag indobert_final
```

**Hyperparameter terpilih:**

| | BiLSTM | IndoBERT |
|---|---|---|
| Arsitektur | embedding kata 200 + CharCNN 64×3 + fitur ringan → BiLSTM 1 lapis, 128 unit per arah | `indolem/indobert-base-uncased`, 12 lapis, pooling subword pertama + terakhir |
| Parameter | 4,39 juta | 110,6 juta |
| Optimizer | Adam, lr 2e-3 | AdamW, lr 4e-5 (head × 5), weight decay 0,01 |
| Dropout | 0,5 | 0,1 |
| Batch / epoch maks / patience | 64 / 30 / 5 | 16 / 10 / 3 |
| pos_weight / neg_keep | 50 / 1,0 | 20 / 0,3 |
| Lainnya | gradient clip 5, warmup 10%, AMP | gradient clip 1, warmup 10%, AMP bf16 |
| Waktu per epoch (RTX 3050 6 GB) | ± 4 detik | ± 77 detik |

---

## 📊 Results

Rata-rata ± simpangan baku 15 run (3 fold × 5 seed) pada data uji, threshold dipilih di validasi.

| Metrik | BiLSTM | IndoBERT | Selisih (uji t berpasangan) |
|---|---:|---:|---|
| F1 | 0,698 ± 0,041 | **0,751 ± 0,040** | +0,053, p < 0,001 |
| Presisi | **0,972 ± 0,017** | 0,928 ± 0,014 | −0,044, p < 0,001 |
| Recall | 0,546 ± 0,050 | **0,632 ± 0,056** | +0,087, p < 0,001 |
| MCC | 0,726 | **0,764** | |
| PR-AUC | 0,644 | **0,716** | +0,072, p < 0,001 |
| Recall kata unseen | 3,5% | **25,6%** | +22,1 poin, p < 0,001 |

IndoBERT lebih tinggi daripada BiLSTM pada F1 dan recall unseen di **15 dari 15** pasangan run.

<p align="center">
  <img src="figures_v7/metrics_compare.png" alt="Perbandingan metrik" width="49%">
  <img src="figures_v7/confusion.png" alt="Confusion matrix" width="49%">
</p>
<p align="center">
  <img src="figures_v7/pr_threshold.png" alt="Kurva PR dan F1 terhadap threshold" width="70%">
</p>

**Confusion matrix rata-rata per run** (threshold validasi): BiLSTM TP 650, FP 19, FN 541; IndoBERT TP 750, FP 58, FN 437.

**Recall kata unseen per sumber label:**

| Sumber | BiLSTM | IndoBERT |
|---|---:|---:|
| EYD V kata depan (*dimana*) | 8,7% | **64,0%** |
| EYD V partikel *pun* (*apapun*) | 15,7% | **47,1%** |
| TBBBI sufiks *-kan* (*menunjukan*) | 0,3% | **15,4%** |
| KBBI (*semakin*) | 1,0% | **8,0%** |
| EYD V gabungan kata (*kerjasama*) | 2,3% | **7,8%** |

**Pembahasan singkat:**
- BiLSTM sangat hati-hati (presisi 0,972) tetapi hampir tidak menangkap kata unseen, jadi model ini lebih banyak menghafal kata yang sudah dilihat.
- IndoBERT mengenali pola *di* + kata dan partikel *pun* jauh lebih baik berkat pretraining dan subword.
- Kata tidak baku dari KBBI yang unseen tetap sulit karena bentuk bakunya tidak bisa ditebak dari pola huruf. Sebanyak 92% kata yang terlewat IndoBERT (run fold 0 seed 42) adalah kata unseen.
- Loss validasi naik sementara F1 validasi masih membaik, sehingga epoch dipilih dengan F1 validasi (early stopping), bukan dengan loss.

**Deployment:** aplikasi Streamlit Cek Kebakuan memakai IndoBERT fold 0 seed 42 (threshold validasi 0,96) dengan lapisan leksikon. `app/check_parity.py` memastikan keputusan aplikasi sama dengan run final pada seluruh token uji.

```bash
KMP_DUPLICATE_LIB_OK=TRUE python -m streamlit run app/streamlit_app.py
```


---

## 🏗️ Project Structure

```
Project Deeplearning/
├── v7/                        # paket inti penelitian
│   ├── resources.py           # baca KBBI, daftar kata Inggris
│   ├── lexicon.py             # leksikon KBBI + aturan EYD V/TBBBI
│   ├── label.py               # pelabelan token + aturan konteks
│   ├── protocol.py            # grup nyaris duplikat, split, type-holdout
│   ├── data.py                # dataset kata (BiLSTM) dan subword (IndoBERT), batching
│   ├── models.py              # BiLSTMTagger (+ CharCNN), IndoBERTTagger
│   ├── train.py               # loop latih, BCE berbobot, early stopping
│   └── evaluate.py            # metrik, threshold, recall unseen per sumber
├── run_v7.py                  # runner satu/lebih run (model, konfigurasi, fold, seed)
├── tools/
│   ├── build_lexicon_v7.py    # membangun Csv/lexicon_v7.csv
│   ├── tune_v7.py             # tuning Optuna / grid di validasi
│   ├── final_v7.py            # run final 15 run per model + ringkasan + gambar
│   ├── report_v7/             # pembangun laporan, evaluasi tambahan
│   ├── ppt_v7/                # pembangun presentasi
│   └── poster_w13/            # pembangun poster dan diagram arsitektur
├── app/
│   ├── deteksi.py             # inferensi IndoBERT + lapisan leksikon
│   ├── streamlit_app.py       # aplikasi Cek Kebakuan
│   └── check_parity.py        # cek paritas aplikasi vs run final
├── tests/                     # uji unit (pytest) untuk paket v7 dan aplikasi
├── Csv/v7/                    # hasil run (JSON), ringkasan, konfigurasi terbaik
├── figures_v7/                # gambar hasil
├── Dataset/                   # data mentah, data kurasi, KBBI (tidak di-commit)
└── Project_Deteksi_Jurnal_v7.ipynb   # notebook lengkap dari pengumpulan data sampai evaluasi
```

---

## 📝 Citation

Proyek ini belum dipublikasikan sebagai artikel. Jika ingin merujuk:

```bibtex
@misc{bertus2026katabaku,
  title  = {Perbandingan IndoBERT dan BiLSTM untuk Deteksi Penggunaan Kata Tidak Baku pada Abstrak Manuskrip Jurnal Berbahasa Indonesia},
  author = {Bertus and Trikason, Steven Nathaniel and Utomo, Alfonsus Haryo},
  year   = {2026},
  note   = {Proyek mata kuliah IS794 Deep Learning, Program Studi Sistem Informasi, Universitas Multimedia Nusantara}
}
```

Referensi utama: Koto dkk. (2020) IndoLEM dan IndoBERT; Hochreiter & Schmidhuber (1997) LSTM; Ma & Hovy (2016) BiLSTM-CNN; Badan Bahasa (2022) EYD V; Priem dkk. (2022) OpenAlex; Rei & Yannakoudakis (2016) deteksi kesalahan tulisan; Saito & Rehmsmeier (2015) kurva presisi-recall.

---

## 🙏 Acknowledgments

- Big Data Lab, Program Studi Sistem Informasi, Universitas Multimedia Nusantara (UMN).
- OpenAlex, penyedia data abstrak terbuka (CC0).
- Badan Pengembangan dan Pembinaan Bahasa untuk KBBI dan EYD V; dump KBBI dari Hugging Face `Lyon28/kamus-besar-bahasa-indonesia`.
- IndoLEM (Koto dkk., 2020) untuk model `indolem/indobert-base-uncased`.

---

## 📧 Contact

Untuk pertanyaan, hubungi ketua kelompok:
- Ketua kelompok: Bertus (kontak lewat e-learning kelas IS794 E)
- Anggota: Steven Nathaniel Trikason, Alfonsus Haryo Utomo

---

## 📜 License

Kode dibuat untuk keperluan tugas mata kuliah IS794 Deep Learning UMN dan belum diberi lisensi terbuka. Data OpenAlex berlisensi CC0; penggunaan isi KBBI dan EYD V mengikuti ketentuan Badan Pengembangan dan Pembinaan Bahasa.
