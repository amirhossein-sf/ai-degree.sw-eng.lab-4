// Estilos globales de página y tablas (Typst) — Plantilla Grupo L (GrIA, Ingeniería del Software)
// Incluido en include-before-body para prevalecer sobre los valores por defecto de orange-book.

// Metadatos del encabezado institucional (actualizar en cada nueva práctica)
#let doc-practice = "Análisis de Requisitos — TFEA (Práctica 3)"
#let doc-course   = "Ingeniería del Software"
#let doc-filename = "Grupo_L_Memoria_Practica_3_V1.0.pdf"
#let doc-date     = "2026-12-09"

#set par(leading: 0.70em)

#set page(
  paper: "a4",
  margin: (top: 2.3cm, bottom: 2.2cm, left: 2.0cm, right: 2.0cm),
  header: context {
    let pnum = counter(page).get().first()
    let pl = state("part-location", none).at(here())
    let is-part-page = pl != none and pl.page() == pnum
    if pnum > 1 and not is-part-page {
      grid(
        columns: (1fr, auto),
        align: (left, right),
        column-gutter: 8pt,
        text(size: 8pt, fill: luma(80))[#doc-practice · #doc-course],
        text(size: 8pt, fill: luma(80))[Doc: #doc-filename · #doc-date],
      )
      v(-4pt)
      line(length: 100%, stroke: 0.5pt + luma(180))
    }
  },
  footer: context {
    if counter(page).get().first() > 1 {
      line(length: 100%, stroke: 0.5pt + luma(180))
      v(4pt)
      grid(
        columns: (1fr, auto),
        align: (left, right),
        text(size: 8.5pt, fill: luma(90))[Grupo L],
        text(size: 8.5pt, fill: luma(90))[Página #counter(page).display("1 de 1", both: true)],
      )
    }
  },
)

// Mini-índice limpio en portadas de Parte (solo capítulos, sin desbordamiento)
#show outline.entry: set block(breakable: true)
#state("outline-small-depth-state", none).update(1)
#state("outline-small-width-state", none).update(13cm)

// Paginación limpia de tablas sin desbordar pie de página ni partir filas
#show figure.where(kind: table): set block(breakable: true)
#show figure.where(kind: "quarto-float-tbl"): set block(breakable: true)
#show table.cell: set block(breakable: false)

// Estado para tablas anchas en orientación horizontal (A4 landscape)
#let wide-table = state("wide-table", false)

// Estética corporativa unificada para todas las tablas (paleta #1B365D)
#set table(
  inset: (x: 5pt, y: 4pt),
  stroke: (x: none, y: 0.4pt + rgb("#D6DFE8")),
  fill: (_, y) => if y == 0 {
    rgb("#1B365D")
  } else if calc.odd(y) {
    white
  } else {
    rgb("#F4F7FA")
  },
)

#show table: it => context {
  let is-wide = wide-table.get()
  set text(size: if is-wide { 7.0pt } else { 8.2pt }, hyphenate: false)
  set par(justify: false, leading: if is-wide { 0.42em } else { 0.48em })
  show raw: set text(size: if is-wide { 6.5pt } else { 7.5pt })
  it
}

#show table.cell.where(y: 0): it => context {
  let is-wide = wide-table.get()
  set text(fill: white, weight: "bold", size: if is-wide { 7.0pt } else { 8.0pt })
  show raw: set text(fill: white, weight: "bold")
  it
}
