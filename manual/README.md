# Documentos del taller

Los PDF del taller, escritos en Quarto con motor **Typst**: la guía paso a paso, la agenda y la
propuesta del Reto Mini-Me.

## Compilar

```bash
quarto render
```

Compila los documentos en `_output/`: `guia_taller.pdf`, `guia_taller-en.pdf`, `agenda.pdf` y
`reto_mini_me.pdf`.
Para uno solo: `quarto render guia_taller.qmd`. Typst viene incluido con Quarto: no hay que
instalarlo aparte.

Para revisar el diseño página por página sin abrir el PDF:

```bash
quarto typst compile guia_taller.typ paginas/p{p}.png --ppi 110
```

## Colores

Los seis colores de la marca están al principio de `_brand.typ` y **son provisionales**:
son marcadores de posición elegidos para que el documento se vea coherente, no los códigos
oficiales de CIP. Antes de imprimir hay que pedirle el manual de marca a Comunicaciones y
reemplazarlos. Todo el documento sale de ahí, así que es un cambio de seis líneas.

## Estructura

| Archivo | Qué es |
|---|---|
| `guia_taller.qmd` | Guía del ejercicio para los asistentes: los siete pasos, las instrucciones 01 a 10 para copiar y pegar en Mini-Me y las capturas de la app. Sigue a `presentacion/taller.qmd` |
| `guia_taller-en.qmd` | La misma guía en inglés. Sigue a `presentacion/taller-en.qmd` |
| `img/taller/` | Capturas de Mini-Me que usa la guía: copias de las de `presentacion/img/taller/` |
| `agenda.qmd` | Agenda de una página del 24 de noviembre, con el QR del Mentimeter |
| `reto_mini_me.qmd` | Propuesta del Reto Mini-Me: preguntas por temática, cronograma, pitch, voto, pistas para facilitadores y hoja del reto |
| `img/qr-mentimeter-pre.svg`, `img/qr-mentimeter-post.svg` | QR de los Mentimeter pre (menti.com/al2sww8pf7ik) y post (menti.com/alhuo61h2cfn). Se regeneran con `qrencode -t SVG` |
| `_brand.typ` | Paleta, tipografía, estilos de título y tabla, y las cajas |

## Los cuatro elementos de diseño

En un bloque ` ```{=typst} `:

```typst
#prueba[ Una acción que el participante puede hacer ahora. ]
#ojo[ Algo que se rompe, o un resultado que engaña. ]
#nota[ El porqué de algo. ]
#prompt("nombre_del_subagente")[ El texto que se copia y se pega. ]
```

La guía define además `#instr("01", "Título")[ texto ]`, la tarjeta numerada de cada instrucción
(con `para: "Scribe"` lleva la etiqueta del Mini-Me que se elige con `@`), y
`#captura("img/taller/archivo.png", pie: [ texto ])`. Si cambia una instrucción, hay que cambiarla en
las dos guías y en `presentacion/taller.qmd` y `presentacion/taller-en.qmd`.

## Dos cosas que rompen la compilación

- **Los signos `<` y `>`** dentro de un bloque Typst se interpretan como etiquetas. Para
  marcadores de posición usar `«así»`.
- **La configuración del formato va en el front matter de cada `.qmd`**, no en
  `_quarto.yml`: al renderizar un archivo suelto, el `_quarto.yml` no se aplica.

## Tipografía

`Segoe UI` y `Cascadia Mono`, ambas de Windows. En Linux hay que cambiar `mainfont` y
`monofont` en el front matter por algo instalado, o Typst avisa y usa su tipografía por
defecto.
