# Reports

Digital & Data reports in Quarto + Typst, with a custom format: `cip-reporte-typst`. The layout
follows CGIAR technical reports: report type at the top right, authors with superscript
affiliations, an INFO column next to the executive summary, a one- or two-column body and the
AI disclosure and disclaimer at the foot of the last page.

## Build

```bash
quarto render
```

PDFs go to `_output/`. For a single report:
`quarto render mini-me-workshop-2026/mini-me-workshop-report.qmd`.

## Word version

`_word/build_report.py` lays a report out in the Word template for technical reports of the
CGIAR Accelerator on Digital Transformation ("Draft template for technical reports V1"). The
template is not in this repository: pass the path to your copy of the `.dotx`.

```bash
python3 _word/build_report.py mini-me-2026/mini-me-report.qmd /path/to/template.dotx
```

The `.docx` goes to `_output/<report folder>/`. The script needs PyYAML and Pillow, and it is
tied to that version of the template (its headers, footers and styles).

| Report | Formats |
|---|---|
| `mini-me-workshop-2026/` | PDF (Quarto) and Word |
| `ask-the-data-2026/` | Word only |
| `mini-me-2026/` | Word only |

The script reads the same front matter as the PDF format, the `var`, `meta` and `include`
shortcodes, headings, paragraphs, lists, pipe tables with a labeled caption, and the
` ```{=typst} ` blocks of the workshop report. The Word-only reports use plain Markdown instead:

```markdown
![Caption.](img/figure.png){#fig-name .wide}          <!-- .wide: across both columns; .frame: thin border -->
: Caption {#tbl-name widths="20,50,30"}               <!-- optional column widths, in % -->
See @fig-name and @tbl-name.
```

A table with a caption takes the full width; text before and after it flows in two columns.
The closing block is the AI disclosure followed by the template's own notice, not the
`disclaimer` variable. The figures of the Word-only reports are built by `fig_*.py` next to
each report (they need matplotlib; `fig_comparison.py` needs Pillow and reads screenshots kept
elsewhere in this repository). After building, open the file in Word or render it with
LibreOffice to check the page breaks.

## Start a new report

1. Create a folder, for example `my-event-2027/`, and copy `template.qmd` into it.
2. Fill in the front matter (`title`, `author`, `info`, `abstract`...) and replace everything in
   «guillemets».
3. Add the file to `render:` in `_quarto.yml`.
4. Before release, remove `draft: true` and search for `pendiente[` so nothing is left to confirm.

Outside this folder, also copy `_extensions/` next to your `.qmd`: it holds the format.

## Front matter fields

| Field | What it does |
|---|---|
| `report-type` | Label at the top right and in the page header («Technical report», «Workshop report»...) |
| `author` | Names with `affiliations`; affiliations become superscript letters |
| `info` | INFO column next to the summary (`label` and `value`); `date` and `keywords` are added automatically |
| `abstract` | Executive summary; `summary-title` changes its heading |
| `body-columns` | `1` or `2` columns for the body |
| `ai-disclosure` | Generative-AI disclosure at the end, as required by CIP policy |
| `disclaimer` | Closing notice (peer review, license, funders) |
| `footer` | Footer text |
| `draft` | DRAFT watermark |
| `data` | Free-form: the report's numbers, read with `{{< meta data.key >}}` |

In a ` ```{=typst} ` block you can use:

```typst
#cifras(("91%", "would use Mini-Me"), ("26", "answers"))        // key-number cards
#barras-proporcion(rows, categories, colors)                   // 100% bars for surveys
#figura-ancha(image("img/photo.jpg", width: 100%), [Caption.])  // figure across both columns
#marcador-foto[Caption]                                         // placeholder for a missing photo
#logro[...]  #alerta[...]  #nota[...]                           // colored boxes
#pendiente[missing data]                                        // visible flag for drafts
#cierre-aqui()                                                  // place the AI disclosure and disclaimer here
```

## Annexes in one column

A two-column report can switch to one column for its annexes. Put this block right before the
first annex:

```typst
#cierre-aqui()
#set page(columns: 1)
```

`#cierre-aqui()` places the AI disclosure and disclaimer at the foot of the last body page. It is
needed because a `#set page` in the body does not reach the template's own closing block, which
would otherwise open a blank page of its own. Mark annex headings with `{.unnumbered}`.

## Variables and includes

Three Quarto features keep text from being repeated
([variables](https://quarto.org/docs/authoring/variables.html),
[includes](https://quarto.org/docs/authoring/includes.html)):

| What | Where it lives | How to use it | What for |
|---|---|---|---|
| Folder variables | `_variables.yml` | `{{< var cip.unit >}}` | What every report shares: unit name, URLs, the AI disclosure opening, the disclaimer |
| Report metadata | The `.qmd` front matter | `{{< meta data.would-use >}}` | A report's numbers, written once and read in the summary, the cards, the charts and the text |
| Includes | `_shared/_*.qmd` | `{{< include /_shared/_mini-me-resources.qmd >}}` | Blocks repeated across reports, such as the list of Mini-Me resources |

Tested with the Typst format: both shortcodes work in the front matter (title, `info`,
`abstract`, `ai-disclosure`), in the body, in body links, inside ` ```{=typst} ` blocks and
inside an include.

What does not work:

- **A `var` as a link URL in the front matter**: `[text]({{< var url.mini-me >}})` comes out
  broken. In the front matter use the `links` entries, which hold the whole markdown link:
  `value: "{{< var links.mini-me >}}"`. In the body the `url` form works.
- **An include inside a list or another block.** It goes alone on its line, between blank lines.
  If the included file is a list, the list that follows merges with it.
- **Relative paths in an include** resolve from the report, not from `_shared/`. Use paths that
  start with `/`, which is this folder.

Files in `_shared/` start with `_` so that `quarto render` does not build them on their own.

## Colors and fonts

The palette is at the top of `_extensions/cip-reporte/typst-template.typ` and is the same
provisional one as `manual/_brand.typ`. The font is Segoe UI; on Linux it falls back to
Liberation Sans and Typst warns `unknown font family: segoe ui`, which does not affect the PDF.

## One thing that breaks

A table caption (`: Caption`) needs a label to appear in the PDF: `: Caption {#tbl-name}`.
Without a label, Quarto drops it.
