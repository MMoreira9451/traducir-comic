---
name: traducir-comic
description: Traduce y rotula cómics, manga, webtoons e historietas en PDF a partir de enlaces, capturas, imágenes o PDF. Úsala para un capítulo o una serie, en modo normal (solo cómic traducido) o modo doblaje (cómic más guion por viñeta para actores de voz).
---

# Traducir cómics

## Elegir la entrega

Respeta la modalidad explícita y las instrucciones del turno. Si el usuario continúa una serie, mantén el modo, el glosario y el formato ya acordados, salvo que indique un cambio. El idioma de destino predeterminado es el español latino natural.

| Solicitud | Entrega por capítulo |
|---|---|
| Modo normal, «nomal», solo traducción, solo PDF o petición sin modalidad ni referencia al doblaje | Un PDF del cómic con el texto traducido en las viñetas. Omite etiquetas de reparto, indicaciones y guion. |
| Modo doblaje, guion para actores, ensayo o interpretación de voces | El PDF rotulado y un PDF de guion independiente. Lee [Doblaje](references/doblaje.md). |

Si pide explícitamente una sola cosa, como solo el guion, adapta la entrega. En ambos modos evita añadir ZIP, índice, archivos editables, originales, capturas o una subida a la nube salvo que se pidan. Una petición anterior de subir otra colección no autoriza futuras subidas.

## Preparar y traducir

1. Respeta el alcance. Un enlace a un episodio identifica ese episodio. Para «todos los capítulos», revisa el catálogo completo, su paginación y especiales, y contrasta los identificadores y títulos antes de contar. Conserva la numeración publicada. Señala los capítulos que no pudiste obtener.
2. Trabaja en un directorio temporal por proyecto. Para enlaces, abre la fuente y recoge las páginas accesibles en orden de lectura. En lectores con carga progresiva, comprueba la primera y la última viñeta, el número de imágenes y que todas estén cargadas. Excluye navegación, comentarios y publicidad de la plataforma. Conserva portadas, créditos, advertencias y notas del autor. Si necesitas acceso adicional, solicita el material o el acceso que falte.
3. Usa [Preparación y maquetación](references/maquetacion.md) para crear la ficha de cada capítulo con los scripts de esta skill. Lee visualmente las páginas en contexto. Comprueba el OCR contra el original, incluidos texto pequeño, signos, carteles, mensajes, susurros y efectos. Respeta la dirección de lectura y las viñetas sin texto.
4. Traduce tú cada intervención y registra su posición. Mantén una lista breve de personajes, pronombres, tratamientos, expresiones recurrentes y nombres propios. Conserva significado, intención, humor, intensidad, censura y cambios de registro. No inventes frases al completar silencios o textos ilegibles. Distingue los logos decorativos de los textos necesarios para entender la historia.
5. Compón el PDF con el arte original y las capas de rotulación. Aprovecha el espacio de cada globo y conserva sus bordes, colas y la expresión de los personajes. Si el texto no cabe, ajusta el salto de línea, el espacio o la traducción sin perder sentido. Para fondos difíciles usa cartelas legibles. Los scripts trabajan con documentos y fuentes locales, sin servicios externos de traducción.

## Revisar y entregar

- Revisa un mosaico de todas las páginas renderizadas y amplía las zonas dudosas. Busca restos de texto, recortes, superposiciones, letras demasiado pequeñas y páginas repetidas o invertidas. Corrige la ficha y vuelve a generar en una carpeta limpia.
- Verifica los PDF y sus páginas con `pdfinfo` y `pdftotext -layout`. En doblaje coteja números de viñeta, personajes e intervenciones con el cómic. En normal comprueba que se entrega exactamente un PDF por capítulo.
- Usa una carpeta por capítulo numerado para las series. Para un solo capítulo enlaza directamente sus PDF. Guarda únicamente los entregables en el destino elegido y conserva las versiones anteriores. Indica el modo, la cobertura real y cualquier limitación que afecte a la lectura. Si te piden subirlos, verifica el destino, el acceso y el resultado sin ampliar los permisos por tu cuenta.
