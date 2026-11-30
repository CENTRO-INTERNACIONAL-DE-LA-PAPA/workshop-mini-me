# Reportes

Reportes de Digital & Data en Quarto + Typst, con un formato propio: `cip-reporte-typst`.

## Compilar

```bash
quarto render
```

Deja los PDF en `_output/`. Para uno solo: `quarto render taller-mini-me-2026/reporte_taller_mini_me.qmd`.

## Hacer un reporte nuevo

1. Crea una carpeta, por ejemplo `mi-evento-2027/`, y copia ahí `plantilla.qmd`.
2. Llena el front matter (`title`, `ficha`, `abstract`...) y reemplaza todo lo que está entre «comillas».
3. Agrega el archivo a `render:` en `_quarto.yml`.
4. Antes de publicar, quita `borrador: true` y busca `pendiente[` para no dejar nada por confirmar.

Fuera de esta carpeta, copia también `_extensions/` junto a tu `.qmd`: ahí vive el formato.

## Qué trae la plantilla

| Campo del front matter | Qué hace |
|---|---|
| `tipo` | Etiqueta azul arriba a la derecha («Reporte de evento», «Reporte técnico»...) |
| `ficha` | Datos de un vistazo debajo del título, en 3 columnas (`etiqueta` y `valor`) |
| `abstract` | Recuadro «Resumen» antes del cuerpo |
| `ia-declaracion` | Nota al final sobre el uso de IA generativa, como pide la política de CIP |
| `pie` | Texto del pie de página (por defecto, «Digital & Data · Centro Internacional de la Papa») |
| `borrador` | Marca de agua BORRADOR |
| `datos` | Libre: las cifras del reporte, para leerlas con `{{< meta datos.clave >}}` |

En un bloque ` ```{=typst} ` se pueden usar:

```typst
#cifras(("91 %", "usaría Mini-Me"), ("26", "respuestas"))     // tarjetas de cifras clave
#barras-proporcion(filas, categorias, colores)              // barras al 100 % para encuestas
#marcador-foto[Pie de foto]                                 // espacio para una foto que falta
#logro[...]  #alerta[...]  #nota[...]                       // cajas de color
#pendiente[dato que falta]                                  // marca visible para un borrador
```

## Variables e includes

Tres mecanismos de Quarto para no repetir texto
([variables](https://quarto.org/docs/authoring/variables.html),
[includes](https://quarto.org/docs/authoring/includes.html)):

| Qué | Dónde vive | Cómo se usa | Para qué |
|---|---|---|---|
| Variables de la carpeta | `_variables.yml` | `{{< var cip.unidad >}}` | Lo común a todos los reportes: nombre de la unidad, URLs, la frase base de la declaración de IA |
| Metadatos del reporte | El front matter del `.qmd` | `{{< meta datos.uso >}}` | Las cifras de un reporte, escritas una vez y leídas en el resumen, las tarjetas y el texto |
| Includes | `_comun/_*.qmd` | `{{< include /_comun/_materiales-mini-me.qmd >}}` | Bloques que se repiten entre reportes, como la lista de materiales de Mini-Me |

Probado con el formato Typst: los dos shortcodes funcionan en el front matter (título, `ficha`,
`abstract`, `ia-declaracion`), en el texto, en los links del texto, dentro de bloques
` ```{=typst} ` y dentro de un include.

Lo que no funciona:

- **Un `var` como URL de un link en el front matter**: `[texto]({{< var url.mini-me >}})` sale
  roto. En el front matter usa las entradas de `enlaces`, que guardan el link completo en
  markdown: `valor: "{{< var enlaces.mini-me >}}"`. En el texto sí sirve la forma con `url`.
- **Un include dentro de una lista o de otro bloque.** Va solo en su línea, entre líneas vacías.
  Si el archivo incluido es una lista, la lista que sigue se une con él.
- **Rutas relativas en un include**: se resuelven desde el reporte, no desde `_comun/`. Usa
  rutas que empiecen con `/`, que es esta carpeta.

Los archivos de `_comun/` empiezan con `_` para que `quarto render` no los compile solos.

## Colores y tipografía

La paleta está al inicio de `_extensions/cip-reporte/typst-template.typ` y es la misma, provisional,
de `manual/_brand.typ`. La tipografía es Segoe UI; en Linux cae a Liberation Sans y Typst avisa
`unknown font family: segoe ui`, un aviso que no afecta el PDF.

## Una cosa que rompe

Una tabla con leyenda (`: Leyenda`) necesita una etiqueta para que la leyenda salga en el PDF:
`: Leyenda {#tbl-nombre}`. Sin etiqueta, Quarto la descarta.
