# Preparar y maquetar cada capítulo

Ejecuta las órdenes desde la raíz de la skill. El script usa Python 3.10 o posterior y declara ReportLab y Pillow para `uv`. También funciona con `python3 scripts/comic.py` si ya están instalados. Para leer un PDF de entrada usa `pdftoppm` de Poppler. La tipografía de los globos es Patrick Hand, incluida en `assets` con su licencia. Si el sistema dispone de Open Sans, se usa para el guion.

## Obtener páginas

Guarda los originales en un área de trabajo separada de la entrega. Para un enlace de lectura usa la herramienta web o el navegador disponible. Comprueba autor, título, episodio y orden de las imágenes. Cuando el lector entregue fragmentos de altura fija, recupera las imágenes del capítulo en el orden del lector. Por ejemplo, en WEBTOON inspecciona los elementos `img._images` del visor y sus atributos `data-url`, `currentSrc` o `src` después de la carga. Comprueba que los archivos sean realmente imágenes. Un enlace directo a una imagen puede requerir la sesión del visor. Si falta acceso, usa las capturas o los archivos que facilite el usuario.

Para cada capítulo prepara un PDF, una sola imagen o una carpeta plana con imágenes ordenadas por nombre natural. Evita incluir miniaturas, capturas de control u otros capítulos. Desde la raíz de la skill, con `ORIGEN` apuntando a esas fuentes locales, crea una ficha y revisa los cortes en un directorio temporal.

```bash
TRABAJO="$(mktemp -d)"
uv run scripts/comic.py preparar "$ORIGEN" "$TRABAJO/01" --serie "Nombre de la serie" --numero 1 --titulo "Título traducido" --tira
uv run scripts/comic.py revisar "$TRABAJO/01/capitulo.json" --salida "$TRABAJO/vista"
```

- Añade `--autor` y `--url` con los datos que conozcas. Usa `--tira` para una tira larga o fragmentos verticales del mismo ancho. Omite esa opción para conservar las páginas de un PDF o una carpeta de viñetas ya separadas.
- En el modo vertical los cortes usan píxeles de la tira completa en una lista `[inicio, fin]`, con el final excluido. Se estiman por franjas de color uniforme. Ajusta a mano los cortes de escenas oscuras, degradados y portadas. Elimina solo márgenes y separadores vacíos. Si la imagen continúa sin un espacio, evita cortar texto o rostros. Una viñeta puede abarcar varios archivos.
- `revisar` crea una vista del original en PDF con los cortes elegidos. Genera miniaturas en el área temporal con `pdftoppm -scale-to 440 -png archivo.pdf prefijo`. Comprueba la secuencia completa contra el visor. Las portadas y avisos se marcan explícitamente en la ficha.

## Completar la ficha

El asistente interpreta y traduce. El script solo compone y valida. Edita `capitulo.json` en UTF-8. Mantén las rutas de los originales relativas a esa ficha. `serie`, `numero` y `titulo` identifican el capítulo. `idioma` es el rótulo de destino, por defecto «Español latino». Usa las mismas decisiones de vocabulario en toda la serie.

Cada objeto de `paginas` conserva su `imagen` o su `corte`. Pon `tipo` igual a `viñeta`, `portada`, `aviso`, `créditos` o `promoción`. Solo las viñetas incrementan el contador narrativo. Si una página impresa contiene varias viñetas, conserva el orden de las intervenciones de esa página. Sustituye cada `intervenciones` pendiente por una lista, incluso `[]` para páginas revisadas sin texto. Este ejemplo muestra una página tomada de una imagen individual.

```json
{
  "imagen": "../originales/003.png",
  "tipo": "viñeta",
  "intervenciones": [
    {
      "voz": "Luz",
      "texto": "¿Todavía estás ahí?",
      "caja": [6, 4, 48, 19],
      "nota": "Pregunta en voz baja."
    },
    {
      "tipo": "pensamiento",
      "voz": "Nico",
      "texto": "Que no me oiga…",
      "caja": [53, 68, 94, 86],
      "cubrir": [[56, 69, 93, 78], [59, 78, 87, 84]],
      "fondo": "#21314C",
      "tinta": "#FFFFFF"
    },
    {"tipo": "accion", "voz": "Nico", "nota": "Contiene el aliento."}
  ]
}
```

- Las coordenadas son porcentajes de **la imagen o el corte visible**, sin márgenes del PDF. Escribe `[izquierda, arriba, derecha, abajo]` de 0 a 100 desde la esquina superior izquierda. Se admiten decimales. Las cajas de los textos no deben superponerse.
- `caja` abarca las letras originales y el espacio útil para las nuevas. En fondos lisos el compositor busca letras aisladas para colocar coberturas en el PDF y ajusta el texto a la mayor zona rectangular libre. Indica el color exacto del fondo si difiere del blanco. Revisa todos los avisos. Una ilustración, letras conectadas con un borde y un fondo degradado pueden confundir la detección.
- Para control manual añade `cubrir` con una o más cajas que tapen todas las letras originales sin invadir el dibujo. En este caso `caja` solo controla el texto nuevo. Una lista vacía deja el arte sin coberturas y sirve para un espacio ya libre. Usa `fondo` y `tinta` hexadecimales de seis cifras. Mantén buen contraste.
- `tipo` de intervención admite `dialogo` por defecto, `pensamiento`, `narracion`, `texto`, `efecto` y `accion`. `voz` y `nota` son opcionales en normal. En doblaje identifica la voz de cada diálogo y pensamiento. Una acción solo lleva nota y voz opcional.
- Los globos usan mayúsculas. Para un mensaje sensible al uso de mayúsculas, un enlace o una marca, indica `"mayusculas": false`. Puedes limitar el tamaño en puntos con `maximo`, introducir saltos con `\n` o elegir `"fuente": "Sans"` para carteles. Si el texto no cabe o el alfabeto requiere otra fuente, corrige la ficha o adapta una copia temporal del compositor.

## Generar y verificar

Usa solo la orden que corresponda. Cada destino debe ser nuevo o estar vacío. Las órdenes aceptan varias fichas de la misma serie con números distintos. Para evitar sobrescribir un trabajo anterior, corrige en una salida nueva y copia únicamente los PDF finales al destino.

```bash
uv run scripts/comic.py generar "$TRABAJO/01/capitulo.json" --modo normal --salida "$TRABAJO/lectura"
uv run scripts/comic.py generar "$TRABAJO/01/capitulo.json" --modo doblaje --salida "$TRABAJO/ensayo"
```

El resultado se organiza como `01 - Título/01 - Cómic.pdf` y en doblaje se añade `01 - Guion de doblaje.pdf`. Revisa la salida renderizada con Poppler. La portada no cuenta como viñeta. En normal comprueba que el PDF no revele nombres de actores, notas internas ni rótulos de doblaje. En series extensas contrasta el inventario de carpetas contra el catálogo. El PDF de revisión, la ficha y las fuentes permanecen fuera de la entrega.
