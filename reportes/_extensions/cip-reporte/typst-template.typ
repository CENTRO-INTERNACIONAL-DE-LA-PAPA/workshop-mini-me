// ---------------------------------------------------------------------------
// Plantilla de reportes de Digital & Data · International Potato Center (CIP).
// El diseño sigue a los Technical Reports de CGIAR: etiqueta de tipo arriba a la
// derecha, autores con afiliaciones en superíndice, columna INFO junto al
// Executive summary, cuerpo a una o dos columnas y aviso legal al final.
//
// PALETA PROVISIONAL, la misma de manual/_brand.typ y presentacion/estilo.scss.
// Cuando Comunicaciones entregue el manual de marca, cambiar los seis colores
// aquí y en esos dos archivos.
// ---------------------------------------------------------------------------

#let cip-azul   = rgb("#0B5A8A")  // títulos y acentos principales
#let cip-verde  = rgb("#5C9A3C")  // resultados, lo que funcionó
#let cip-tierra = rgb("#C4622D")  // alertas, pendientes
#let cip-gris   = rgb("#3F464C")  // texto corrido
#let cip-suave  = rgb("#EEF4F8")  // fondos de caja
#let cip-borde  = rgb("#CBD9E3")  // filetes y bordes

// Segoe UI en Windows; en Linux cae a Liberation Sans o DejaVu Sans.
#let cip-fuentes = ("Segoe UI", "Liberation Sans", "Arial", "DejaVu Sans")

// --- Elementos para usar dentro del reporte (en bloques ```{=typst}) ---------

// Caja con etiqueta de color a la izquierda.
#let caja(color, etiqueta, cuerpo) = block(
  width: 100%,
  breakable: false,
  fill: cip-suave,
  stroke: (left: 3pt + color),
  inset: (left: 10pt, rest: 8pt),
  radius: (right: 3pt),
  spacing: 12pt,
  [
    #text(fill: color, weight: "bold", size: 8pt, upper(etiqueta))
    #v(-4pt)
    #cuerpo
  ],
)

#let nota(cuerpo, titulo: "note") = caja(cip-azul, titulo, cuerpo)
#let logro(cuerpo, titulo: "what worked") = caja(cip-verde, titulo, cuerpo)
#let alerta(cuerpo, titulo: "watch out") = caja(cip-tierra, titulo, cuerpo)

// Marca visible para lo que falta confirmar en un borrador. Buscar y borrar antes de publicar.
#let pendiente(cuerpo) = box(
  fill: rgb("#FFF1D6"),
  inset: (x: 3pt, y: 1pt),
  outset: (y: 2pt),
  radius: 2pt,
  text(fill: cip-tierra, size: 0.9em, weight: "bold")[to be confirmed: #cuerpo],
)

// Fila de cifras clave. Uso: #cifras(("26", "participants"), ("91 %", "would use Mini-Me"))
#let cifras(..items) = {
  let lista = items.pos()
  block(
    width: 100%,
    breakable: false,
    spacing: 14pt,
    // Las celdas de una fila de grid comparten alto, así que las tarjetas quedan parejas.
    grid(
      columns: (1fr,) * lista.len(),
      column-gutter: 6pt,
      fill: cip-suave,
      inset: (x: 8pt, y: 8pt),
      ..lista.map(((valor, etiqueta)) => {
        set par(justify: false, leading: 0.5em)
        text(size: 17pt, weight: "bold", fill: cip-azul, valor)
        v(-6pt)
        text(size: 8pt, etiqueta)
      }),
    ),
  )
}

// Espacio reservado para una foto que aún no llega.
#let marcador-foto(pie, alto: 5.5cm) = block(
  width: 100%,
  height: alto,
  fill: cip-suave,
  stroke: (paint: cip-borde, thickness: 1pt, dash: "dashed"),
  radius: 3pt,
  align(center + horizon, text(size: 9pt, fill: cip-azul)[*Photo pending* \ #pie]),
)

// Figura a todo el ancho de la página, aunque el cuerpo vaya a dos columnas.
// Flota arriba (o abajo) de la página donde se llama. Para citarla en el texto, dale una
// etiqueta y escribe `@fig-foto`{=typst} en el markdown.
//   #figura-ancha(image("img/foto.jpg", width: 100%), [Pie de foto.], etiqueta: "fig-foto")
//   #figura-ancha(marcador-foto[Pie], [Pie de foto.], lugar: bottom)
#let figura-ancha(cuerpo, pie, lugar: top, etiqueta: none) = place(
  lugar,
  float: true,
  scope: "parent",
  clearance: 14pt,
  if etiqueta == none {
    figure(cuerpo, caption: pie, kind: image)
  } else {
    [#figure(cuerpo, caption: pie, kind: image)#label(etiqueta)]
  },
)

// Barras al 100 % (encuestas, Likert, Mentimeter). Cada fila suma 100.
//   filas:      (("Before · n = 21", (14, 57, 29)), ("After · n = 26", (23, 65, 12)))
//   categorias: ("Yes", "Maybe", "No")
//   colores:    (cip-verde, cip-azul, cip-tierra)
#let barras-proporcion(filas, categorias, colores, ancho-etiqueta: 3.4cm, alto: 18pt) = block(
  width: 100%,
  breakable: false,
  spacing: 12pt,
  {
    grid(
      columns: (ancho-etiqueta, 1fr),
      column-gutter: 8pt,
      row-gutter: 6pt,
      align: (right + horizon, left + horizon),
      ..filas
        .map(((etiqueta, valores)) => (
          {
            set par(justify: false, leading: 0.45em)
            text(size: 8.5pt, weight: "bold", etiqueta)
          },
          stack(
            dir: ltr,
            ..valores
              .zip(colores)
              .map(((v, c)) => box(
                width: v * 1%,
                height: alto,
                fill: c,
                align(center + horizon, if v >= 9 {
                  text(size: 8pt, fill: white, weight: "bold")[#v%]
                }),
              )),
          ),
        ))
        .flatten(),
    )
    v(2pt)
    pad(left: ancho-etiqueta + 8pt, {
      set text(size: 8pt)
      set par(justify: false)
      categorias
        .zip(colores)
        .map(((cat, c)) => box[#box(width: 8pt, height: 8pt, fill: c, baseline: 1pt) #cat])
        .join(h(10pt))
    })
  },
)

// Cierre (declaración de IA y aviso legal). La plantilla lo pone al pie de la última
// página. Un reporte con anexos a una columna lo pone antes, al final del cuerpo:
//   ```{=typst}
//   #cierre-aqui()
//   #set page(columns: 1)
//   ```
// Hace falta porque un `#set page` del cuerpo no alcanza al cierre de la plantilla, que
// entonces abriría una página nueva solo para él.
#let cip-cierre = state("cip-cierre", none)
#let cip-cierre-colocado = state("cip-cierre-colocado", false)
#let cierre-aqui(scope: "parent") = context {
  let bloque = cip-cierre.get()
  if bloque != none {
    place(bottom, float: true, scope: scope, clearance: 12pt, bloque)
    cip-cierre-colocado.update(true)
  }
}

// --- La plantilla ------------------------------------------------------------

#let cip-reporte(
  title: none,
  subtitle: none,
  tipo: none,
  authors: none,
  date: none,
  lang: "en",
  abstract: none,
  abstract-title: [Executive summary],
  ficha: none,
  keywords: none,
  columnas: 1,
  ia-declaracion: none,
  aviso: none,
  pie: [Digital & Data · International Potato Center],
  borrador: false,
  font: none,
  fontsize: 10pt,
  sectionnumbering: none,
  toc: false,
  doc,
) = {
  let fuentes = if font != none { font + cip-fuentes } else { cip-fuentes }

  set document(title: title) if title != none
  set text(lang: lang, font: fuentes, size: fontsize, fill: cip-gris)
  set par(justify: true, leading: 0.62em, spacing: 0.95em)

  set page(
    columns: columnas,
    header: context {
      if counter(page).get().first() > 1 {
        set text(size: 7.5pt, fill: cip-gris)
        grid(
          columns: (1fr, auto),
          align: (left + horizon, right + horizon),
          title,
          if tipo != none { text(weight: "bold", fill: cip-azul, upper(tipo)) },
        )
        v(-5pt)
        line(length: 100%, stroke: 0.5pt + cip-borde)
      }
    },
    footer: context {
      set text(size: 7.5pt, fill: cip-gris)
      line(length: 100%, stroke: 0.5pt + cip-borde)
      v(-5pt)
      grid(
        columns: (1fr, auto),
        pie,
        counter(page).display("1"),
      )
    },
    background: if borrador {
      rotate(-35deg, text(size: 110pt, weight: "bold", fill: cip-borde.transparentize(50%))[DRAFT])
    },
  )
  set columns(gutter: 16pt)

  // Títulos: el nivel 1 abre bloque con un filete de color, igual que el manual.
  set heading(numbering: sectionnumbering)
  let numero(it) = if it.numbering != none {
    counter(heading).display(it.numbering)
    h(0.45em)
  }
  show heading.where(level: 1): it => block(
    width: 100%,
    above: 1.4em,
    below: 0.8em,
    inset: (bottom: 4pt),
    stroke: (bottom: 1pt + cip-azul),
    sticky: true,
    {
      set par(justify: false)
      text(fill: cip-azul, weight: "bold", size: 12.5pt, { numero(it); it.body })
    },
  )
  show heading.where(level: 2): it => block(
    above: 1.2em,
    below: 0.65em,
    sticky: true,
    {
      set par(justify: false)
      text(fill: cip-azul, weight: "bold", size: 10.5pt, { numero(it); it.body })
    },
  )
  show heading.where(level: 3): it => block(
    above: 1em,
    below: 0.55em,
    sticky: true,
    text(fill: cip-gris, weight: "bold", size: fontsize, it.body),
  )

  show link: it => text(fill: cip-azul, it)

  set table(
    inset: (x: 5pt, y: 4pt),
    stroke: (x, y) => (
      top: if y <= 1 { 0.6pt + cip-borde } else { 0pt },
      bottom: 0.6pt + cip-borde,
    ),
  )
  show table.cell.where(y: 0): set text(weight: "bold", fill: cip-azul)
  show table: set text(size: 0.88em)
  show table: set par(justify: false)
  // Quarto mete las tablas con leyenda en una figura, que centra el contenido de las celdas.
  show figure.where(kind: "quarto-float-tbl"): set align(left)

  show figure.caption: set text(size: 8pt)
  show figure: set block(spacing: 1.3em)
  set list(indent: 0.4em)
  set enum(indent: 0.4em)

  // --- Primera página: flota sobre las columnas del cuerpo ---
  let afiliaciones = ()
  if authors != none {
    for a in authors {
      if a.affiliation != [] and a.affiliation not in afiliaciones { afiliaciones.push(a.affiliation) }
    }
  }
  let letra(af) = "abcdefghij".at(afiliaciones.position(x => x == af))

  let portada = {
    grid(
      columns: (1fr, auto),
      align: (left + horizon, right + horizon),
      image("cip-logo.png", height: 1.05cm),
      if tipo != none { text(fill: cip-azul, size: 9pt, weight: "bold", tracking: 0.6pt, upper(tipo)) },
    )
    v(0.7cm)
    {
      set par(justify: false, leading: 0.45em)
      if title != none { text(size: 21pt, weight: "bold", fill: cip-azul, title) }
      if subtitle != none {
        v(0.1em)
        text(size: 12.5pt, subtitle)
      }
    }
    if authors != none and authors != () {
      v(0.35em)
      text(size: 10pt, authors
        .map(a => if a.affiliation != [] { [#a.name#super(letra(a.affiliation))] } else { a.name })
        .join(", ", last: ", and "))
      if afiliaciones.len() > 0 {
        linebreak()
        text(size: 8pt, afiliaciones.enumerate().map(((i, af)) => [#super("abcdefghij".at(i)) #af]).join(h(1em)))
      }
    }
    v(0.4em)

    // Columna INFO (ficha + palabras clave) junto al resumen ejecutivo.
    let pares = if ficha != none { ficha } else { () }
    if date != none { pares = (([Date], date),) + pares }
    if keywords != none and keywords != () { pares.push(([Keywords], keywords.join(", "))) }
    let info = if pares.len() > 0 {
      block(width: 100%, fill: cip-suave, inset: 9pt, radius: 3pt, {
        text(size: 7.5pt, weight: "bold", fill: cip-azul, tracking: 0.5pt)[INFO]
        v(1pt)
        set par(justify: false, leading: 0.45em)
        for (etiqueta, valor) in pares {
          block(above: 7pt, below: 0pt, {
            text(size: 7pt, weight: "bold", fill: cip-azul, upper(etiqueta))
            linebreak()
            text(size: 8.5pt, valor)
          })
        }
      })
    }
    let resumen = if abstract != none {
      block(width: 100%, {
        text(size: 7.5pt, weight: "bold", fill: cip-verde, tracking: 0.5pt, upper(abstract-title))
        v(-3pt)
        set text(size: 9.5pt)
        abstract
      })
    }
    line(length: 100%, stroke: 0.6pt + cip-borde)
    v(2pt)
    if info != none and resumen != none {
      grid(columns: (4.6cm, 1fr), column-gutter: 14pt, info, resumen)
    } else if info != none { info } else if resumen != none { resumen }
    v(2pt)
    line(length: 100%, stroke: 0.6pt + cip-borde)
  }

  if columnas > 1 {
    place(top, float: true, scope: "parent", clearance: 14pt, block(width: 100%, portada))
  } else {
    portada
    v(6pt)
  }

  if toc {
    outline(title: [Contents], depth: 2, indent: 1.2em)
  }

  // El cierre se arma antes del cuerpo para que #cierre-aqui() pueda usarlo.
  let cierre = ()
  if ia-declaracion != none { cierre.push([*Use of generative AI.* #ia-declaracion]) }
  if aviso != none { cierre.push(aviso) }
  if cierre.len() > 0 {
    cip-cierre.update(block(
      width: 100%,
      breakable: false,
      stroke: (top: 0.6pt + cip-borde),
      inset: (top: 6pt),
      {
        set text(size: 7pt)
        set par(leading: 0.5em, spacing: 0.6em)
        cierre.join(parbreak())
      },
    ))
  }

  doc

  // Si el cuerpo no lo colocó con #cierre-aqui(), va al pie de la última página.
  context if not cip-cierre-colocado.final() {
    let bloque = cip-cierre.get()
    if bloque != none {
      place(bottom, float: true, scope: if columnas > 1 { "parent" } else { "column" }, clearance: 12pt, bloque)
    }
  }
}

