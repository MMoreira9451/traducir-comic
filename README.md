<p align="center">
  <img src="docs/media/airlock-bound.jpg" width="100%" alt="Traducir Cómic. Un lobo blanco y Gale envuelto en llamas azules, en dos viñetas de Airlock Bound.">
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

## Cuatro viñetas, dos voces

El rey se burla de las precauciones de su acompañante. Antes de responder, el hombre de la máscara da una calada a su pipa. Así se traduce y se ensaya una escena de [*Airlock Bound*](https://www.webtoons.com/en/canvas/airlock-bound-the-public-domain-web-comic/the-first-day-part-2/viewer?title_no=739919&episode_no=5&readingLanguageCode=en), de **Studio High Sea**.

<table>
  <thead>
    <tr>
      <th width="50%" align="center">Original en inglés</th>
      <th width="50%" align="center">Rotulación en español latino</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td width="50%"><a href="docs/media/original.png"><img src="docs/media/original.png" width="100%" alt="El rey cuestiona al hombre de la máscara, que fuma en silencio antes de responder. Escena original en inglés."></a></td>
      <td width="50%"><a href="examples/comic.pdf"><img src="docs/media/traducida.png" width="100%" alt="El rey pregunta si teme que escapen y se venguen. El enmascarado responde que es imposible, pero más vale ser precavido."></a></td>
    </tr>
  </tbody>
</table>

**Modo normal** · Recibes un PDF por capítulo con la traducción dentro de los globos. Puedes leerlo sin marcas de reparto ni notas de actuación.

**Modo doblaje** · Recibes el cómic con las voces al pie de cada página y un guion aparte. El número de viñeta te ayuda a ubicar cada intervención. Las acciones van entre corchetes y las indicaciones de voz, en cursiva.

[![Guion de Airlock Bound. El rey habla con sorna. Se marca la pausa de la segunda viñeta y la respuesta seca del enmascarado.](docs/media/guion.png)](examples/guion.pdf)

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
03 - El primer día · Parte 2 (fragmento)/
├── 03 - Cómic.pdf
└── 03 - Guion de doblaje.pdf
```

## Prueba la escena de Airlock Bound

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

## Créditos del ejemplo

Las ilustraciones pertenecen a *Airlock Bound*, de **Studio High Sea**. El estudio indica en el [prólogo de WEBTOON](https://www.webtoons.com/en/canvas/airlock-bound-the-public-domain-web-comic/prologue/viewer?title_no=739919&episode_no=2&readingLanguageCode=en) que la obra es de dominio público y [acredita el dibujo a @lem00001 y el color a @stephengiannart](https://www.patreon.com/cw/StudioHighSea).

- **Portada** · Dos recortes de las páginas 1 y 4 del prólogo, con el título de la skill en [Bangers](https://fonts.google.com/specimen/Bangers).
- **Escena** · Las cuatro primeras viñetas de [*The First Day – Part 2*](https://www.webtoons.com/en/canvas/airlock-bound-the-public-domain-web-comic/the-first-day-part-2/viewer?title_no=739919&episode_no=5&readingLanguageCode=en). La traducción al español latino, la rotulación y las indicaciones para el elenco se prepararon para esta demostración.
- **Globos** · La fuente Patrick Hand se incluye bajo la [licencia SIL Open Font License](assets/OFL.txt).
