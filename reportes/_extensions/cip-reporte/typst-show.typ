// Pasa los campos del front matter a la función `cip-reporte` de typst-template.typ.
#show: doc => cip-reporte(
$if(title)$
  title: [$title$],
$endif$
$if(subtitle)$
  subtitle: [$subtitle$],
$endif$
$if(tipo)$
  tipo: [$tipo$],
$endif$
$if(by-author)$
  authors: (
$for(by-author)$
$if(it.name.literal)$
    ( name: [$it.name.literal$],
      affiliation: [$for(it.affiliations)$$it.name$$sep$, $endfor$] ),
$endif$
$endfor$
  ),
$endif$
$if(date)$
  date: [$date$],
$endif$
$if(lang)$
  lang: "$lang$",
$endif$
$if(abstract)$
  abstract: [$abstract$],
$endif$
$if(abstract-title)$
  abstract-title: [$abstract-title$],
$endif$
$if(ficha)$
  ficha: (
$for(ficha)$
    ([$it.etiqueta$], [$it.valor$]),
$endfor$
  ),
$endif$
$if(ia-declaracion)$
  ia-declaracion: [$ia-declaracion$],
$endif$
$if(pie)$
  pie: [$pie$],
$endif$
$if(borrador)$
  borrador: true,
$endif$
$if(mainfont)$
  font: ("$mainfont$",),
$endif$
$if(fontsize)$
  fontsize: $fontsize$,
$endif$
$if(section-numbering)$
  sectionnumbering: "$section-numbering$",
$endif$
$if(toc)$
  toc: true,
$endif$
  doc,
)
