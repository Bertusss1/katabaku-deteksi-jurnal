"""Diagram arsitektur gaya CRISP-DM (mengikuti contoh template README) -> Week 13/architecture.png.

  python tools/poster_w13/arch.py
HTML + ikon SVG garis buatan sendiri, dirender Chrome headless (skala 2x).
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(r"C:\Users\Bertus\Submission Deep Learning\Week 13\architecture.png")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
W, H = 1800, 1185

# ikon garis 24x24 (stroke = currentColor)
IC = {
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.3"/>',
    "question": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.6 2.6 0 1 1 3.6 2.4c-.8.4-1.1.9-1.1 1.8"/><circle cx="12" cy="16.8" r=".6"/>',
    "flag": '<path d="M5 21V4h12l-2.5 4L17 12H5"/>',
    "clip": '<rect x="5" y="4" width="14" height="17" rx="2"/><rect x="9" y="2.5" width="6" height="3.5" rx="1"/><path d="M8.5 11h7M8.5 14.5h7M8.5 18h4"/>',
    "db": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8v-13M4.5 12c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8"/>',
    "bars": '<path d="M4 20h16"/><rect x="5" y="12" width="3" height="8"/><rect x="10.5" y="7" width="3" height="13"/><rect x="16" y="3.5" width="3" height="16.5"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5"/>',
    "funnel": '<path d="M3.5 4h17l-6.5 8v6.5l-4 2V12z"/>',
    "tag": '<path d="M3 12.5V4h8.5L21 13.5 13.5 21z"/><circle cx="7.5" cy="8.5" r="1.4"/>',
    "split": '<path d="M12 3v6M12 9l-6.5 5.5V21M12 9l6.5 5.5V21M12 9v12"/>',
    "net": '<circle cx="5" cy="6" r="2"/><circle cx="19" cy="6" r="2"/><circle cx="12" cy="12" r="2.2"/><circle cx="5" cy="18" r="2"/><circle cx="19" cy="18" r="2"/><path d="M6.6 7.2l3.6 3.4M17.4 7.2l-3.6 3.4M6.6 16.8l3.6-3.4M17.4 16.8l-3.6-3.4"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 12.5l9 5 9-5M3 16.5l9 5 9-5"/>',
    "gear": '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/><circle cx="12" cy="12" r="6.5"/>',
    "trophy": '<path d="M7 3.5h10V9a5 5 0 0 1-10 0z"/><path d="M12 14v4M8 21h8M7 5.5H4a3.2 3.2 0 0 0 3.4 4.3M17 5.5h3a3.2 3.2 0 0 1-3.4 4.3"/>',
    "line": '<path d="M3.5 20.5h17M3.5 20.5V3.5"/><path d="M6 16l4.5-5 3.5 3 6-8"/>',
    "slider": '<path d="M3 7h18M3 17h18"/><circle cx="8" cy="7" r="2.4" fill="#fff"/><circle cx="16" cy="17" r="2.4" fill="#fff"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.2l6 3.8-6 3.8z"/>',
    "cloud": '<path d="M7 18.5h10a4 4 0 0 0 .4-8 5.8 5.8 0 0 0-11.2 1.3A3.4 3.4 0 0 0 7 18.5z"/><path d="M12 16v-5.5M9.6 12.6L12 10.2l2.4 2.4"/>',
    "monitor": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 20.5h8M12 16v4.5M6.5 8h6M6.5 11h9"/>',
    "pulse": '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    "people": '<circle cx="9" cy="8" r="3"/><path d="M3.5 20a5.5 5.5 0 0 1 11 0"/><circle cx="17" cy="9" r="2.4"/><path d="M15.5 14.2A4.5 4.5 0 0 1 21 18.5"/>',
    "doc": '<path d="M6 2.5h8.5l4 4v15H6z"/><path d="M14 2.5V7h4.5M9 12h6M9 15.5h6M9 19h4"/>',
    "code": '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M9 9.5L6.5 12 9 14.5M15 9.5l2.5 2.5-2.5 2.5M13 8.5l-2 7"/>',
    "cal": '<rect x="3.5" y="5" width="17" height="15.5" rx="1.5"/><path d="M3.5 9.5h17M8 3v4M16 3v4M7 13h2M11 13h2M15 13h2M7 16.5h2M11 16.5h2"/>',
    "list": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
}


def icon(name, color, size=46):
    return (f'<svg class="ic" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{IC[name]}</svg>')


def card(title, items, ic, color):
    li = "".join(f"<li>{x}</li>" for x in items)
    return f'<div class="card"><div class="ct" style="color:{color}">{title}</div><div class="cb"><ul>{li}</ul>{icon(ic, color)}</div></div>'


P, A, G, B, R = "#6f3fb0", "#d08a00", "#2f8f3a", "#1f63c4", "#c92a2a"
TYPES = [("db", "Data", "#6f3fb0"), ("funnel", "Proses", "#d08a00"), ("layers", "Model", "#2f8f3a"),
         ("gear", "Tools/Library", "#1f63c4"), ("doc", "Luaran", "#1b2433")]

s1 = [("Business Objective", ["Membantu penulis dan editor jurnal menandai kata tidak baku pada abstrak sebelum naskah dikirim."], "target"),
      ("Problem Statement", ["55,5% abstrak memuat ≥ 1 kata tidak baku.", "Pemeriksa berbasis kamus tidak menangkap kata tidak baku baru."], "question"),
      ("Success Criteria", ["F1 kelas tidak baku setinggi mungkin.", "Recall kata <i>unseen</i> &gt; 0.", "Data uji tidak dipakai memilih apa pun."], "flag"),
      ("Project Plan", ["<b>Model:</b> BiLSTM vs IndoBERT", "<b>Tools:</b> Python, PyTorch, Transformers, Streamlit", "<b>Luaran:</b> model, aplikasi, laporan, poster"], "clip")]
s2a = [("Data Sources", ["OpenAlex API (<code>language:id</code>, <code>type:article</code>)", "10.000 rekaman abstrak + metadata"], "db"),
       ("Data Exploration", ["Panjang abstrak dan bahasa", "Kata tidak baku terbanyak: <i>semakin, mempengaruhi, dimana</i>"], "bars"),
       ("Data Quality Check", ["Kosong / &lt; 30 kata: 1.905", "Bahasa Inggris / lain: 1.004", "Duplikat dan nyaris duplikat: 51"], "search")]
s2b = [("Data Cleaning", ["Susun ulang <code>abstract_inverted_index</code>", "Deteksi bahasa, dedup TF-IDF &gt; 0,85", "Hasil: 7.040 abstrak, 1,24 juta token"], "funnel"),
       ("Labeling", ["Leksikon 3.182 pasangan: KBBI + EYD V + TBBBI", "5 aturan konteks (kalimat Inggris, singkatan, ...)", "8.057 token tidak baku (0,65%)"], "tag"),
       ("Data Split", ["Train / Val / Test = 75 / 10 / 15 per abstrak", "Type-holdout: 170 tipe hanya di uji, 39 di validasi", "3 fold × 5 seed = 15 run"], "split")]
s3 = [("Modeling Approach", ["Sequence labeling per token", "Target: baku (0) / tidak baku (1)"], "net"),
      ("Algorithms", ["BiLSTM + CharCNN (4,39 jt parameter)", "IndoBERT base, indolem (110,6 jt parameter)"], "layers"),
      ("Training &amp; Tuning", ["BCE berbobot (pos_weight 50 / 20)", "Early stopping pada F1 validasi", "Tuning konfigurasi di validasi"], "gear"),
      ("Best Model", ["<b>IndoBERT</b>", "F1: 0,751 · PR-AUC: 0,716", "Recall unseen: 25,6%"], "trophy")]
s4 = [("Model Evaluation", ["Presisi, recall, F1, MCC, PR-AUC", "Confusion matrix, kurva PR", "Rata-rata 15 run"], "line"),
      ("Threshold Selection", ["Grid 0,01 – 0,99 pada validasi", "Seri: pilih threshold terkecil"], "slider"),
      ("Model Validation", ["Uji t berpasangan 15 run (p &lt; 0,001)", "Recall unseen per sumber label", "Analisis contoh FP dan FN"], "shield"),
      ("Go/No-Go Decision: <span class='go'>GO</span>", ["IndoBERT dipakai di aplikasi karena F1 dan recall unseen tertinggi."], "play")]
s5 = [("Model Deployment", ["Simpan bobot IndoBERT (fold 0, seed 42)", "Threshold dari validasi (0,96)"], "cloud"),
      ("Application", ["Streamlit <b>Cek Kebakuan</b>", "Tempel teks / unggah .docx, .pdf, .txt", "Kata ditandai + bentuk baku"], "monitor"),
      ("Monitoring", ["Tombol Benar / Salah per temuan", "Laporan kata yang terlewat", "Umpan balik disimpan ke CSV"], "pulse"),
      ("Manfaat", ["Penulis dan editor mendapat daftar kata tidak baku beserta saran perbaikan sebelum naskah dikirim."], "people")]
DET = [("db", "Dataset", "Abstrak jurnal Indonesia (OpenAlex)<br>7.040 abstrak × 1,24 jt token", P),
       ("target", "Target Variable", "Label per token<br>(biner: baku / tidak baku)", P),
       ("list", "Key Features", "Kata, karakter (CharCNN),<br>subword IndoBERT, fitur ringan", A),
       ("code", "Tools &amp; Libraries", "Python, PyTorch, Transformers,<br>scikit-learn, pandas, Streamlit", B),
       ("bars", "Evaluation Metrics", "F1, presisi, recall, PR-AUC,<br>MCC, recall unseen", G),
       ("cal", "Timeline", "IS794 Deep Learning, ganjil 2026/2027<br>(laporan minggu 7, poster minggu 13)", R)]


def col(cards, color, title, cls=""):
    return (f'<div class="stage {cls}"><h2>{title}</h2><div class="box" style="border-color:{color}">'
            + '<div class="ar">↓</div>'.join(card(*c, color) for c in cards) + "</div></div>")


html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
body {{ width: {W}px; height: {H}px; background: #fff; font-family: "Segoe UI", sans-serif; color: #1b2433; padding: 18px 26px }}
h1, h2, .ct, .dt {{ font-family: Georgia, serif }}
.top {{ display: grid; grid-template-columns: 330px 1fr; align-items: end }}
.legend {{ justify-self: center; text-align: center }}
.legend h2 {{ font-size: 22px; margin-bottom: 6px }}
.legend .row {{ display: flex; gap: 34px; border: 2px dashed #1f63c4; border-radius: 14px; padding: 8px 30px }}
.legend .t {{ display: flex; flex-direction: column; align-items: center; font-size: 14px; font-weight: 600; gap: 2px }}
.legend .t span.k {{ width: 52px; height: 52px; border: 2px solid; border-radius: 9px; display: flex; align-items: center; justify-content: center }}
.grid {{ display: grid; grid-template-columns: 270px 32px 560px 32px 250px 32px 250px 32px 250px; align-items: stretch; margin-top: 8px }}
.stage h2 {{ font-size: 21px; text-align: center; margin-bottom: 6px; line-height: 1.15; height: 50px; display: flex; align-items: flex-end; justify-content: center }}
.box {{ border: 2.5px dashed; border-radius: 18px; padding: 10px 10px; height: 760px; display: flex; flex-direction: column; justify-content: space-between }}
.s1 .box {{ background: #f6f1fb }} .s2 .box {{ background: #fdf7ea }} .s3 .box {{ background: #f1f8f1 }} .s4 .box {{ background: #eef4fc }} .s5 .box {{ background: #fdf1f1 }}
.card {{ background: #fff; border: 1.6px solid #2b3240; border-radius: 12px; padding: 8px 10px 8px 12px; box-shadow: 0 1px 0 rgba(0,0,0,.08) }}
.ct {{ font-size: 17px; font-weight: 700; margin-bottom: 3px }}
.cb {{ display: flex; gap: 8px; align-items: center; justify-content: space-between }}
.cb ul {{ padding-left: 14px; font-size: 13.2px; line-height: 1.38 }}
.cb ul li::marker {{ color: #5b6472 }}
.ic {{ flex: none }}
code {{ font-family: Consolas, monospace; font-size: 12px; background: #f1f3f6; padding: 0 3px; border-radius: 3px }}
.ar {{ text-align: center; font-size: 20px; line-height: 1; color: #1b2433; margin: 1px 0 }}
.flow {{ display: flex; align-items: center; justify-content: center; font-size: 40px; font-weight: 700; padding-top: 56px }}
.sub {{ display: grid; grid-template-columns: 1fr 26px 1fr; height: 100%; gap: 0 }}
.sub .col {{ border: 2px dashed #2b3240; border-radius: 14px; padding: 8px 8px; display: flex; flex-direction: column; justify-content: space-between; background: rgba(255,255,255,.35) }}
.sub h3 {{ font-family: Georgia, serif; font-size: 16px; text-align: center; margin-bottom: 4px }}
.sub .mid {{ display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700 }}
.go {{ color: #2f8f3a; font-family: Georgia, serif; font-size: 22px }}
.det {{ margin: 12px 120px 0; border: 2px dashed #1b2433; border-radius: 16px; padding: 4px 18px 12px }}
.det h2 {{ font-size: 21px; text-align: center; margin: -2px 0 6px }}
.det .row {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px }}
.dc {{ border: 1.6px solid #2b3240; border-radius: 10px; padding: 8px 10px; display: flex; gap: 8px; align-items: flex-start }}
.dt {{ font-size: 15.5px; font-weight: 700; margin-bottom: 2px }}
.dc p {{ font-size: 12.6px; line-height: 1.35 }}
.cap {{ text-align: center; font-family: Georgia, serif; font-weight: 700; color: #0b3a6e; font-size: 19px; margin-top: 10px }}
</style></head><body>
<div class="top"><div></div><div class="legend"><h2>Component Type</h2><div class="row">
{"".join(f'<div class="t"><span class="k" style="border-color:{c};color:{c}">{icon(i, c, 32)}</span>{n}</div>' for i, n, c in TYPES)}
</div></div></div>
<div class="grid">
{col(s1, P, "Stage 1: Business<br>Understanding", "s1")}
<div class="flow">➜</div>
<div class="stage s2"><h2>Stage 2: Data Understanding &amp; Data Preparation</h2><div class="box" style="border-color:{A}"><div class="sub">
<div class="col"><h3>(a) Data Understanding</h3>{'<div class="ar">↓</div>'.join(card(*c, A) for c in s2a)}</div>
<div class="mid">➜</div>
<div class="col"><h3>(b) Data Preparation</h3>{'<div class="ar">↓</div>'.join(card(*c, A) for c in s2b)}</div>
</div></div></div>
<div class="flow">➜</div>
{col(s3, G, "Stage 3: Modeling", "s3")}
<div class="flow">➜</div>
{col(s4, B, "Stage 4: Evaluation", "s4")}
<div class="flow">➜</div>
{col(s5, R, "Stage 5: Deployment", "s5")}
</div>
<div class="det"><h2>Project Details</h2><div class="row">
{"".join(f'<div class="dc">{icon(i, c, 38)}<div><div class="dt" style="color:{c}">{t}</div><p>{d}</p></div></div>' for i, t, d, c in DET)}
</div></div>
<div class="cap">Gambar: Arsitektur CRISP-DM proyek deteksi kata tidak baku pada abstrak jurnal berbahasa Indonesia (BiLSTM vs IndoBERT).</div>
</body></html>"""


def main():
    src = HERE / "build" / "arch.html"
    src.parent.mkdir(exist_ok=True)
    src.write_text(html, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}",
                    "--force-device-scale-factor=2", f"--screenshot={OUT}", src.as_uri()],
                   check=True, capture_output=True, timeout=120)
    print("ok ->", OUT)


if __name__ == "__main__":
    main()
