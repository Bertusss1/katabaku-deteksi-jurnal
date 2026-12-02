"""Patch idempoten notebook: LOG_TEST_LOSS=1 mencatat loss TEST per epoch ke Csv/train_history_<tag>.json (diagnostik).
Test loss TIDAK dipakai untuk early stopping, pemilihan epoch, maupun threshold; default mati sehingga run resmi tidak berubah.
Bobot sama dengan val loss (wmask * learn) dan token positif tipe unseen dikeluarkan agar kedua kurva sebanding.
  python tools/patch_test_loss.py && python tools/make_run_v5.py
"""
import nbformat
NB = r"C:\Users\Bertus\Project Deeplearning\Project_Deteksi_Jurnal.ipynb"
nb = nbformat.read(NB, as_version=4)

CALL_W = 'train_word3(model, tr_dl, va_dl, EPOCHS_M1, 1e-3, capped_pos_weight(tr_ds).to(DEVICE),\n                    _tag, seed, opt_name="adam", clip=5.0, loss_fn=LOSS_FN, patience=4)'
CALL_B = 'accum=GRAD_ACCUM, loss_fn=LOSS_FN, head_lr_mult=5.0)'
PATCHES = [
    ('SAVE_CKPT = os.environ.get("SAVE_CKPT", "0" if PROTOCOL == "v6x" else "1") == "1"   # v4/v5 default simpan; SAVE_CKPT=0 utk run riwayat',
     'SAVE_CKPT = os.environ.get("SAVE_CKPT", "0" if PROTOCOL == "v6x" else "1") == "1"   # v4/v5 default simpan; SAVE_CKPT=0 utk run riwayat\n'
     'LOG_TEST_LOSS = os.environ.get("LOG_TEST_LOSS", "0") == "1"   # diagnostik kurva loss test; tidak dipakai untuk seleksi', 1),
    ('def val_loss3(model, dl, crit):\n    """Loss validasi berbobot sama dengan training (wmask * learn), tanpa gradien."""',
     'def val_loss3(model, dl, crit, excl_unseen=False):\n    """Loss validasi berbobot sama dengan training (wmask * learn), tanpa gradien.\n'
     '    excl_unseen=True (test): token positif tipe unseen dikeluarkan, setara mask_unseen pada val."""', 1),
    ('            w = batch["wmask"].float() * batch["learn"]\n            s += float(',
     '            w = batch["wmask"].float() * batch["learn"]\n            if excl_unseen:\n                w = w * (1 - batch["unseen"].float())\n            s += float(', 1),
    ('                opt_name="adam", clip=5.0, patience=PATIENCE,',
     '                opt_name="adam", clip=5.0, patience=PATIENCE, te_dl=None,', 1),
    ('        vl = val_loss3(model, va_dl, crit)\n',
     '        vl = val_loss3(model, va_dl, crit)\n'
     '        tsl = val_loss3(model, te_dl, crit, excl_unseen=True) if (LOG_TEST_LOSS and te_dl is not None) else None\n', 1),
    ('val_prec=vm["prec"], val_rec=vm["rec"], sec=round(time.time() - t0, 1)))',
     'val_prec=vm["prec"], val_rec=vm["rec"], test_loss=tsl, sec=round(time.time() - t0, 1)))', 1),
    ('val loss={vl:.4f} | "',
     'val loss={vl:.4f}" + (f" test loss={tsl:.4f}" if tsl is not None else "") + " | "', 1),
    (CALL_W, CALL_W[:-1] + ", te_dl=te_dl)", 3),
    (CALL_B, CALL_B[:-1] + ", te_dl=te_dl)", 2),
]

for old, new, n_exp in PATCHES:
    src = "\n\n".join(c.source for c in nb.cells if c.cell_type == "code")
    if src.count(new) == n_exp:
        print("SKIP (sudah):", old.splitlines()[0][:70]); continue
    assert src.count(old) == n_exp, f"{old[:60]!r}: {src.count(old)} != {n_exp}"
    for c in nb.cells:
        if c.cell_type == "code" and old in c.source:
            c.source = c.source.replace(old, new)
    print("OK:", old.splitlines()[0][:70])
nbformat.write(nb, NB)
