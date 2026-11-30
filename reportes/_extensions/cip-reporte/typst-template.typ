// ---------------------------------------------------------------------------
// Plantilla de reportes de Digital & Data · Centro Internacional de la Papa.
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

#let nota(cuerpo) = caja(cip-azul, "nota", cuerpo)
#let logro(cuerpo) = caja(cip-verde, "lo que funcionó", cuerpo)
#let alerta(cuerpo) = caja(cip-tierra, "atención", cuerpo)

// Marca visible para lo que falta confirmar en un borrador. Buscar y borrar antes de publicar.
#let pendiente(cuerpo) = box(
  fill: rgb("#FFF1D6"),
  inset: (x: 3pt, y: 1pt),
  outset: (y: 2pt),
  radius: 2pt,
  text(fill: cip-tierra, size: 0.9em, weight: "bold")[por confirmar: #cuerpo],
)

// Fila de cifras clave. Uso: #cifras(("26", "participantes"), ("91 %", "usaría Mini-Me"))
#let cifras(..items) = {
  let lista = items.pos()
  block(
    width: 100%,
    breakable: false,
    spacing: 14pt,
    // Las celdas de una fila de grid comparten alto, así que las tarjetas quedan parejas.
    grid(
      columns: (1fr,) * lista.len(),
      column-gutter: 8pt,
      fill: cip-suave,
      inset: (x: 10pt, y: 9pt),
      ..lista.map(((valor, etiqueta)) => {
        set par(justify: false, leading: 0.5em)
        text(size: 20pt, weight: "bold", fill: cip-azul, valor)
        v(-6pt)
        text(size: 8.5pt, etiqueta)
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
  align(center + horizon, text(size: 9pt, fill: cip-azul)[*Foto pendiente* \ #pie]),
)

// Barras al 100 % (encuestas, Likert, Mentimeter). Cada fila suma 100.
//   filas:      (("Antes · n = 21", (14, 57, 29)), ("Después · n = 26", (23, 65, 12)))
//   categorias: ("Sí", "Tal vez", "No")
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
          text(size: 9pt, weight: "bold", etiqueta),
          stack(
            dir: ltr,
            ..valores
              .zip(colores)
              .map(((v, c)) => box(
                width: v * 1%,
                height: alto,
                fill: c,
                align(center + horizon, if v >= 8 {
                  text(size: 8.5pt, fill: white, weight: "bold")[#v %]
                }),
              )),
          ),
        ))
        .flatten(),
    )
    v(2pt)
    pad(left: ancho-etiqueta + 8pt, {
      set text(size: 8.5pt)
      categorias
        .zip(colores)
        .map(((cat, c)) => box[#box(width: 8pt, height: 8pt, fill: c, baseline: 1pt) #cat])
        .join(h(12pt))
    })
  },
)

// --- La plantilla ------------------------------------------------------------

#let cip-reporte(
  title: none,
  subtitle: none,
  tipo: none,
  authors: none,
  date: none,
  lang: "es",
  abstract: none,
  abstract-title: [En breve],
  ficha: none,
  ia-declaracion: none,
  pie: [Digital & Data · Centro Internacional de la Papa],
  borrador: false,
  font: none,
  fontsize: 10.5pt,
  sectionnumbering: none,
  toc: false,
  doc,
) = {
  let fuentes = if font != none { font + cip-fuentes } else { cip-fuentes }

  set document(title: title) if title != none
  set text(lang: lang, font: fuentes, size: fontsize, fill: cip-gris)
  set par(justify: true, leading: 0.68em, spacing: 1.05em)

  set page(
    header: context {
      if counter(page).get().first() > 1 {
        set text(size: 8pt, fill: cip-gris)
        grid(
          columns: (1fr, auto),
          align: (left + horizon, right + horizon),
          title, image("cip-logo.png", height: 0.55cm),
        )
        v(-4pt)
        line(length: 100%, stroke: 0.5pt + cip-borde)
      }
    },
    footer: context {
      set text(size: 8pt, fill: cip-gris)
      grid(
        columns: (1fr, auto),
        pie,
        counter(page).display("1 / 1", both: true),
      )
    },
    background: if borrador {
      rotate(-35deg, text(size: 90pt, weight: "bold", fill: cip-borde.transparentize(45%))[BORRADOR])
    },
  )

  // Títulos: el nivel 1 abre bloque con un filete de color, igual que el manual.
  set heading(numbering: sectionnumbering)
  let numero(it) = if it.numbering != none {
    counter(heading).display(it.numbering)
    h(0.45em)
  }
  show heading.where(level: 1): it => block(
    width: 100%,
    above: 1.5em,
    below: 0.9em,
    inset: (bottom: 5pt),
    stroke: (bottom: 1.2pt + cip-azul),
    text(fill: cip-azul, weight: "bold", size: 14pt, { numero(it); it.body }),
  )
  show heading.where(level: 2): it => block(
    above: 1.3em,
    below: 0.7em,
    text(fill: cip-azul, weight: "bold", size: 11.5pt, { numero(it); it.body }),
  )
  show heading.where(level: 3): it => block(
    above: 1.1em,
    below: 0.6em,
    text(fill: cip-gris, weight: "bold", size: fontsize, it.body),
  )

  show link: it => text(fill: cip-azul, it)

  set table(
    inset: (x: 6pt, y: 5pt),
    stroke: (x, y) => (
      top: if y <= 1 { 0.6pt + cip-borde } else { 0pt },
      bottom: 0.6pt + cip-borde,
    ),
  )
  show table.cell.where(y: 0): set text(weight: "bold", fill: cip-azul)
  show table: set text(size: 0.92em)
  show table: set par(justify: false)

  show figure.caption: set text(size: 8.5pt)
  show figure: set block(spacing: 1.4em)

  // --- Primera página ---
  grid(
    columns: (1fr, auto),
    align: (left + horizon, right + horizon),
    image("cip-logo.png", height: 1.1cm),
    if tipo != none {
      box(
        fill: cip-azul,
        inset: (x: 8pt, y: 4pt),
        radius: 2pt,
        text(fill: white, size: 8pt, weight: "bold", upper(tipo)),
      )
    },
  )
  v(1cm)
  {
    set par(justify: false, leading: 0.5em)
    if title != none { text(size: 22pt, weight: "bold", fill: cip-azul, title) }
    if subtitle != none {
      v(0.15em)
      text(size: 13pt, subtitle)
    }
  }
  v(0.5em)
  {
    set text(size: 9.5pt)
    let partes = ()
    if authors != none and authors != () {
      partes.push(authors.map(a => if a.affiliation != [] { [#a.name (#a.affiliation)] } else { a.name }).join(", "))
    }
    if date != none { partes.push(date) }
    partes.join([ #h(0.3em)·#h(0.3em) ])
  }
  v(0.2em)
  line(length: 100%, stroke: 0.6pt + cip-borde)

  if ficha != none {
    block(
      width: 100%,
      fill: cip-suave,
      inset: 10pt,
      radius: 3pt,
      spacing: 12pt,
      grid(
        columns: (1fr,) * calc.min(ficha.len(), 3),
        column-gutter: 12pt,
        row-gutter: 10pt,
        ..ficha.map(((etiqueta, valor)) => {
          set par(justify: false, leading: 0.55em)
          text(size: 7.5pt, weight: "bold", fill: cip-azul, upper(etiqueta))
          linebreak()
          text(size: 9pt, valor)
        }),
      ),
    )
  }

  if abstract != none {
    block(
      width: 100%,
      stroke: (left: 3pt + cip-verde),
      inset: (left: 10pt, y: 4pt),
      spacing: 14pt,
      [
        #text(fill: cip-verde, weight: "bold", size: 8pt, upper(abstract-title))
        #v(-4pt)
        #abstract
      ],
    )
  }

  if toc {
    outline(title: [Contenido], depth: 2, indent: 1.2em)
  }

  doc

  if ia-declaracion != none {
    v(1.5em)
    block(
      width: 100%,
      breakable: false,
      stroke: (top: 0.6pt + cip-borde),
      inset: (top: 6pt),
      text(size: 8pt)[*Uso de inteligencia artificial.* #ia-declaracion],
    )
  }
}
