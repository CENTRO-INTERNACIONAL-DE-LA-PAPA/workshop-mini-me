// Pasa los campos del front matter a la función `cip-reporte` de typst-template.typ.
#show: doc => cip-reporte(
$if(title)$
  title: [$title$],
$endif$
$if(subtitle)$
  subtitle: [$subtitle$],
$endif$
$if(report-type)$
  tipo: [$report-type$],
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
$if(summary-title)$
  abstract-title: [$summary-title$],
$endif$
$if(info)$
  ficha: (
$for(info)$
    ([$it.label$], [$it.value$]),
$endfor$
  ),
$endif$
$if(keywords)$
  keywords: ($for(keywords)$[$keywords$],$endfor$),
$endif$
$if(body-columns)$
  columnas: $body-columns$,
$endif$
$if(ai-disclosure)$
  ia-declaracion: [$ai-disclosure$],
$endif$
$if(disclaimer)$
  aviso: [$disclaimer$],
$endif$
$if(footer)$
  pie: [$footer$],
$endif$
$if(draft)$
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
