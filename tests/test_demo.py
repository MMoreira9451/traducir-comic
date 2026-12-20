"""Comprueba los dos modos con cuatro viñetas de Airlock Bound."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FICHA = ROOT / "examples" / "capitulo.json"
ESCENA = json.loads(FICHA.read_text(encoding="utf-8"))
CAPITULO = Path("03 - El primer día · Parte 2 (fragmento)")
COMIC = CAPITULO / "03 - Cómic.pdf"
GUION = CAPITULO / "03 - Guion de doblaje.pdf"


def paginas(pdf):
    texto = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], encoding="utf-8")
    return [" ".join(p.split()) for p in texto.rstrip("\f").split("\f")]


class PruebasDeEscena(unittest.TestCase):
    def setUp(self):
        directorio = tempfile.TemporaryDirectory()
        self.addCleanup(directorio.cleanup)
        self.destino = Path(directorio.name) / "salida"

    def generar(self, modo):
        subprocess.run(
            ["uv", "run", ROOT / "scripts/comic.py", "generar", FICHA,
             "--modo", modo, "--salida", self.destino],
            check=True, stdout=subprocess.PIPE,
        )
        return {p.relative_to(self.destino) for p in self.destino.rglob("*") if p.is_file()}

    def comprobar_vinetas(self, doblaje):
        comic = paginas(self.destino / COMIC)
        self.assertEqual(len(comic), 4)
        for i, (pagina, ficha) in enumerate(zip(comic, ESCENA["paginas"], strict=True), 1):
            self.assertIn(f"VIÑETA {i:02}", pagina)
            self.assertIn("Studio High Sea", pagina)
            for cue in ficha["intervenciones"]:
                if doblaje:
                    self.assertIn(cue["voz"], pagina)
                else:
                    self.assertNotIn(cue["voz"], pagina)
                self.assertNotIn(cue["nota"], pagina)
                if "texto" in cue:
                    self.assertIn(cue["texto"].upper(), pagina)
        return comic

    def test_lectura_solo_incluye_el_comic(self):
        self.assertEqual(self.generar("normal"), {COMIC})
        lectura = self.comprobar_vinetas(doblaje=False)
        self.assertEqual(lectura, paginas(ROOT / "examples/comic.pdf"))

    def test_doblaje_respeta_voces_orden_y_pausas(self):
        self.assertEqual(self.generar("doblaje"), {COMIC, GUION})
        self.comprobar_vinetas(doblaje=True)
        guion, = paginas(self.destino / GUION)
        self.assertEqual([guion], paginas(ROOT / "examples/guion.pdf"))
        inicio = 0
        for i, ficha in enumerate(ESCENA["paginas"], 1):
            for cue in ficha["intervenciones"]:
                if cue.get("tipo") == "accion":
                    contenido = "[" + cue["nota"] + "]"
                else:
                    contenido = cue["texto"] + " " + cue["nota"]
                fila = f"{i:02} {cue['voz']} {contenido}"
                self.assertIn(fila, guion[inicio:])
                inicio = guion.index(fila, inicio) + len(fila)
