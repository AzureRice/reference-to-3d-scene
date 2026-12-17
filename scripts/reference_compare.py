#!/usr/bin/env python3
"""Reference vs render comparison (human-viewable side / overlay / diff) and contact sheets.

Requires Pillow (PIL). Run with a Python that has Pillow, e.g. on this machine:
  python (with Pillow installed)

Examples:
  python reference_compare.py --ref refs/main.png --render renders/main_v1.png --out renders/cmp_v1
  python reference_compare.py sheet --dir renders --out renders/sheet.png --cols 4 --thumb 480
"""
import argparse
import os
import sys

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps
except Exception as exc:  # noqa: BLE001
    sys.stderr.write("Pillow is required: " + str(exc) + "\n")
    raise

IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")


def _font(size=22):
    try:
        return ImageFont.load_default(size=size)
    except Exception:  # older Pillow
        return ImageFont.load_default()


def _rgb(im):
    return im.convert("RGB")


def _fit(im, size, fit="contain", bg=(14, 15, 18)):
    """Resize image into (w, h). contain: letterbox; cover: center-crop."""
    w, h = size
    if fit == "cover":
        return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.5))
    im2 = im.copy()
    im2.thumbnail((w, h), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), bg)
    canvas.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2))
    return canvas


def _labeled(im, label, size=24):
    out = Image.new("RGB", (im.width, im.height + size + 10), (14, 15, 18))
    out.paste(_rgb(im), (0, size + 8))
    d = ImageDraw.Draw(out)
    d.text((6, 4), label, fill=(230, 232, 236), font=_font(size - 2))
    return out


def compare(ref_path, render_path, out_prefix, modes, fit="contain", label_ref="REF", label_render="RENDER"):
    ref = _rgb(Image.open(ref_path))
    ren = _rgb(Image.open(render_path))
    W = min(1600, max(ref.width, ren.width))
    H = int(W * ref.height / ref.width)
    os.makedirs(os.path.dirname(os.path.abspath(out_prefix)) or ".", exist_ok=True)
    written = []

    if "side" in modes:
        a = _fit(ref, (W, H), "contain")
        b = _fit(ren, (W, H), "contain")
        canvas = Image.new("RGB", (W, H * 2 + 56), (14, 15, 18))
        canvas.paste(_labeled(a, label_ref), (0, 0))
        canvas.paste(_labeled(b, label_render), (0, H + 28))
        p = out_prefix + "_side.png"
        canvas.save(p)
        written.append(p)

    if "overlay" in modes:
        a = _fit(ref, (W, H), fit)
        b = _fit(ren, (W, H), fit)
        p = out_prefix + "_overlay.png"
        Image.blend(a, b, 0.5).save(p)
        written.append(p)

    if "diff" in modes:
        a = _fit(ref, (W, H), fit)
        b = _fit(ren, (W, H), fit)
        d = ImageChops.difference(a, b)
        d = ImageOps.autocontrast(d)
        p = out_prefix + "_diff.png"
        d.save(p)
        written.append(p)

    return written


def make_sheet(directory, out_path, cols=4, thumb=480):
    files = sorted(
        os.path.join(directory, f)
        for f in os.listdir(directory)
        if f.lower().endswith(IMG_EXTS)
    )
    if not files:
        raise SystemExit("no images in " + directory)
    cols = max(1, cols)
    rows = (len(files) + cols - 1) // cols
    cell_w, cell_h = thumb, int(thumb * 0.66)
    pad, bar = 6, 26
    sheet = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + bar + pad) + pad), (14, 15, 18))
    d = ImageDraw.Draw(sheet)
    fnt = _font(16)
    for i, fp in enumerate(files):
        im = _fit(_rgb(Image.open(fp)), (cell_w, cell_h), "contain")
        x = pad + (i % cols) * (cell_w + pad)
        y = pad + (i // cols) * (cell_h + bar + pad)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + cell_h + 4), os.path.basename(fp), fill=(220, 222, 226), font=fnt)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    sheet.save(out_path)
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", help="reference image")
    ap.add_argument("--render", help="render image")
    ap.add_argument("--out", help="output prefix for compare modes")
    ap.add_argument("--modes", default="side,overlay,diff", help="comma list: side,overlay,diff")
    ap.add_argument("--fit", default="contain", choices=["contain", "cover"])
    ap.add_argument("--label-ref", default="REF")
    ap.add_argument("--label-render", default="RENDER")
    sub = ap.add_subparsers(dest="cmd")
    sh = sub.add_parser("sheet", help="contact sheet of a directory")
    sh.add_argument("--dir", required=True)
    sh.add_argument("--out", required=True)
    sh.add_argument("--cols", type=int, default=4)
    sh.add_argument("--thumb", type=int, default=480)
    args = ap.parse_args(argv)

    if args.cmd == "sheet":
        print(make_sheet(args.dir, args.out, args.cols, args.thumb))
        return 0
    if not (args.ref and args.render and args.out):
        ap.error("--ref, --render and --out are required (or use the sheet subcommand)")
    modes = [m.strip() for m in args.modes.split(",") if m.strip()]
    for p in compare(args.ref, args.render, args.out, modes, args.fit, args.label_ref, args.label_render):
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
