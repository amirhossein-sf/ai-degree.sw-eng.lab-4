// Shared Typst editorial typography, table, code, and wide-table rules — quarto-kit v0.1.0
// Expects `qk-accent` (default rgb("#7C2AE8")), `qk-neon`, `qk-tint`, `qk-border`, `qk-ink`
// to be defined by typst-meta.lua.

// Base editorial typography (harmonized with typst-template.typ)
#set text(
  font: ("Open Sans", "Noto Sans"),
  size: 10pt,
  fill: qk-ink,
)

#set par(
  justify: true,
  leading: 0.70em,
  spacing: 1.0em,
)

#set list(
  marker: text(fill: qk-neon, weight: "bold")[▪],
  indent: 0.8em,
  body-indent: 0.6em,
  spacing: 0.6em,
)

// Clean table pagination: breakable containers, atomic rows
#show figure.where(kind: table): set block(breakable: true)
#show figure.where(kind: "quarto-float-tbl"): set block(breakable: true)
#show table.cell: set block(breakable: false)

// Landscape wide-table state (for tables with >= 6 dense columns)
#let wide-table = state("wide-table", false)

// Editorial horizontal-rule tables
#set table(
  inset: (x: 8pt, y: 6pt),
  stroke: (_, y) => (
    top: if y == 0 { 1.2pt + qk-accent } else { 0.5pt + qk-border },
    bottom: 0.5pt + qk-border,
    left: none,
    right: none,
  ),
  fill: (_, y) => if y == 0 { qk-tint } else { none },
)

#show table: it => context {
  let is-wide = wide-table.get()
  set text(size: if is-wide { 7.2pt } else { 8.6pt }, hyphenate: false)
  set par(justify: false, leading: if is-wide { 0.44em } else { 0.50em })
  show raw: set text(size: if is-wide { 6.6pt } else { 7.8pt })
  it
}

#show table.cell.where(y: 0): it => context {
  let is-wide = wide-table.get()
  set text(
    font: ("Montserrat", "Open Sans"),
    size: if is-wide { 7.2pt } else { 8.4pt },
    weight: "semibold",
    fill: qk-accent,
  )
  show raw: set text(fill: qk-accent, weight: "semibold")
  it
}

// Styled blockquotes
#show quote.where(block: true): it => block(
  width: 100%,
  fill: qk-tint,
  stroke: (left: 3pt + qk-neon),
  radius: (right: 4pt),
  inset: (left: 14pt, right: 14pt, y: 9pt),
)[
  #set text(
    font: ("Noto Serif", "Libertinus Serif"),
    size: 9.8pt,
    style: "italic",
    fill: qk-ink,
  )
  #it.body
]

// Inline code pills (never touch newlines or code-block tokens)
#show raw.where(block: false): it => {
  if it.text == "\n" {
    linebreak()
  } else {
    box(
      fill: qk-tint,
      inset: (x: 3.5pt, y: 0pt),
      outset: (y: 2.5pt),
      radius: 2pt,
      text(font: ("Source Code Pro", "Noto Sans Mono"), size: 8.6pt, fill: qk-ink, it),
    )
  }
}

// Fallback styling when Pandoc Skylighting blocks are emitted
#show block.where(fill: rgb("#f1f3f5")): it => block(
  width: 100%,
  fill: qk-tint,
  stroke: (left: 2.5pt + qk-accent, rest: 0.5pt + qk-border),
  inset: (x: 10pt, y: 7pt),
  radius: 3pt,
  breakable: true,
  {
    set par(justify: false, leading: 0.55em)
    set text(font: ("Source Code Pro", "Noto Sans Mono"), size: 8.0pt, fill: qk-ink)
    show raw.where(block: false): x => if x.text == "\n" { linebreak() } else { x }
    it.body
  },
)

// Fenced source code blocks & execution outputs (native Typst idiomatic mode)
#show raw.where(block: true): set par(justify: false, leading: 0.55em)
#show raw.where(block: true): set text(font: ("Source Code Pro", "Noto Sans Mono"), size: 8.0pt, fill: qk-ink)
#show raw.where(block: true): set block(
  width: 100%,
  fill: qk-tint,
  stroke: (left: 2.5pt + qk-accent, rest: 0.5pt + qk-border),
  inset: (x: 10pt, y: 7pt),
  radius: 3pt,
  breakable: true,
)
#show raw.where(block: true): it => {
  show raw.where(block: false): x => x
  if it.lang == none {
    set block(
      fill: rgb("#FCFAFF"),
      stroke: (left: 2.5pt + qk-neon, rest: 0.5pt + qk-border),
    )
    it
  } else {
    it
  }
}

#show link: set text(fill: qk-accent)
#show cite: set text(fill: qk-accent)
