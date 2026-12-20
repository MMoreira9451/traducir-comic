"""Comprueba los dos modos de la escena Radio Órbita con uv y Poppler."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FICHA = ROOT / "examples" / "capitulo.json"
ESCENA = json.loads(FICHA.read_text(encoding="utf-8"))
INTERVENCIONES = ESCENA["paginas"][0]["intervenciones"]
CAPITULO = Path("01 - Una petición urgente")
COMIC = CAPITULO / "01 - Cómic.pdf"
GUION = CAPITULO / "01 - Guion de doblaje.pdf"


def leer(pdf):
    salida = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], encoding="utf-8")
    return " ".join(salida.split())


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

    def test_lectura_solo_incluye_el_comic(self):
        self.assertEqual(self.generar("normal"), {COMIC})
        lectura = leer(self.destino / COMIC)
        self.assertIn("VIÑETA 01", lectura)
        for cue in INTERVENCIONES:
            self.assertNotIn(cue["voz"], lectura)
            self.assertNotIn(cue["nota"], lectura)
            if "texto" in cue:
                self.assertIn(cue["texto"].upper(), lectura)
        self.assertEqual(lectura, leer(ROOT / "examples/comic.pdf"))

    def test_doblaje_respeta_voces_orden_y_pausas(self):
        self.assertEqual(self.generar("doblaje"), {COMIC, GUION})
        comic = leer(self.destino / COMIC)
        guion = leer(self.destino / GUION)
        self.assertEqual(guion, leer(ROOT / "examples/guion.pdf"))
        inicio = 0
        for cue in INTERVENCIONES:
            self.assertIn(cue["voz"], comic)
            self.assertNotIn(cue["nota"], comic)
            if "texto" in cue:
                self.assertIn(cue["texto"].upper(), comic)
                contenido = cue["texto"] + " " + cue["nota"]
            else:
                contenido = "[" + cue["nota"] + "]"
            fila = "01 " + cue["voz"] + " " + contenido
            self.assertIn(fila, guion[inicio:])
            inicio = guion.index(fila, inicio) + len(fila)
