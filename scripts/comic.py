#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab>=4.2,<5", "pillow>=10,<14"]
# ///
"""Prepara fichas y compone PDF de cómics rotulados y guiones."""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image
from globos import medir
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ASSETS = Path(__file__).resolve().parents[1] / "assets"
IMAGES = {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".tif", ".bmp"}
TYPES = {"dialogo": "", "pensamiento": "Voz interior", "narracion": "Narración",
         "efecto": "Efecto", "texto": "Texto en pantalla", "accion": "Acción"}
INK, PURPLE, MUTED, BLUE = "#271E3A", "#59386E", "#615970", "#175680"
REG, BOLD, ITALIC = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


def register():
    global REG, BOLD, ITALIC
    fonts.registerFont(TTFont("Comic", str(ASSETS / "PatrickHand-Regular.ttf")))
    if shutil.which("fc-match"):
        for key, style in [("REG", "Regular"), ("BOLD", "Bold"), ("ITALIC", "Italic")]:
            name = subprocess.check_output(["fc-match", "-f", "%{file}", f"Open Sans:style={style}"], text=True)
            if name.lower().endswith(".ttf"):
                fonts.registerFont(TTFont(key, name))
                globals()[key] = key


def natural(path):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", path.name.casefold())]


def size(path):
    with Image.open(path) as im:
        if getattr(im, "n_frames", 1) != 1:
            raise ValueError(f"Separa las páginas o fotogramas de {path.name} antes de continuar.")
        if im.getexif().get(274, 1) != 1:
            raise ValueError(f"Revisa la orientación EXIF de {path.name} antes de maquetar.")
        return im.size


def slices(paths):
    """Propone cortes en espacios monocromos. Solo lee las imágenes."""
    width = size(paths[0])[0]
    offset = 0
    blank_start = 0
    spans = []
    for path in paths:
        if size(path)[0] != width:
            raise ValueError("Las tiras deben tener el mismo ancho.")
        with Image.open(path) as im:
            pixels = im.load()
            for y in range(im.height):
                row = offset + y
                if all(pixels[x, y] == pixels[0, y] for x in range(1, width, max(1, width // 100))):
                    continue
                if row - blank_start >= max(12, width // 20):
                    spans.append((blank_start, row))
                blank_start = row + 1
            offset += im.height
    if offset - blank_start >= max(12, width // 20):
        spans.append((blank_start, offset))
    start = 0
    for a, b in spans + [(offset, offset)]:
        if a > start:
            yield [start, a]
        start = b
    if start == 0 or spans == [(0, offset)]:
        yield [0, offset]


def prepare(args):
    src, work = args.origen.resolve(), args.trabajo.resolve()
    if not src.exists():
        raise ValueError(f"No existe {src}")
    if work.exists() and (not work.is_dir() or any(work.iterdir())):
        raise ValueError("Usa un directorio de trabajo vacío.")
    work.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        files = sorted((p for p in src.iterdir() if p.is_file() and p.suffix.lower() in IMAGES), key=natural)
    elif src.suffix.lower() == ".pdf":
        subprocess.run(["pdftoppm", "-scale-to", "2400", "-png", str(src), str(work / "original")], check=True)
        files = sorted(work.glob("original-*.png"), key=natural)
    elif src.suffix.lower() in IMAGES:
        files = [src]
    else:
        raise ValueError("Se espera un PDF, una imagen o un directorio de imágenes.")
    if not files:
        raise ValueError("No se encontraron páginas.")
    refs = [os.path.relpath(p, work) for p in files]
    data = {"serie": args.serie, "numero": args.numero, "titulo": args.titulo,
            "autor": args.autor, "url": args.url, "idioma": "Español latino"}
    if args.tira:
        data["tiras"] = refs
        pages = [{"corte": bounds} for bounds in slices(files)]
    else:
        pages = [{"imagen": ref} for ref in refs]
    for p in pages:
        p.update({"tipo": "viñeta", "intervenciones": None})
    data["paginas"] = pages
    dest = work / "capitulo.json"
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{dest} · {len(files)} archivos de origen · {len(pages)} páginas propuestas")


def label(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Falta {field}.")
    return value.strip()


def clean(value):
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]', "", value).strip(" .¿¡")[:110].rstrip(" .")


def box(raw):
    if not isinstance(raw, list) or len(raw) != 4:
        raise ValueError("Cada caja necesita cuatro porcentajes.")
    x, y, r, b = map(float, raw)
    if not (0 <= x < r <= 100 and 0 <= y < b <= 100):
        raise ValueError(f"Caja fuera de la viñeta o invertida {raw}")
    return x, y, r, b


def chapter(src, mode, preview):
    data = json.loads(src.read_text(encoding="utf-8"))
    for field in ("serie", "titulo"):
        data[field] = label(data.get(field), field)
    num = str(data.get("numero", ""))
    if not re.fullmatch(r"\d+(?:[.-]\d+)?", num):
        raise ValueError("Se espera una numeración como 1, 0 o 3.5.")
    data["numero"] = num if not num.isdigit() else num.zfill(2)
    for field in ("autor", "url", "idioma"):
        data[field] = str(data.get(field) or "").strip()
    data["idioma"] = data["idioma"] or "Español latino"
    if data["url"] and (urlsplit(data["url"]).scheme not in ("http", "https") or not urlsplit(data["url"]).netloc):
        raise ValueError("Usa un enlace web al original o deja url vacío.")
    pages = data.get("paginas")
    if not isinstance(pages, list) or not pages:
        raise ValueError("Faltan las páginas del capítulo.")
    strips, total, width, end = [], 0, 0, 0
    for s in data.get("tiras", []):
        path = (src.parent / s).resolve()
        w, h = size(path)
        if width and w != width:
            raise ValueError("Anchos de tira distintos.")
        strips.append((str(path), total, h))
        total += h
        width = w
    order = 0
    for i, p in enumerate(pages, 1):
        try:
            if strips:
                start, stop = p["corte"]
                if "imagen" in p or not (end <= start < stop <= total):
                    raise ValueError(f"Corte inválido o superpuesto {p['corte']} de {total} px.")
                end = stop
                p["size"] = (width, stop-start)
                p["pieces"] = [(s, y-start, h) for s, y, h in strips if y < stop and start < y+h]
            else:
                if "corte" in p:
                    raise ValueError("Los cortes requieren tiras.")
                path = (src.parent / p["imagen"]).resolve()
                p["size"] = size(path)
                p["pieces"] = [(str(path), 0, p["size"][1])]
            kind = p.get("tipo", "viñeta")
            if kind not in ("viñeta", "portada", "aviso", "promoción", "créditos"):
                raise ValueError(f"Tipo de página desconocido {kind}")
            p["tipo"] = kind
            if kind == "viñeta":
                order += 1
            p["id"] = f"{order:02}" if kind == "viñeta" else {
                "portada": "Port.", "aviso": "Av.", "promoción": "P", "créditos": "Cr."}[kind]
            if preview:
                p["intervenciones"] = []
            cues = p.get("intervenciones")
            if not isinstance(cues, list):
                raise ValueError("Falta revisar intervenciones. Usa [] si no hay texto.")
            used = []
            for cue in cues:
                k = cue.setdefault("tipo", "dialogo")
                if k not in TYPES:
                    raise ValueError(f"Tipo de intervención desconocido {k}")
                for field in ("voz", "nota", "texto"):
                    cue[field] = str(cue.get(field) or "").strip()
                if k == "accion":
                    label(cue["nota"], "nota de acción")
                    if cue["texto"] or "caja" in cue:
                        raise ValueError("Las acciones solo llevan nota y voz opcional.")
                    continue
                if mode == "doblaje" and k in ("dialogo", "pensamiento"):
                    label(cue["voz"], "voz para el guion")
                label(cue["texto"], "texto traducido")
                rect = box(cue.get("caja"))
                cue["caja"] = list(rect)
                masks = cue.get("cubrir", [cue["caja"]])
                if not isinstance(masks, list):
                    raise ValueError("cubrir debe ser una lista de cajas.")
                for mask in masks:
                    box(mask)
                for key, default in (("fondo", "#FFFFFF"), ("tinta", "#120F16")):
                    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", cue.setdefault(key, default)):
                        raise ValueError(f"Color inválido en {key}.")
                if cue["tinta"].lower() == cue["fondo"].lower() and masks:
                    raise ValueError("Texto y fondo son del mismo color.")
                x, y, r, b = rect
                for u, v, a, z in used:
                    if min(r, a) > max(x, u) and min(b, z) > max(y, v):
                        raise ValueError(f"Se superponen las cajas de texto {rect} y {(u,v,a,z)}.")
                used.append(rect)
        except (KeyError, ValueError, TypeError) as e:
            raise ValueError(f"{src.name} · página {i} · {e}") from e
    return data


def line(c, x, y, text, font, pt, color=INK, maxw=None, align="left"):
    w = fonts.stringWidth(text, font, pt)
    if maxw and w > maxw:
        pt *= maxw / w
        if pt < 7:
            raise ValueError(f"Abrevia la cabecera o etiqueta «{text}».")
    c.setFont(font, pt)
    c.setFillColor(HexColor(color))
    {"left": c.drawString, "right": c.drawRightString, "center": c.drawCentredString}[align](x, y, text)


def wrap(text, font, pt, limit):
    lines = []
    for part in text.splitlines():
        current = ""
        for word in part.split():
            candidate = (current + " " + word).strip()
            if fonts.stringWidth(candidate, font, pt) > limit:
                if fonts.stringWidth(word, font, pt) > limit:
                    return []
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
    return lines


def lettering(c, cue, pos):
    x, y, w, h = pos
    text = cue["texto"]
    if cue.get("mayusculas", True):
        text = text.upper()
    font = cue.get("fuente", "Comic")
    if font not in ("Comic", "Sans"):
        raise ValueError("Usa Comic o Sans.")
    font = BOLD if font == "Sans" else font
    chars = getattr(fonts.getFont(font).face, "charToGlyph", None)
    if chars and any(ch not in "\n\r" and ord(ch) not in chars for ch in text):
        font = BOLD
        chars = getattr(fonts.getFont(font).face, "charToGlyph", None)
        if chars and any(ch not in "\n\r" and ord(ch) not in chars for ch in text):
            raise ValueError(f"Falta un glifo. Revisa la fuente de «{text}».")
    maxpt = min(80, float(cue.get("maximo", 36)))
    for half in range(int(maxpt * 2), 15, -1):
        pt = half / 2
        lines = wrap(text, font, pt, w - 5)
        leading = pt * (1.08 if font == "Comic" else 1.25)
        if lines and len(lines) * leading <= h - 3:
            break
    else:
        raise ValueError(f"El texto no cabe. Revisa la caja o abrevia «{text}».")
    if pt < 11:
        print(f"Revisar letra de {pt:g} pt · {text}")
    base = y + h / 2 + (len(lines)-1)*leading/2 - pt*.31
    for j, s in enumerate(lines):
        c.setFillColor(HexColor(cue["tinta"]))
        c.setStrokeColor(HexColor(cue["tinta"]))
        c.setLineWidth(pt * .019)
        c.setLineJoin(1)
        obj = c.beginText(x + (w - fonts.stringWidth(s, font, pt))/2, base - j*leading)
        obj.setFont(font, pt)
        obj.setTextRenderMode(2 if font == "Comic" else 0)
        obj.textOut(s)
        c.drawText(obj)


def start(path, data, pagesize):
    c = Canvas(str(path), pagesize=pagesize, pageCompression=1)
    c.setTitle(f"{data['serie']} · {data['numero']} · {data['titulo']} · {path.stem}")
    c.setAuthor(data["autor"])
    return c


def footer(c, d, y, w, page, text):
    credit = d["autor"] or d["serie"]
    if d["url"]:
        credit += "  ·  Original"
        c.linkURL(d["url"], (32, y-4, 32+min(w*.41, fonts.stringWidth(credit, REG, 9)), y+10), relative=0)
    line(c, 32, y, credit, REG, 9, BLUE, w*.41)
    line(c, w-32, y, f"{text}   ·   {page}", REG, 9, MUTED, w*.46, "right")


def comic(path, d, mode, preview):
    w, h = 660, 855
    c = start(path, d, (w, h))
    for index, p in enumerate(d["paginas"], 1):
        title = f"{d['serie']}   /   {d['numero']} · {d['titulo']}"
        heading = "VIÑETA " + p["id"] if p["tipo"] == "viñeta" else p["tipo"].upper()
        line(c, 30, h-30, title, BOLD, 12.5, INK, 455)
        line(c, w-30, h-30, heading, BOLD, 11, BLUE, 130, "right")
        iw, ih = p["size"]
        scale = min(600 / iw, 750 / ih)
        dx, dy = iw*scale, ih*scale
        left, top = (w-dx)/2, (h+dy)/2
        c.saveState()
        clip = c.beginPath()
        clip.rect(left, top-dy, dx, dy)
        c.clipPath(clip, stroke=0)
        for src, offset, height in p["pieces"]:
            c.drawImage(src, left, top-(offset+height)*scale, width=dx, height=height*scale, mask="auto")

        def position(values):
            x, y, r, b = box(values)
            return left+dx*x/100, top-dy*b/100, dx*(r-x)/100, dy*(b-y)/100

        visible = [r for r in p["intervenciones"] if r["tipo"] != "accion"]
        for cue in visible:
            if "cubrir" not in cue:
                try:
                    cue["cubrir"], cue["caja"] = medir(p, cue, index)
                except ValueError as e:
                    raise ValueError(f"Página {index} · {cue['texto'][:30]} · {e}") from e
            c.setFillColor(HexColor(cue["fondo"]))
            for rect in cue.get("cubrir", [cue["caja"]]):
                c.rect(*position(rect), fill=1, stroke=0)
        for cue in visible:
            try:
                lettering(c, cue, position(cue["caja"]))
            except ValueError as e:
                raise ValueError(f"Página {index} · {e}") from e
        c.restoreState()
        descriptor = d["idioma"]
        if preview:
            descriptor = "Revisión del original"
        elif mode == "doblaje":
            voices = list(dict.fromkeys(r["voz"] for r in p["intervenciones"] if r["voz"]))
            descriptor = " · ".join(voices) or descriptor + " · Doblaje"
        footer(c, d, 22, w, index, descriptor)
        c.showPage()
    c.save()


def script(path, d):
    w, h = A4
    c = start(path, d, A4)
    page = 0
    palette = [("#523562", "#F2EAF8"), ("#135A87", "#E6F5FA"), ("#A83232", "#FFF0E8"),
               ("#146456", "#E2F5EB"), ("#88520C", "#FFF1D7")]
    voices = {}
    def begin():
        nonlocal page
        if page:
            c.showPage()
        page += 1
        line(c, 32, h-41, f"{d['serie']}   /   {d['numero']}", BOLD, 11, INK, 330)
        line(c, w-32, h-41, "GUION DE DOBLAJE", BOLD, 10, BLUE, align="right")
        c.setFillColor(HexColor(INK))
        c.rect(32, h-53, w-64, 2, fill=1, stroke=0)
        line(c, 32, h-81, d["titulo"], BOLD, 19, INK, w-64)
        c.setFillColor(HexColor("#F4F1F6"))
        c.rect(32, h-114, w-64, 21, fill=1, stroke=0)
        for x, text in [(36, "VIÑ."), (78, "PERSONAJE"), (185, "DIÁLOGO E INDICACIÓN DE VOZ")]:
            line(c, x, h-107, text, BOLD, 9)
        footer(c, d, 28, w, page, d["idioma"]+" · Indicaciones sugeridas")
        return h-118
    y = begin()
    for p in d["paginas"]:
        cues = p["intervenciones"]
        if not cues and p["tipo"] == "viñeta":
            cues = [{"tipo": "accion", "nota": "Sin diálogo.", "voz": "", "texto": ""}]
        for j, cue in enumerate(cues):
            kind = cue["tipo"]
            speaker = cue["voz"] or TYPES[kind] or "Voz"
            role = TYPES[kind] if kind != "accion" and speaker != TYPES[kind] else ""
            if j == 0 and p["tipo"] == "promoción":
                role = "Promoción del autor · Grabación opcional"
            note = " · ".join(filter(None, (role, cue["nota"])))
            speech = cue["texto"]
            if kind == "accion":
                note = "[" + note + "]"
            words = wrap(speech, BOLD, 12, w-220)
            notes = wrap(note, ITALIC, 10, w-220)
            if (speech and not words) or (note and not notes):
                raise ValueError(f"Revisa las palabras largas en {p['id']}.")
            row = max(34, 16*len(words)+14*len(notes)+15)
            if row > h-175:
                raise ValueError(f"Divide el parlamento de {p['id']} por pausas.")
            if y-row < 53:
                y = begin()
            line(c, 36, y-20, p["id"], BOLD, 10, MUTED)
            fg, bg = voices.setdefault(speaker, palette[len(voices) % len(palette)])
            c.setFillColor(HexColor(bg))
            c.roundRect(76, y-25, min(100, fonts.stringWidth(speaker, BOLD, 10)+10), 17, 3, stroke=0, fill=1)
            line(c, 81, y-20, speaker, BOLD, 10, fg, 90)
            for k, s in enumerate(words):
                line(c, 185, y-20-k*16, s, BOLD, 12)
            for k, s in enumerate(notes):
                line(c, 185, y-20-len(words)*16-k*14, s, ITALIC, 10, MUTED)
            y -= row
            c.setStrokeColor(HexColor("#DFDBE5"))
            c.setLineWidth(.6)
            c.line(32, y, w-32, y)
    c.showPage()
    c.save()


def generate(args):
    mode = "doblaje" if args.modo == "doblaje" else "normal"
    preview = args.accion == "revisar"
    register()
    out = args.salida.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("El destino ya tiene archivos. Usa una carpeta de salida nueva.")
    out.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "pdf"
        stage.mkdir()
        for src in args.fichas:
            d = chapter(src.resolve(), mode, preview)
            num = d["numero"]
            if num in seen:
                raise ValueError(f"Número duplicado {num}.")
            seen.add(num)
            dest = stage / (num + " - " + clean(d["titulo"]))
            dest.mkdir()
            comic(dest / (num + (" - Revisión.pdf" if preview else " - Cómic.pdf")), d, mode, preview)
            if mode == "doblaje" and not preview:
                script(dest / (num + " - Guion de doblaje.pdf"), d)
        if out.exists():
            out.rmdir()
        stage.rename(out)
    for path in sorted(out.glob("*/*.pdf")):
        print(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="accion", required=True)
    p = sub.add_parser("preparar", help="Crear una ficha sin traducir")
    p.add_argument("origen", type=Path)
    p.add_argument("trabajo", type=Path)
    p.add_argument("--tira", action="store_true")
    for key in ("serie", "titulo", "numero", "autor", "url"):
        p.add_argument("--"+key, default="1" if key == "numero" else "", required=key in ("serie","titulo"))
    for action in ("revisar", "generar"):
        p = sub.add_parser(action)
        p.add_argument("fichas", type=Path, nargs="+")
        p.add_argument("--salida", type=Path, required=True)
        p.set_defaults(modo="normal")
        if action == "generar":
            p.add_argument("--modo", choices=["normal", "nomal", "doblaje"], default="normal")
    args = parser.parse_args()
    if args.accion == "preparar":
        prepare(args)
    else:
        generate(args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as e:
        raise SystemExit(f"Error · {e}")
