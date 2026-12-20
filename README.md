<p align="center">
  <img src="docs/media/portada.jpg" width="100%" alt="Traducir Cómic. Vega y su copiloto Miso transmiten desde el espacio.">
</p>

<p align="center">
  <strong>Una skill de Codex para traducir cómics al español y preparar guiones de doblaje.</strong>
</p>

<p align="center">
  <a href="#instalación">Instalación</a> &nbsp; ✦ &nbsp;
  <a href="#cómo-usarla">Cómo usarla</a> &nbsp; ✦ &nbsp;
  <a href="examples/comic.pdf">Leer el cómic</a> &nbsp; ✦ &nbsp;
  <a href="examples/guion.pdf">Abrir el guion</a>
</p>

## Una viñeta, dos voces

Vega intenta comunicarse con la Tierra. Miso, su copiloto, tiene una petición urgente.

<table>
  <thead>
    <tr>
      <th width="50%" align="center">Original en inglés</th>
      <th width="50%" align="center">Rotulación en español latino</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td width="50%"><a href="examples/original.jpg"><img src="examples/original.jpg" width="100%" alt="Vega pregunta “Mission control, do you read me?”. Miso responde “Loud and clear. Send tuna.”"></a></td>
      <td width="50%"><a href="examples/comic.pdf"><img src="docs/media/traducida.jpg" width="100%" alt="Vega pregunta “Control de misión, ¿me reciben?”. Miso responde “¡Fuerte y claro! Envíen atún.”"></a></td>
    </tr>
  </tbody>
</table>

**Modo normal** · Recibes un PDF por capítulo con la traducción dentro de los globos. Puedes leerlo sin marcas de reparto ni notas de actuación.

**Modo doblaje** · Recibes el cómic con las voces al pie de cada página y un guion aparte. El número de viñeta te ayuda a ubicar cada intervención. Las acciones van entre corchetes y las indicaciones de voz, en cursiva.

[![Fragmento del guion de Radio Órbita. Vega sonríe al hablar. Miso pulsa el botón rojo, hace una pausa y pide atún con voz de capitán.](docs/media/guion.png)](examples/guion.pdf)

<p align="center">
  <a href="examples/comic.pdf"><strong>Ver el cómic en PDF</strong></a> &nbsp; ✦ &nbsp;
  <a href="examples/guion.pdf"><strong>Ver el guion en PDF</strong></a> &nbsp; ✦ &nbsp;
  <a href="examples/capitulo.json">Explorar la ficha</a>
</p>

## Instalación

Necesitas **Codex**, **Git**, **Python 3.10 o posterior** y **uv**. Para importar y revisar PDF, instala las herramientas de **Poppler** (`pdftoppm`, `pdfinfo` y `pdftotext`). La primera vez que ejecutes el script, `uv` instalará Pillow y ReportLab.

Si ya tienes la skill instalada, pasa a [Cómo usarla](#cómo-usarla). Para instalarla en macOS o Linux, usa una cuenta con acceso al repositorio.

```bash
skills="${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/MMoreira9451/traducir-comic.git \
  "$skills/traducir-comic"
```

Abre una conversación nueva en Codex y escribe `$traducir-comic`.

## Cómo usarla

Adjunta imágenes, capturas o un PDF. También puedes pegar un enlace a un lector al que Codex tenga acceso. El idioma predeterminado es el español latino.

**Para leer un capítulo**

```text
$traducir-comic Traduce el capítulo adjunto en modo normal.
Entrégame solo el PDF.
```

**Para ensayar con el elenco**

```text
$traducir-comic Traduce este episodio en modo doblaje.
Conserva las pausas y distingue los pensamientos de los diálogos.
```

**Para organizar una serie**

```text
$traducir-comic Traduce todos los capítulos de este enlace
en modo doblaje. Usa una carpeta por capítulo y mantén los nombres
de los personajes en toda la serie.
```

Cuando pidas varios capítulos, la entrega sigue la numeración de la obra. Así queda la carpeta de la demostración en modo doblaje.

```text
01 - Una petición urgente/
├── 01 - Cómic.pdf
└── 01 - Guion de doblaje.pdf
```

## Prueba la escena de Radio Órbita

Codex lee la escena, traduce los diálogos y ubica los globos. El script de Python compone los PDF a partir de una ficha con la traducción ya escrita. Puedes probar esa parte sin abrir Codex.

Desde la raíz del repositorio, genera cada versión en una carpeta nueva o vacía.

```bash
ficha="examples/capitulo.json"
uv run scripts/comic.py generar "$ficha" --modo normal --salida lectura
uv run scripts/comic.py generar "$ficha" --modo doblaje --salida ensayo
```

<details>
<summary><strong>Cómo ajustar un globo o dirigir una voz</strong></summary>

Abre la [ficha de la escena](examples/capitulo.json). Edita `texto` para cambiar lo que se lee en la viñeta y lo que dice el personaje en el guion. Edita `nota` para dirigir la interpretación sin cambiar el diálogo.

- Las cuatro coordenadas de `caja` indican izquierda, arriba, derecha y abajo como porcentajes de la imagen. Usa `cubrir` para tapar las letras originales sin tocar el contorno del globo.
- Identifica al personaje en `voz`. Para una pausa o un gesto, añade una intervención de tipo `accion` con su indicación en `nota`.
- Vuelve a generar el capítulo en una carpeta nueva. Comprueba que los signos y las tildes se lean bien y que cada voz coincida con su viñeta.

Puedes ejecutar las pruebas de ambos modos con `python3 -m unittest discover -s tests -v`.

</details>

[Guía de maquetación](references/maquetacion.md) · [Dirección de voces](references/doblaje.md) · [Instrucciones de la skill](SKILL.md)

---

La portada y la viñeta de *Radio Órbita* son ilustraciones originales generadas con IA para esta demostración. Los PDF y sus vistas previas se crearon con la ficha de ejemplo. La rotulación usa **Patrick Hand**, incluida bajo la [licencia SIL Open Font License](assets/OFL.txt).
