"""Versi skripsi (template Skripsi UMN 2025) dari laporan v7.

  python tools/report_v7/build_skripsi.py   ->  Docs Project Report/Skripsi_IS794_E_v7.docx
  lalu tools/report_v7/update_fields.ps1 (Word) mengisi nomor halaman daftar isi/tabel/gambar/rumus/lampiran.

Isi: Docs/skripsi_v7/{depan,bab1..bab5,lampiran}.md. Baris  @include PATH [shift=n] [from=..] [until=..]  menyalin
Docs/laporan_v7/*.md atau Docs/skripsi_v7/atas_*.md (bagian atas laporan v7 yang diekstrak dari docx).
Angka {{kunci:format}} diisi dari JSON hasil (sama dengan build.py). Judul subbab, tabel, gambar, dan rumus dinomori
ulang per bab; rujukan lama (Figure N, Tabel N) di teks diganti otomatis.
"""
import re
import sys
from pathlib import Path

import docx
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B   # noqa: E402  (resolve, load_data, _get, _fmt)

ROOT, SK = B.ROOT, B.ROOT / "Docs" / "skripsi_v7"
OUT = B.REPORT / "Skripsi_IS794_E_v7.docx"
TITLE = ("Perbandingan IndoBERT dan BiLSTM untuk Deteksi Penggunaan Kata Tidak Baku pada Abstrak Manuskrip Jurnal "
         "Berbahasa Indonesia")
MEMBERS = [("Bertus", ""), ("Steven Nathaniel Trikason", ""),
           ("Alfonsus Haryo Utomo", "")]
FOOT = "Perbandingan IndoBERT dan BiLSTM…, Bertus dkk., Universitas Multimedia Nusantara"
YEAR = "2026"
TNR = "Times New Roman"
TW, TW_L = 14.0, 23.7                     # lebar teks (cm): potret 21-4-3, lanskap 29,7-3-3
CHAPTERS = ["bab1.md", "bab2.md", "bab3.md", "bab4.md", "bab5.md"]
# rujukan antar bagian di laporan v7 -> nomor bab/subbab skripsi (dicek oleh EXPECT di bawah)
REPL = [("(lihat Methodology dan keterbatasan)", "(lihat Subbab 3.4 dan 4.4.6)"),
        ("aturan konteks (lihat Methodology)", "aturan konteks (lihat Subbab 3.5 dan 3.6)"),
        ("label v7 (lihat Methodology)", "label v7 (lihat Subbab 3.4)"),
        ("dijelaskan pada Methodology:", "dijelaskan pada Subbab 3.8:"),
        ("dianalisis pada bagian 7", "dianalisis pada Subbab 3.3.2"),
        ("dijelaskan di Methodology", "dijelaskan di Bab 3"),
        ("(lihat Methodology)", "(lihat Bab 3)"),
        ("Tabel 10 (bagian Methodology)", "Tabel 10 (Bab 3)"),
        ("dibahas di bagian Analysis and Discussion", "dibahas pada Subbab 4.4"),
        ("(lihat bagian 2)", "(lihat Subbab 4.2.2)"),
        ("pengurangan dokumen negatif pada bagian 5", "pengurangan dokumen negatif pada Subbab 3.7")]
EXPECT = {"3.3.2": "EDA Setelah", "3.4": "Pra-pemrosesan", "3.5": "Leksikon", "3.6": "Aturan Konteks",
          "3.7": "Protokol", "3.8": "Arsitektur", "4.2.2": "Selisih Skor", "4.4": "Diskusi", "4.4.6": "Keterbatasan",
          "3.2": "Pengumpulan dan Persiapan"}


# ======================= markdown: include, angka, blok =======================
def expand(path, shift=0, frm=None, until=None):
    out, active = [], frm is None
    for ln in (ROOT / path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(#{2,4}) (.*)", ln)
        if m:
            t = m.group(2).strip()
            if not active and t.startswith(frm or "\0"):
                active = True
            elif active and until and t.startswith(until):
                break
        if not active:
            continue
        if ln.startswith("@include "):
            a = ln.split()
            kw = dict(x.split("=", 1) for x in a[2:])
            out += expand(a[1], shift + int(kw.get("shift", 0)), kw.get("from"), kw.get("until"))
        elif m and shift:
            out.append("#" * (len(m.group(1)) + shift) + " " + m.group(2))
        else:
            out.append(ln)
    return out


def fmt_en(v, f):
    s = B._fmt(v, f)
    return s.replace(".", "\0").replace(",", ".").replace("\0", ",")


def resolve(text, data, en=False):
    if not en:
        return B.resolve(text, data)
    return re.sub(r"\{\{([^}:]+)(?::([^}]+))?\}\}", lambda m: fmt_en(B._get(data, m.group(1).strip()), m.group(2) or "s"),
                  text)


CAP_T = re.compile(r"^Tabel ([A-Z]?\d+)\. (.*)$")
IMG_RE = re.compile(r"^!\[(.+)\]\((.+)\)$")


def parse(md):
    lines, out, i = md.splitlines(), [], 0
    special = re.compile(r"^(#|- |\d+\. |!\[|> |```|@|\|)")
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4}) (.*)", ln)
        if m:
            lvl, t = len(m.group(1)), m.group(2).strip()
            if lvl == 1:
                if "|" in t:
                    n, title = [x.strip() for x in t.split("|")]
                    out.append(dict(t="bab", n=int(n.split()[1]), title=title))
                else:
                    out.append(dict(t="chap", title=t))
            else:
                out.append(dict(t=f"h{lvl}", text=t))
        elif ln.startswith("- "):
            out.append(dict(t="bullet", text=ln[2:].strip()))
        elif re.match(r"^\d+\. ", ln):
            n, t = ln.split(". ", 1)
            out.append(dict(t="num", n=n, text=t.strip()))
        elif IMG_RE.match(ln):
            cap, path = IMG_RE.match(ln).groups()
            mm = re.match(r"^(?:Figure|Gambar) (A?\d+)\. (.*)$", cap)
            out.append(dict(t="img", old=mm.group(1), cap=mm.group(2), path=path))
        elif ln.startswith("> "):
            out.append(dict(t="note", text=ln[2:].strip()))
        elif ln.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append(dict(t="code", lines=lines[i + 1:j]))
            i = j + 1
            continue
        elif ln.startswith("@rumus "):
            key, cap = [x.strip() for x in ln[7:].split("|")]
            out.append(dict(t="eq", key=key, cap=cap))
        elif ln.startswith("@"):
            out.append(dict(t=ln[1:].strip()))
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if out and out[-1]["t"] == "tcap":
                out[-1].update(t="table", rows=rows)
            else:
                out.append(dict(t="table", old=None, cap=None, rows=rows))
            continue
        elif CAP_T.match(ln):
            old, cap = CAP_T.match(ln).groups()
            out.append(dict(t="tcap", old=old, cap=cap))
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not special.match(lines[i]) and not CAP_T.match(lines[i]):
                buf.append(lines[i].strip())
                i += 1
            out.append(dict(t="p", text=" ".join(buf)))
            continue
        i += 1
    assert not any(b["t"] == "tcap" for b in out), "caption tabel tanpa tabel"
    return out


def strip_num(t):
    return re.sub(r"^\d+(\.\d+)*\.?\s+", "", t)


def number(blocks):
    """Nomor subbab/tabel/gambar/rumus per bab, nama bookmark, dan peta rujukan lama -> baru."""
    ch, h2, h3, cnt, refmap, rumus, lamp = None, 0, 0, {}, {}, {}, False
    k = {"n": 0}

    def bm(prefix):
        k["n"] += 1
        return f"_{prefix}{k['n']}"
    for b in blocks:
        t = b["t"]
        if t == "bab":
            ch, h2, lamp = str(b["n"]), 0, False
            cnt[ch] = {"T": 0, "G": 0, "R": 0}
            b["bm"] = bm("h")
        elif t == "chap":
            lamp, ch = b["title"] == "LAMPIRAN", None
            b["bm"] = bm("h")
        elif t == "h2" and lamp:
            ch = re.match(r"Lampiran ([A-Z])", b["text"]).group(1)
            cnt[ch] = {"T": 0, "G": 0, "R": 0}
            b.update(t="lamp", bm=bm("l"))
        elif t == "h2":
            h2, h3 = h2 + 1, 0
            b.update(num=f"{ch}.{h2}", text=strip_num(b["text"]), bm=bm("h"))
        elif t == "h3":
            h3 += 1
            b.update(num=f"{ch}.{h2}.{h3}", text=strip_num(b["text"]), bm=bm("h"))
        elif t == "table" and b.get("old"):
            cnt[ch]["T"] += 1
            b.update(label=f"Tabel {ch}.{cnt[ch]['T']}", bm=bm("t"))
            refmap[("T", b["old"])] = b["label"]
        elif t == "img":
            cnt[ch]["G"] += 1
            b.update(label=f"Gambar {ch}.{cnt[ch]['G']}", bm=bm("g"))
            refmap[("F", b["old"])] = b["label"]
        elif t == "eq":
            cnt[ch]["R"] += 1
            b.update(label=f"{ch}.{cnt[ch]['R']}", bm=bm("r"))
            rumus[b["key"]] = b["label"]
    return refmap, rumus


REF = re.compile(r"\b(Figure|Gambar|Tabel) (A?\d+)\b(?![.,]\d)")


def remap_all(blocks, refmap, rumus):
    miss = set()

    def f(s):
        def one(m):
            key = ("T" if m.group(1) == "Tabel" else "F", m.group(2))
            if key not in refmap:
                miss.add(m.group(0))
            return refmap.get(key, m.group(0))
        s = REF.sub(one, s)
        return re.sub(r"\[\[rumus:(\w+)\]\]", lambda m: f"({rumus[m.group(1)]})", s)
    for b in blocks:
        for key in ("text", "cap"):
            if b.get(key):
                b[key] = f(b[key])
        if b.get("rows"):
            b["rows"] = [[f(c) for c in r] for r in b["rows"]]
    return miss


# ======================= rumus (OMML) =======================
def _r(t, plain=True):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{t}</m:t></m:r>'


def _v(t):
    return _r(t, plain=False)


def _f(n, d):
    return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"


def _sub(b, s):
    return f"<m:sSub><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>"


def _par(x, l="(", r=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{l}"/><m:endChr m:val="{r}"/></m:dPr><m:e>{x}</m:e></m:d>'


def _rad(x):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{x}</m:e></m:rad>'


def _sum(sub, sup, e):
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr><m:sub>{sub}</m:sub>'
            f'<m:sup>{sup}</m:sup><m:e>{e}</m:e></m:nary>')


EQ = {
    "bce": _v("L") + _r(" = −") + _f(_r("1"), _v("N")) + _sum(_v("i") + _r("=1"), _v("N"), _par(
        _v("w") + _r(" ") + _sub(_v("y"), _v("i")) + _r(" log ") + _par(_sub(_v("p"), _v("i"))) + _r(" + ")
        + _par(_r("1 − ") + _sub(_v("y"), _v("i"))) + _r(" log ") + _par(_r("1 − ") + _sub(_v("p"), _v("i"))), "[", "]")),
    "presisi": _r("Presisi = ") + _f(_r("TP"), _r("TP + FP")),
    "recall": _r("Recall = ") + _f(_r("TP"), _r("TP + FN")),
    "f1": _r("F1 = ") + _f(_r("2 × Presisi × Recall"), _r("Presisi + Recall")),
    "mcc": _r("MCC = ") + _f(_r("TP × TN − FP × FN"), _rad(_par(_r("TP + FP")) + _par(_r("TP + FN"))
                                                         + _par(_r("TN + FP")) + _par(_r("TN + FN")))),
}


# ======================= docx: gaya dan primitif =======================
def set_font(el, name=TNR):
    rpr = el.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), name)
    col = rpr.find(qn("w:color"))
    if col is not None:
        for a in ("w:themeColor", "w:themeShade", "w:themeTint"):
            if col.get(qn(a)) is not None:
                del col.attrib[qn(a)]


def setup_styles(doc):
    st = doc.styles
    nm = st["Normal"]
    nm.font.size = Pt(12)
    set_font(nm.element)
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "id-ID")
    nm.element.get_or_add_rPr().append(lang)
    pf = nm.paragraph_format
    pf.line_spacing, pf.space_after, pf.space_before = 1.5, Pt(0), Pt(0)
    for name, size, align, before, after in (("Heading 1", 14, WD_ALIGN_PARAGRAPH.CENTER, 0, 18),
                                             ("Heading 2", 12, WD_ALIGN_PARAGRAPH.LEFT, 12, 4),
                                             ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT, 8, 2)):
        s = st[name]
        s.font.size, s.font.bold, s.font.italic, s.font.color.rgb = Pt(size), True, False, RGBColor(0, 0, 0)
        set_font(s.element)
        p = s.paragraph_format
        p.alignment, p.space_before, p.space_after, p.keep_with_next, p.line_spacing = align, Pt(before), Pt(after), True, 1.5
    for name, size, align, sp, after in (("Keterangan Tabel", 10, WD_ALIGN_PARAGRAPH.CENTER, 1.0, 3),
                                         ("Keterangan Gambar", 10, WD_ALIGN_PARAGRAPH.CENTER, 1.0, 12),
                                         ("Isi Tabel", 10, WD_ALIGN_PARAGRAPH.LEFT, 1.0, 0),
                                         ("Daftar Entri", 12, WD_ALIGN_PARAGRAPH.LEFT, 1.0, 8),
                                         ("Daftar Pustaka", 12, WD_ALIGN_PARAGRAPH.LEFT, 1.0, 10),
                                         ("Judul Lampiran", 12, WD_ALIGN_PARAGRAPH.LEFT, 1.5, 6)):
        s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = nm
        s.font.size = Pt(size)
        set_font(s.element)
        p = s.paragraph_format
        p.alignment, p.line_spacing, p.space_after = align, sp, Pt(after)
    st["Keterangan Tabel"].paragraph_format.space_before = Pt(8)
    st["Keterangan Tabel"].paragraph_format.keep_with_next = True
    st["Judul Lampiran"].font.bold = True
    dp = st["Daftar Pustaka"].paragraph_format
    dp.left_indent, dp.first_line_indent = Cm(1.25), Cm(-1.25)
    for name in ("Header", "Footer"):
        if name in [s.name for s in st]:
            set_font(st[name].element)
            st[name].paragraph_format.line_spacing = 1.0


TOK = re.compile(r"(\*\*\*[^*]+?\*\*\*|\*\*[^*]+?\*\*|\*[^*\s][^*]*?\*|`[^`]+`|<<[^>]+>>)")


def runs(p, text, size=None, bold=False, italic=False):
    for part in TOK.split(text):
        if not part:
            continue
        b, i, code, ph = bold, italic, False, False
        if part.startswith("***") and part.endswith("***"):
            part, b, i = part[3:-3], True, True
        elif part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        elif part.startswith("`") and part.endswith("`"):
            part, code = part[1:-1], True
        elif part.startswith("<<") and part.endswith(">>"):
            ph = True
        r = p.add_run(part)
        r.bold, r.italic = b or None, i or None
        if size:
            r.font.size = Pt(size)
        if code:
            r.font.name = "Courier New"
        if ph:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


INDENT = True   # indentasi baris pertama paragraf isi (dimatikan oleh build_panduan.py)


def para(doc, text="", style=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=None, size=None, bold=False,
         italic=False, before=None, after=None, spacing=None, keep=False):
    indent = INDENT if indent is None else indent
    p = doc.add_paragraph(style=style)
    pf = p.paragraph_format
    if align is not None:
        pf.alignment = align
    if indent:
        pf.first_line_indent = Cm(1.25)
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)
    if spacing is not None:
        pf.line_spacing = spacing
    if keep:
        pf.keep_with_next = True
    if text:
        runs(p, text, size=size, bold=bold, italic=italic)
    return p


def bookmark(p, name, _id={"n": 0}):
    _id["n"] += 1
    s, e = OxmlElement("w:bookmarkStart"), OxmlElement("w:bookmarkEnd")
    s.set(qn("w:id"), str(_id["n"]))
    s.set(qn("w:name"), name)
    e.set(qn("w:id"), str(_id["n"]))
    p._p.insert(1 if p._p.pPr is not None else 0, s)
    p._p.append(e)


def field(p, instr, placeholder="1"):
    for kind, val in (("begin", None), ("instr", instr), ("separate", None), ("text", placeholder), ("end", None)):
        r = p.add_run()
        if kind == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {val} "
            r._r.append(it)
        elif kind == "text":
            r.text = val
        else:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            r._r.append(fc)


def shade(el, fill):
    pr = el.get_or_add_tcPr() if hasattr(el, "get_or_add_tcPr") else el.get_or_add_pPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    pr.append(sh)


def page_setup(sec, landscape=False):
    sec.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    sec.page_width, sec.page_height = (Cm(29.7), Cm(21.0)) if landscape else (Cm(21.0), Cm(29.7))
    sec.left_margin, sec.right_margin = (Cm(3), Cm(3)) if landscape else (Cm(4), Cm(3))
    sec.top_margin, sec.bottom_margin = (Cm(4), Cm(3)) if landscape else (Cm(3), Cm(3))
    sec.header_distance, sec.footer_distance = Cm(1.25), Cm(1.0)


def pgnum(sec, fmt, start=None):
    sp = sec._sectPr
    for old in sp.findall(qn("w:pgNumType")):
        sp.remove(old)
    el = OxmlElement("w:pgNumType")
    el.set(qn("w:fmt"), fmt)
    if start is not None:
        el.set(qn("w:start"), str(start))
    cols = sp.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(el)
    else:
        sp.append(el)


def footer_and_watermark(sec):
    ft = sec.footer
    ft.is_linked_to_previous = False
    p = ft.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    field(p, "PAGE")
    p2 = ft.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.line_spacing = 1.0
    runs(p2, FOOT, size=10)
    hd = sec.header
    hd.is_linked_to_previous = False
    rid, _ = hd.part.get_or_add_image(str(SK / "img" / "umn_watermark.png"))
    cx, cy = Cm(8.15), Cm(15.0)
    xml = (f'<w:drawing {nsdecls("w", "wp", "a", "pic", "r")}><wp:anchor distT="0" distB="0" distL="0" distR="0" '
           f'simplePos="0" relativeHeight="0" behindDoc="1" locked="1" layoutInCell="1" allowOverlap="1">'
           f'<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="margin"><wp:align>center</wp:align></wp:positionH>'
           f'<wp:positionV relativeFrom="page"><wp:align>center</wp:align></wp:positionV><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/><wp:docPr id="9001" name="Watermark UMN"/>'
           f'<wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="umn_watermark.png"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
           f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
           f'</wp:anchor></w:drawing>')
    hd.paragraphs[0].add_run()._r.append(parse_xml(xml))


def heading(doc, text, level=1, br=None, pagebreak=True, bm=None):
    p = doc.add_paragraph(style=f"Heading {level}")
    if level == 1 and pagebreak:
        p.paragraph_format.page_break_before = True
    if br:
        p.add_run(br)
        p.add_run().add_break(WD_BREAK.LINE)
    p.add_run(text)
    if bm:
        bookmark(p, bm)
    return p


def col_widths(rows, total, size):
    """Tiap kolom minimal selebar kata terpanjangnya (maks 18 huruf) agar kata tidak terpotong;
    sisa lebar dibagi sebanding panjang rata-rata isi kolom."""
    clean = lambda s: re.sub(r"[*`]", "", s)
    n, ch = len(rows[0]), 0.21 * size / 10           # lebar rata-rata satu huruf (cm), huruf tebal di header
    mins, avgs = [], []
    for j in range(n):
        col = [clean(r[j]) for r in rows]
        longest = max((len(w) for c in col for w in c.split()), default=2)
        mins.append(min(longest, 18) * ch + 0.5)
        avgs.append(sum(min(len(c), 80) for c in col) / len(col) + 1)
    rest = total - sum(mins)
    if rest <= 0:
        return [total * m / sum(mins) for m in mins]
    return [m + rest * a / sum(avgs) for m, a in zip(mins, avgs)]


def table(doc, rows, size=10, total=TW):
    n = max(len(r) for r in rows)
    rows = [r + [""] * (n - len(r)) for r in rows]
    t = doc.add_table(rows=len(rows), cols=n)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = col_widths(rows, total, size)
    tw = t._tbl.tblPr.find(qn("w:tblW"))
    tw.set(qn("w:type"), "dxa")
    tw.set(qn("w:w"), str(int(total * 567)))
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(lay)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for r in t.rows:
        for c, w in zip(r.cells, widths):
            c.width = Cm(w)
    for i, r in enumerate(rows):
        if i == 0:
            trpr = t.rows[0]._tr.get_or_add_trPr()
            h = OxmlElement("w:tblHeader")
            trpr.append(h)
        for j, c in enumerate(r):
            cell = t.cell(i, j)
            p = cell.paragraphs[0]
            p.style = "Isi Tabel"
            runs(p, c.replace("**", "") if i == 0 else c, size=size, bold=i == 0)
            if i == 0:
                shade(cell._tc, "D9D9D9")
    return t


def picture(doc, path, max_w):
    w, h = Image.open(ROOT / path).size
    max_h = 19.0 if h / w > 1.2 else 11.5        # diagram tinggi boleh hampir satu halaman, grafik biasa dibatasi
    width = min(max_w, max_h * w / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(str(ROOT / path), width=Cm(width))


# ======================= halaman depan =======================
def centered(doc, text, size=12, bold=False, before=0, after=0, spacing=1.0):
    return para(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=size, bold=bold, before=before,
                after=after, spacing=spacing)


def title_block(doc, judul_page):
    centered(doc, TITLE.upper(), size=14, bold=True, before=0 if judul_page else 24, after=18, spacing=1.15)
    if judul_page:
        centered(doc, "<<Jenis Karya>>", before=6)
        centered(doc, "Diajukan sebagai Salah Satu Syarat untuk Memperoleh", before=12)
        centered(doc, "Gelar Sarjana <<Program Studi>>", after=6)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.add_run().add_picture(str(SK / "img" / "umn_logo.png"), height=Cm(5.2 if judul_page else 6.0))
    if not judul_page:
        centered(doc, "<<Jenis Karya>>", before=18)
    first = True
    for nm, nim in MEMBERS:
        centered(doc, nm, bold=True, before=24 if first else 8)
        centered(doc, nim, bold=True)
        first = False
    for k, t in enumerate(("PROGRAM STUDI <<NAMA BIDANG STUDI>>", "<<NAMA FAKULTAS>>",
                           "UNIVERSITAS MULTIMEDIA NUSANTARA", "TANGERANG", YEAR)):
        centered(doc, t, bold=True, before=30 if k == 0 else 2)


def field_rows(doc, rows, tab=5.5):
    for a, b in rows:
        p = para(doc, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(tab))
        runs(p, f"{a}\t: {b}")


def sign(doc, place_date, names, materai=False):
    p = para(doc, place_date, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=18)
    p.paragraph_format.left_indent = Cm(8)
    if materai:
        q = para(doc, "*materai Rp 10.000,00", align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, size=10, before=36)
        q.paragraph_format.left_indent = Cm(8)
    for k, nm in enumerate(names):
        before = (18 if materai else 48) if k == 0 else 4
        q = para(doc, f"({nm})", align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=before, spacing=1.15)
        q.paragraph_format.left_indent = Cm(8)


def form_pages(doc, toc):
    # HALAMAN PERNYATAAN TIDAK PLAGIAT
    heading(doc, "HALAMAN PERNYATAAN TIDAK PLAGIAT", bm=toc.add(1, "HALAMAN PERNYATAAN TIDAK PLAGIAT"))
    para(doc, "Dengan ini saya,", indent=False)
    field_rows(doc, [("Nama", "<<Nama Lengkap>>"), ("Nomor Induk Mahasiswa", "<<NIM>>"),
                     ("Program Studi", "<<Program Studi>>")])
    para(doc, "Skripsi dengan judul:", indent=False)
    centered(doc, TITLE, bold=True, before=4, after=4, spacing=1.5)
    para(doc, "Merupakan hasil karya saya sendiri bukan plagiat dari laporan karya tulis ilmiah yang ditulis oleh orang "
              "lain, dan semua sumber, baik yang dikutip maupun dirujuk, telah saya nyatakan dengan benar serta "
              "dicantumkan di Daftar Pustaka.", indent=False)
    para(doc, "Jika di kemudian hari terbukti ditemukan kecurangan/penyimpangan, baik dalam pelaksanaan maupun dalam "
              "penulisan laporan karya tulis ilmiah, saya bersedia menerima konsekuensi dinyatakan TIDAK LULUS untuk "
              "mata kuliah yang telah saya tempuh.", indent=False)
    sign(doc, "Tangerang, <<Tanggal>>", ["<<Nama Lengkap>>"], materai=True)
    # HALAMAN PENGESAHAN
    heading(doc, "HALAMAN PENGESAHAN", bm=toc.add(1, "HALAMAN PENGESAHAN"))
    centered(doc, "<<Jenis Karya>> dengan judul", spacing=1.5)
    centered(doc, TITLE, bold=True, spacing=1.5)
    centered(doc, "Oleh", spacing=1.5)
    field_rows(doc, [("Nama", "<<Nama Lengkap>>"), ("NIM", "<<NIM>>"), ("Program Studi", "<<Program Studi>>"),
                     ("Fakultas", "<<Nama Fakultas>>")], tab=4)
    centered(doc, "Telah diujikan pada hari <<Hari>>, <<Tanggal Sidang>>", before=6, spacing=1.5)
    centered(doc, "Pukul <<00.00>> s.d. <<00.00>> dan dinyatakan", spacing=1.5)
    centered(doc, "LULUS", bold=True, spacing=1.5)
    centered(doc, "Dengan susunan penguji sebagai berikut.", spacing=1.5, after=6)
    sig = doc.add_table(rows=3, cols=2)
    roles = [("Ketua Sidang", "Penguji"), ("Pembimbing", None), ("Ketua <<Program Studi>>", None)]
    for i, (a, b) in enumerate(roles):
        cells = sig.rows[i].cells
        if b is None:
            cells = [cells[0].merge(cells[1])]
        for c, role in zip(cells, (a, b) if b else (a,)):
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            runs(p, role)
            for t, sp in (("", 30), ("<<Nama Lengkap & gelar Dosen>>", 0), ("<<NIDN/NIK>>", 0)):
                q = c.add_paragraph()
                q.alignment = WD_ALIGN_PARAGRAPH.CENTER
                q.paragraph_format.space_before = Pt(sp)
                q.paragraph_format.line_spacing = 1.0
                runs(q, t)
    # HALAMAN PERSETUJUAN PUBLIKASI KARYA ILMIAH
    heading(doc, "HALAMAN PERSETUJUAN PUBLIKASI KARYA ILMIAH",
            bm=toc.add(1, "HALAMAN PERSETUJUAN PUBLIKASI KARYA ILMIAH"))
    para(doc, "Yang bertanda tangan di bawah ini:", indent=False)
    field_rows(doc, [("Nama", "<<Nama Lengkap>>"), ("NIM", "<<NIM>>"), ("Program Studi", "<<Program Studi>>"),
                     ("Jenjang", "*D3/S1/S2"), ("Judul Karya Ilmiah", TITLE)], tab=4.5)
    doc.paragraphs[-1].paragraph_format.left_indent = Cm(4.85)
    doc.paragraphs[-1].paragraph_format.first_line_indent = Cm(-4.85)
    para(doc, "Menyatakan dengan sesungguhnya bahwa saya bersedia (pilih salah satu):", indent=False, before=6)
    opts = [(0, "Saya bersedia memberikan izin sepenuhnya kepada Universitas Multimedia Nusantara untuk mempublikasikan "
                "hasil karya ilmiah saya ke dalam repositori Knowledge Center sehingga dapat diakses oleh Sivitas "
                "Akademika UMN/Publik. Saya menyatakan bahwa karya ilmiah yang saya buat tidak mengandung data yang "
                "bersifat konfidensial."),
            (0, "Saya tidak bersedia mempublikasikan hasil karya ilmiah ini ke dalam repositori Knowledge Center, "
                "dikarenakan: dalam proses pengajuan publikasi ke jurnal/konferensi nasional/internasional (dibuktikan "
                "dengan letter of acceptance) **."),
            (0, "Lainnya, pilih salah satu:"), (1, "Hanya dapat diakses secara internal Universitas Multimedia Nusantara"),
            (1, "Embargo publikasi karya ilmiah dalam kurun waktu 3 tahun.")]
    for lvl, t in opts:
        p = para(doc, indent=False, spacing=1.15, after=4)
        p.paragraph_format.left_indent = Cm(0.8 + lvl * 0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(0.8 + lvl * 0.8))
        r = p.add_run("☐")
        r.font.name = "Segoe UI Symbol"
        runs(p, "\t" + t)
    sign(doc, "Tangerang, <<Tanggal>>", ["_______________________"])
    for t in ("* Pilih salah satu", "** Jika tidak bisa membuktikan LoA jurnal/HKI, saya bersedia mengizinkan penuh "
              "karya ilmiah saya untuk dipublikasikan ke KC UMN dan menjadi hak institusi UMN."):
        para(doc, t, indent=False, size=9, spacing=1.0, before=6 if t.startswith("* ") else 0)


def depan_text(data):
    raw = (SK / "depan.md").read_text(encoding="utf-8")
    parts = {}
    for chunk in raw.split("@@ ")[1:]:
        head, body = chunk.split("\n", 1)
        parts[head.strip()] = resolve(body, data, en=head.startswith("ABSTRACT"))
    return parts


def write_blocks(doc, blocks, tw=TW):
    for b in blocks:
        t = b["t"]
        if t == "p":
            para(doc, b["text"])
        elif t in ("bullet", "num"):
            p = para(doc, indent=False)
            pf = p.paragraph_format
            pf.left_indent, pf.first_line_indent = Cm(0.75), Cm(-0.75)
            pf.tab_stops.add_tab_stop(Cm(0.75))
            runs(p, ("•" if t == "bullet" else f"{b['n']}.") + "\t" + b["text"])
        elif t == "h4":
            para(doc, b["text"], indent=False, bold=True, before=6, keep=True, align=WD_ALIGN_PARAGRAPH.LEFT)
        elif t == "note":
            para(doc, b["text"], indent=False, size=10, italic=True, spacing=1.0, before=4, after=6,
                 align=WD_ALIGN_PARAGRAPH.LEFT)
        elif t == "code":
            for k, ln in enumerate(b["lines"]):
                p = para(doc, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.0,
                         before=4 if k == 0 else 0, after=4 if k == len(b["lines"]) - 1 else 0)
                p.paragraph_format.left_indent = Cm(0.5)
                r = p.add_run(ln)
                r.font.name, r.font.size = "Courier New", Pt(9)
                shade(p._p, "F2F2F2")
        elif t == "img":
            picture(doc, b["path"], tw)
            p = doc.add_paragraph(style="Keterangan Gambar")
            runs(p, f"{b['label']} {b['cap']}")
            bookmark(p, b["bm"])
        elif t == "table":
            if b.get("label"):
                p = doc.add_paragraph(style="Keterangan Tabel")
                runs(p, f"{b['label']} {b['cap']}")
                bookmark(p, b["bm"])
            table(doc, b["rows"], size=9 if len(b["rows"][0]) >= 7 else 10, total=tw)
            doc.add_paragraph().paragraph_format.line_spacing = 1.0
        elif t == "eq":
            p = doc.add_paragraph()
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(6), Pt(6)
            ts = p.paragraph_format.tab_stops
            ts.add_tab_stop(Cm(tw / 2), WD_TAB_ALIGNMENT.CENTER)
            ts.add_tab_stop(Cm(tw), WD_TAB_ALIGNMENT.RIGHT)
            p.add_run("\t")
            p._p.append(parse_xml(f'<m:oMath {nsdecls("m", "w")}>{EQ[b["key"]]}</m:oMath>'))
            p.add_run(f"\t({b['label']})")
            bookmark(p, b["bm"])
        elif t == "h2":
            p = doc.add_paragraph(style="Heading 2")
            p.add_run(f"{b['num']}  {b['text']}")
            bookmark(p, b["bm"])
        elif t == "h3":
            p = doc.add_paragraph(style="Heading 3")
            p.add_run(f"{b['num']}  {b['text']}")
            bookmark(p, b["bm"])
        else:
            raise ValueError(t)


class Toc:
    def __init__(self):
        self.items, self.n = [], 0

    def add(self, level, text):
        self.n += 1
        bm = f"_d{self.n}"
        self.items.append((level, text, bm))
        return bm


def list_page(doc, title, toc, entries, kind):
    heading(doc, title, bm=toc.add(1, title))
    for level, text, bm in entries:
        p = doc.add_paragraph(style="Daftar Entri")
        pf = p.paragraph_format
        if kind == "isi":
            ind = {1: 0.0, 2: 0.6, 3: 1.6}[level]
            hang = {1: 0.0, 2: 1.0, 3: 1.4}[level]
        else:
            ind, hang = 0.0, 2.2
        pf.left_indent, pf.first_line_indent, pf.right_indent = Cm(ind + hang), Cm(-hang), Cm(1.0)
        pf.tab_stops.add_tab_stop(Cm(TW), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        runs(p, text + "\t")
        field(p, f"PAGEREF {bm} \\h")


# ======================= utama =======================
def build(dst=OUT):
    data = B.load_data()
    lsum = ROOT / "Csv" / "v7" / "lossseen" / "summary.json"
    assert "ls" in data, f"{lsum} belum ada"
    md = []
    for f in CHAPTERS:
        md.append("\n".join(expand(f"Docs/skripsi_v7/{f}")))
    refs = [re.sub(r"^\[\d+\]\s*", "", ln) for ln in (B.CONTENT / "references.md").read_text(encoding="utf-8").splitlines()
            if re.match(r"^\[\d+\]", ln)]
    md.append("# DAFTAR PUSTAKA\n\n@pustaka")
    md.append("\n".join(expand("Docs/skripsi_v7/lampiran.md")))
    text = B.resolve("\n\n".join(md), data)
    for a, b in REPL:
        text = text.replace(a, b)
    blocks = parse(text)
    refmap, rumus = number(blocks)
    miss = remap_all(blocks, refmap, rumus)
    heads = {b["num"]: b["text"] for b in blocks if b["t"] in ("h2", "h3")}
    for num, prefix in EXPECT.items():
        assert heads.get(num, "").startswith(prefix), f"subbab {num} = {heads.get(num)!r}, diharapkan {prefix!r}"
    left = [b.get("text", "") for b in blocks if re.search(r"\bFigure\b", b.get("text", "") or "")]
    print("rujukan tak terpetakan:", sorted(miss) or "-", "| sisa 'Figure':", len(left))

    doc = docx.Document()
    setup_styles(doc)
    doc.core_properties.title = TITLE
    doc.core_properties.author = ", ".join(n for n, _ in MEMBERS)
    s1 = doc.sections[0]
    page_setup(s1)
    # ---- sampul (tanpa nomor halaman) ----
    title_block(doc, judul_page=False)
    # ---- bagian depan (romawi) ----
    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    page_setup(s2)
    pgnum(s2, "lowerRoman", 1)
    footer_and_watermark(s2)
    title_block(doc, judul_page=True)
    toc = Toc()
    form_pages(doc, toc)
    dep = depan_text(data)
    heading(doc, "KATA PENGANTAR", bm=toc.add(1, "KATA PENGANTAR"))
    write_blocks(doc, parse(dep["KATA PENGANTAR"]))
    sign(doc, "Tangerang, <<Tanggal Pengumpulan>>", [n for n, _ in MEMBERS])
    for key in ("ABSTRAK", "ABSTRACT (English)"):
        p = centered(doc, TITLE.upper(), bold=True, spacing=1.15)
        p.paragraph_format.page_break_before = True
        centered(doc, "(" + ", ".join(n for n, _ in MEMBERS) + ")", after=12, spacing=1.15)
        heading(doc, key, pagebreak=False, bm=toc.add(1, key))
        for b in parse(dep[key]):
            para(doc, b["text"], indent=b["text"][:2] != "**", spacing=1.15 if b["text"][:2] != "**" else 1.5,
                 before=12 if b["text"][:2] == "**" else None)
    # daftar-daftar (entri dari blok yang sudah dinomori)
    body_toc = []
    for b in blocks:
        if b["t"] == "bab":
            body_toc.append((1, f"BAB {b['n']}  {b['title']}", b["bm"]))
        elif b["t"] == "chap":
            body_toc.append((1, b["title"], b["bm"]))
        elif b["t"] in ("h2", "h3"):
            body_toc.append((int(b["t"][1]), f"{b['num']}  {b['text']}", b["bm"]))
    tabs = [(1, f"{b['label']} {b['cap']}", b["bm"]) for b in blocks if b["t"] == "table" and b.get("label")]
    figs = [(1, f"{b['label']} {b['cap']}", b["bm"]) for b in blocks if b["t"] == "img"]
    eqs = [(1, f"Rumus {b['label']} {b['cap']}", b["bm"]) for b in blocks if b["t"] == "eq"]
    lamps = [(1, b["text"], b["bm"]) for b in blocks if b["t"] == "lamp"]
    names = ["DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR", "DAFTAR RUMUS", "DAFTAR LAMPIRAN"]
    pre = [(1, "HALAMAN PERNYATAAN TIDAK PLAGIAT", "_d1"), (1, "HALAMAN PENGESAHAN", "_d2"),
           (1, "HALAMAN PERSETUJUAN PUBLIKASI KARYA ILMIAH", "_d3"), (1, "KATA PENGANTAR", "_d4"),
           (1, "ABSTRAK", "_d5"), (1, "ABSTRACT (English)", "_d6")]
    pre += [(1, n, f"_d{7 + k}") for k, n in enumerate(names)]
    for k, (n, entries, kind) in enumerate(zip(names, (pre + body_toc, tabs, figs, eqs, lamps),
                                               ("isi", "x", "x", "x", "x"))):
        list_page(doc, n, toc, entries, kind)
    assert [b for _, _, b in toc.items] == [b for _, _, b in pre], "bookmark daftar isi bagian depan tidak cocok"
    # ---- isi (angka) ----
    s3 = doc.add_section(WD_SECTION.NEW_PAGE)
    page_setup(s3)
    pgnum(s3, "decimal", 1)
    first, i = True, 0
    while i < len(blocks):
        b = blocks[i]
        t = b["t"]
        if t == "bab":
            heading(doc, b["title"], br=f"BAB {b['n']}", pagebreak=not first, bm=b["bm"])
        elif t == "chap":
            heading(doc, b["title"], pagebreak=not first, bm=b["bm"])
        elif t == "pustaka":
            for r in refs:
                runs(doc.add_paragraph(style="Daftar Pustaka"), r)
        elif t == "lamp":
            p = doc.add_paragraph(style="Judul Lampiran")
            if blocks[i - 1]["t"] != "chap":
                p.paragraph_format.page_break_before = True
            p.add_run(b["text"])
            bookmark(p, b["bm"])
        elif t == "formulir":
            formulir(doc)
        elif t in ("landscape", "portrait"):
            s = doc.add_section(WD_SECTION.NEW_PAGE)
            page_setup(s, landscape=t == "landscape")
            pgnum(s, "decimal")
        else:
            j = i
            while j < len(blocks) and blocks[j]["t"] not in ("bab", "chap", "pustaka", "lamp", "formulir",
                                                              "landscape", "portrait"):
                j += 1
            land = doc.sections[-1].orientation == WD_ORIENT.LANDSCAPE
            write_blocks(doc, blocks[i:j], tw=TW_L if land else TW)
            i = j
            first = False
            continue
        first = False
        i += 1
    doc.save(dst)
    print("ditulis", dst, "|", len(body_toc), "judul,", len(tabs), "tabel,", len(figs), "gambar,", len(eqs), "rumus")


def formulir(doc):
    centered(doc, "FORMULIR KONSULTASI SKRIPSI – FAKULTAS TEKNIK & INFORMATIKA", bold=True, after=8, spacing=1.15)
    field_rows(doc, [("Dosen Pembimbing", ""), ("Jurusan", ""), ("Semester", ""), ("Nama", ""), ("NIM", "")], tab=4)
    para(doc, "Catatan: Form ini wajib dibawa pada saat konsultasi dan dilampirkan di dalam skripsi (minimal 8 kali "
              "konsultasi).", indent=False, size=10, spacing=1.0, before=6, after=6)
    rows = [["No", "Tanggal Konsultasi", "Agenda/Pokok Bahasan", "Saran Perbaikan", "Paraf Dosen Pembimbing"]]
    rows += [[str(k), "", "", "", ""] for k in range(1, 9)]
    t = table(doc, rows)
    for r in t.rows[1:]:
        r.height = Cm(1.2)
    sign(doc, "Tangerang, <<Tanggal>>", ["Dosen Pembimbing"])


if __name__ == "__main__":
    build()
