// ============================================================================
// quarto-kit — Modern Neon-Violet Editorial Typst Template (v0.1.0)
// Domain-agnostic editorial layout preserving the visual design system:
//   - Optional Page 1 full-bleed dark editorial cover
//   - Optional Page 2 light visual prologue spread (when image or quote is set)
//   - Clean A4 editorial body with vertical-bar H1s, editorial tables,
//     styled code/output blocks, landscape wide tables, and boxed page badges
// ============================================================================

#let void-bg      = rgb("#0C0517")  // Dark obsidian-violet cover canvas
#let deep-plum    = rgb("#180A2E")  // Elevated cover metadata card
#let neon-violet  = rgb("#B535FF")  // Electric neon violet primary accent
#let electric-mag = rgb("#DF6BFF")  // Luminous violet-magenta highlight
#let royal-violet = rgb("#7C2AE8")  // High-contrast violet for light pages
#let soft-tint    = rgb("#F8F4FF")  // Airy lavender-white canvas & accents
#let pale-violet  = rgb("#E7D5FF")  // Subtle lavender dividers & borders
#let ink-dark     = rgb("#171024")  // Primary dark violet-charcoal text
#let ink-muted    = rgb("#5E5470")  // Muted metadata text

// Landscape wide-table state (used by fenced raw Typst blocks around wide tables)
#let wide-table = state("wide-table", false)

#let article(
  title: none,
  subtitle: none,
  authors: none,
  keywords: (),
  date: none,
  abstract-title: none,
  abstract: none,
  thanks: none,
  cols: 1,
  lang: "en",
  region: "US",
  font: ("Open Sans", "Noto Sans"),
  fontsize: 10pt,
  title-size: 32pt,
  subtitle-size: 13.5pt,
  heading-family: ("Montserrat", "Open Sans"),
  heading-weight: "bold",
  heading-style: "normal",
  heading-color: ink-dark,
  heading-line-height: 1.15em,
  mathfont: none,
  codefont: ("Source Code Pro", "Noto Sans Mono"),
  linestretch: 1,
  sectionnumbering: none,
  linkcolor: none,
  citecolor: none,
  filecolor: none,
  toc: false,
  toc_title: none,
  toc_depth: none,
  toc_indent: 1.5em,
  lof: false,
  lof-title: none,
  lot: false,
  lot-title: none,
  // Generic editorial presentation metadata
  cover: true,
  masthead-primary: none,
  masthead-secondary: none,
  badge: none,
  tag: none,
  kicker: none,
  cover-fields: (),
  cover-note-label: none,
  cover-note: none,
  prologue-label: [Visual Prologue],
  cover-image: none,
  opening-quote: none,
  header-left: none,
  header-right: none,
  footer-left: none,
  doc,
) = {
  // PDF Metadata
  set document(title: title, keywords: keywords)
  set document(
    author: authors.map(a => content-to-string(a.name)).join(", ", last: " & "),
  ) if authors != none and authors != ()

  let author-display = if authors != none and authors != () {
    authors.map(a => a.name).join(", ", last: " & ")
  } else {
    none
  }

  let effective-header-left = if header-left != none { header-left } else { title }
  let effective-header-right = if header-right != none {
    header-right
  } else if badge != none and masthead-primary != none {
    [#badge · #masthead-primary]
  } else if badge != none {
    badge
  } else if masthead-primary != none {
    masthead-primary
  } else {
    none
  }

  let effective-footer-left = if footer-left != none {
    footer-left
  } else if author-display != none and masthead-secondary != none {
    [#author-display · #masthead-secondary]
  } else if author-display != none {
    author-display
  } else if masthead-primary != none {
    masthead-primary
  } else {
    []
  }

  // Base typography
  set text(
    font: font,
    size: fontsize,
    fill: ink-dark,
    lang: lang,
    region: region,
  )

  // ==========================================================================
  // PAGE 1 — OPTIONAL DARK NEON-VIOLET EDITORIAL COVER
  // ==========================================================================
  if cover {
    let resolved-fields = if cover-fields != none and cover-fields.len() > 0 {
      cover-fields
    } else {
      let defaults = ()
      if author-display != none {
        defaults.push((label: [Author], value: author-display))
      }
      if date != none {
        defaults.push((label: [Date], value: date))
      }
      defaults
    }

    page(
      paper: "a4",
      margin: 0pt,
      fill: void-bg,
      numbering: none,
      header: none,
      footer: none,
      background: {
        // Left full-height neon-violet gradient spine
        place(
          top + left,
          rect(
            width: 11pt,
            height: 100%,
            fill: gradient.linear(
              electric-mag,
              neon-violet,
              royal-violet,
              rgb("#2B0A59"),
              angle: 90deg,
            ),
          ),
        )

        // Subtle atmospheric neon-violet glow in upper-right quadrant
        place(
          top + right,
          dx: 4.5cm,
          dy: -3.5cm,
          circle(
            radius: 10cm,
            fill: gradient.radial(
              rgb("#B535FF26"),
              rgb("#7C2AE810"),
              rgb("#0C051700"),
            ),
          ),
        )

        // Architectural editorial grid accent lines (top-right)
        place(
          top + right,
          dx: -2.2cm,
          dy: 3.8cm,
          rect(
            width: 4.2cm,
            height: 4.2cm,
            stroke: (
              top: 0.75pt + rgb("#3C1C70"),
              right: 0.75pt + rgb("#3C1C70"),
              left: none,
              bottom: none,
            ),
          ),
        )
        place(
          top + right,
          dx: -2.2cm,
          dy: 3.8cm,
          rect(
            width: 1.4cm,
            height: 2.2pt,
            fill: neon-violet,
          ),
        )

        // Subtle bottom-right glow
        place(
          bottom + right,
          dx: 3cm,
          dy: 3cm,
          circle(
            radius: 7cm,
            fill: gradient.radial(
              rgb("#7C2AE81C"),
              rgb("#0C051700"),
            ),
          ),
        )
      },
    )[
      #pad(left: 2.6cm, right: 2.2cm, top: 2.1cm, bottom: 2.2cm)[
        // --- Top Masthead ---
        #if masthead-primary != none or masthead-secondary != none or badge != none or tag != none [
          #grid(
            columns: (1fr, auto),
            align: (left + horizon, right + horizon),
            [
              #if masthead-primary != none [
                #text(
                  font: heading-family,
                  size: 8.5pt,
                  weight: "bold",
                  tracking: 1.8pt,
                  fill: white,
                )[#upper[#masthead-primary]]
              ]
              #if masthead-primary != none and masthead-secondary != none [
                #h(6pt)
                #text(fill: neon-violet, weight: "bold")[·]
                #h(6pt)
              ]
              #if masthead-secondary != none [
                #text(
                  font: heading-family,
                  size: 8pt,
                  weight: "medium",
                  tracking: 1.4pt,
                  fill: rgb("#C6A8F5"),
                )[#upper[#masthead-secondary]]
              ]
            ],
            [
              #if badge != none [
                #box(
                  fill: neon-violet,
                  radius: 3pt,
                  inset: (x: 9pt, y: 4pt),
                )[
                  #text(
                    font: heading-family,
                    size: 8pt,
                    weight: "bold",
                    tracking: 1.2pt,
                    fill: void-bg,
                  )[#upper[#badge]]
                ]
              ]
              #if badge != none and tag != none [#h(8pt)]
              #if tag != none [
                #text(
                  font: codefont,
                  size: 8.5pt,
                  fill: rgb("#B99CE8"),
                )[#tag]
              ]
            ],
          )

          #v(10pt)
          #rect(
            width: 100%,
            height: 0.8pt,
            fill: gradient.linear(neon-violet, rgb("#3A1A6E"), rgb("#1E0D3D")),
          )
        ]

        #v(1fr)

        // --- Hero Title Block ---
        #if kicker != none [
          #text(
            font: heading-family,
            size: 8.5pt,
            weight: "semibold",
            tracking: 2.2pt,
            fill: electric-mag,
          )[#upper[#kicker]]
          #v(14pt)
        ]

        #if title != none [
          #par(leading: 0.52em, justify: false)[
            #text(
              font: heading-family,
              size: title-size,
              weight: "extrabold",
              fill: white,
            )[#title]
          ]
        ]

        #if subtitle != none [
          #v(12pt)
          #par(leading: 0.65em, justify: false)[
            #text(
              font: heading-family,
              size: subtitle-size,
              weight: "light",
              fill: rgb("#DFC7FF"),
            )[#subtitle]
          ]
        ]

        #v(22pt)
        #rect(
          width: 68pt,
          height: 3.2pt,
          radius: 1.6pt,
          fill: gradient.linear(electric-mag, neon-violet, royal-violet),
        )

        #v(1.25fr)

        // --- Bottom Elevated Editorial Metadata Card ---
        #if resolved-fields.len() > 0 or cover-note != none [
          #block(
            width: 100%,
            fill: deep-plum,
            stroke: (
              left: 3pt + neon-violet,
              top: 0.6pt + rgb("#351B61"),
              right: 0.6pt + rgb("#351B61"),
              bottom: 0.6pt + rgb("#351B61"),
            ),
            radius: (right: 5pt, left: 1pt),
            inset: (x: 20pt, y: 18pt),
          )[
            #let meta-label(lbl) = text(
              font: heading-family,
              size: 7pt,
              weight: "semibold",
              tracking: 1.6pt,
              fill: electric-mag,
            )[#upper[#lbl]]

            #let meta-value(val) = text(
              font: font,
              size: 10pt,
              weight: "medium",
              fill: rgb("#F6EEFF"),
            )[#val]

            #if resolved-fields.len() > 0 [
              #grid(
                columns: (1fr, 1fr),
                column-gutter: 20pt,
                row-gutter: 14pt,
                ..resolved-fields.map(f => [
                  #meta-label[#f.label] \
                  #v(3pt)
                  #meta-value[#f.value]
                ]),
              )
            ]

            #if cover-note != none [
              #if resolved-fields.len() > 0 [
                #v(12pt)
                #line(length: 100%, stroke: 0.5pt + rgb("#351B61"))
                #v(10pt)
              ]
              #if cover-note-label != none [
                #meta-label[#cover-note-label] \
                #v(3pt)
              ]
              #text(
                font: font,
                size: 9.8pt,
                fill: rgb("#E9D8FF"),
              )[#cover-note]
            ]
          ]
        ]
      ]
    ]
  }

  // ==========================================================================
  // PAGE 2 — OPTIONAL LIGHT EDITORIAL VISUAL PROLOGUE
  // Rendered only when cover-image or opening-quote is provided.
  // ==========================================================================
  let has-image = cover-image != none and cover-image != ""
  let has-quote = opening-quote != none

  if has-image or has-quote {
    page(
      paper: "a4",
      margin: 0pt,
      fill: soft-tint,
      numbering: none,
      header: none,
      footer: none,
      background: {
        // Top neon-violet gradient editorial bar
        place(
          top + left,
          rect(
            width: 100%,
            height: 5.5pt,
            fill: gradient.linear(royal-violet, neon-violet, electric-mag),
          ),
        )

        // Subtle right-hand architectural margin guide
        place(
          top + right,
          dx: -1.6cm,
          rect(
            width: 0.7pt,
            height: 100%,
            fill: pale-violet,
          ),
        )

        // Soft bottom-left decorative violet wash
        place(
          bottom + left,
          dx: -3.5cm,
          dy: 3.5cm,
          circle(
            radius: 7.5cm,
            fill: gradient.radial(
              rgb("#B535FF14"),
              rgb("#F8F4FF00"),
            ),
          ),
        )
      },
    )[
      #pad(left: 2.3cm, right: 2.3cm, top: 2.0cm, bottom: 2.0cm)[
        // --- Top Spread Header ---
        #grid(
          columns: (1fr, auto),
          align: (left + horizon, right + horizon),
          [
            #text(
              font: heading-family,
              size: 8pt,
              weight: "bold",
              tracking: 2pt,
              fill: royal-violet,
            )[#upper[#prologue-label]]
          ],
          [
            #if effective-header-right != none [
              #text(
                font: heading-family,
                size: 8pt,
                weight: "medium",
                tracking: 1.4pt,
                fill: ink-muted,
              )[#upper[#effective-header-right]]
            ]
          ],
        )
        #v(8pt)
        #line(length: 100%, stroke: 0.6pt + pale-violet)

        #v(1fr)

        #if has-image [
          #align(center)[
            #box(
              inset: 7pt,
              fill: white,
              stroke: 0.9pt + pale-violet,
              radius: 3pt,
            )[
              #image(cover-image, width: 100%)
            ]
            #v(0pt)
            #align(right)[
              #rect(
                width: 34%,
                height: 3pt,
                fill: gradient.linear(royal-violet, neon-violet, electric-mag),
              )
            ]
          ]
          #if has-quote [#v(1.4cm)]
        ]

        #if has-quote [
          #align(center)[
            #block(
              width: 86%,
              inset: (left: 18pt, right: 18pt, top: 12pt, bottom: 16pt),
              stroke: (left: 3pt + neon-violet),
              fill: white,
              radius: (right: 4pt),
            )[
              #align(left)[
                #text(
                  font: ("Noto Serif", "Libertinus Serif"),
                  size: 26pt,
                  weight: "bold",
                  fill: neon-violet,
                )[“]
                #v(-8pt)
                #par(leading: 0.7em, justify: false)[
                  #text(
                    font: ("Noto Serif", "Libertinus Serif"),
                    size: 14.5pt,
                    style: "italic",
                    fill: ink-dark,
                  )[#opening-quote]
                ]
              ]
            ]
          ]
        ]

        #v(1.15fr)

        // --- Minimal Footer Accent ---
        #align(center)[
          #rect(
            width: 42pt,
            height: 2.2pt,
            radius: 1.1pt,
            fill: gradient.linear(royal-violet, neon-violet),
          )
        ]
      ]
    ]
  }

  // ==========================================================================
  // BODY PAGES — MODERN EDITORIAL LAYOUT
  // ==========================================================================
  counter(page).update(1)

  set page(
    paper: "a4",
    fill: white,
    margin: (top: 2.5cm, bottom: 2.3cm, left: 2.3cm, right: 2.3cm),
    header-ascent: 28%,
    footer-descent: 32%,
    header: context {
      let show-header = cover or counter(page).get().first() > 1
      if show-header and (effective-header-left != none or effective-header-right != none) {
        set text(font: heading-family, size: 7.5pt)
        grid(
          columns: (1fr, auto),
          align: (left + bottom, right + bottom),
          column-gutter: 10pt,
          text(fill: ink-muted, weight: "medium", tracking: 0.8pt)[
            #if effective-header-left != none [#upper[#effective-header-left]]
          ],
          text(fill: royal-violet, weight: "bold", tracking: 1.2pt)[
            #if effective-header-right != none [#upper[#effective-header-right]]
          ],
        )
        v(4pt)
        line(length: 100%, stroke: 0.6pt + pale-violet)
      }
    },
    footer: context {
      line(length: 100%, stroke: 0.5pt + pale-violet)
      v(5pt)
      grid(
        columns: (1fr, auto),
        align: (left + horizon, right + horizon),
        text(font: font, size: 8pt, fill: ink-muted)[#effective-footer-left],
        box(
          fill: soft-tint,
          stroke: 0.6pt + pale-violet,
          radius: 3pt,
          inset: (x: 7pt, y: 2.5pt),
        )[
          #text(
            font: heading-family,
            size: 8pt,
            weight: "bold",
            fill: royal-violet,
          )[#counter(page).display("1")]
        ],
      )
    },
  )

  // Compact top title block when `cover: false`
  if not cover and title != none [
    #if kicker != none [
      #text(
        font: heading-family,
        size: 8pt,
        weight: "semibold",
        tracking: 1.8pt,
        fill: royal-violet,
      )[#upper[#kicker]]
      #v(4pt)
    ]
    #text(
      font: heading-family,
      size: 20pt,
      weight: "extrabold",
      fill: ink-dark,
    )[#title]
    #if subtitle != none [
      #v(4pt)
      #text(
        font: heading-family,
        size: 11pt,
        weight: "regular",
        fill: ink-muted,
      )[#subtitle]
    ]
    #if author-display != none or date != none [
      #v(6pt)
      #text(font: font, size: 9pt, fill: ink-muted)[
        #if author-display != none [#author-display]
        #if author-display != none and date != none [ · ]
        #if date != none [#date]
      ]
    ]
    #v(8pt)
    #rect(
      width: 52pt,
      height: 2.5pt,
      radius: 1.2pt,
      fill: gradient.linear(royal-violet, neon-violet),
    )
    #v(14pt)
  ]

  // Paragraph & list rhythm
  set par(
    justify: true,
    leading: 0.72em,
    spacing: 1.05em,
  )

  set list(
    marker: text(fill: neon-violet, weight: "bold")[▪],
    indent: 0.8em,
    body-indent: 0.6em,
    spacing: 0.65em,
  )

  set enum(
    indent: 0.8em,
    body-indent: 0.6em,
    spacing: 0.65em,
  )

  // Headings
  set heading(numbering: sectionnumbering)

  show heading.where(level: 1): it => {
    v(1.5em, weak: true)
    block(breakable: false)[
      #grid(
        columns: (auto, 1fr),
        column-gutter: 9pt,
        align: (left + horizon, left + horizon),
        rect(width: 3.2pt, height: 14pt, radius: 1.5pt, fill: neon-violet),
        text(
          font: heading-family,
          size: 14pt,
          weight: "bold",
          fill: ink-dark,
        )[#if it.numbering != none [#counter(heading).display(it.numbering) ]#it.body],
      )
      #v(5pt)
      #line(length: 100%, stroke: 0.6pt + pale-violet)
    ]
    v(0.55em, weak: true)
  }

  show heading.where(level: 2): it => {
    v(1.2em, weak: true)
    block(breakable: false)[
      #text(
        font: heading-family,
        size: 11.2pt,
        weight: "semibold",
        fill: royal-violet,
      )[#if it.numbering != none [#counter(heading).display(it.numbering) ]#it.body]
    ]
    v(0.45em, weak: true)
  }

  show heading.where(level: 3): it => {
    v(0.95em, weak: true)
    block(breakable: false)[
      #text(
        font: heading-family,
        size: 10.2pt,
        weight: "semibold",
        fill: ink-dark,
      )[#if it.numbering != none [#counter(heading).display(it.numbering) ]#it.body]
    ]
    v(0.35em, weak: true)
  }

  // Blockquotes
  show quote.where(block: true): it => {
    v(0.5em, weak: true)
    block(
      width: 100%,
      fill: soft-tint,
      stroke: (left: 3pt + neon-violet),
      radius: (right: 4pt),
      inset: (left: 14pt, right: 14pt, y: 10pt),
    )[
      #set text(
        font: ("Noto Serif", "Libertinus Serif"),
        size: 10pt,
        style: "italic",
        fill: ink-dark,
      )
      #it.body
    ]
    v(0.5em, weak: true)
  }

  // Tables: breakable containers, atomic rows, editorial horizontal rules
  show figure.where(kind: table): set block(breakable: true)
  show figure.where(kind: "quarto-float-tbl"): set block(breakable: true)
  show table.cell: set block(breakable: false)

  set table(
    stroke: (_, y) => (
      top: if y == 0 { 1.2pt + royal-violet } else { 0.5pt + pale-violet },
      bottom: 0.5pt + pale-violet,
      left: none,
      right: none,
    ),
    inset: (x: 9pt, y: 6.5pt),
    fill: (_, y) => if y == 0 { soft-tint } else { none },
  )

  show table: it => context {
    let is-wide = wide-table.get()
    set text(size: if is-wide { 7.4pt } else { 8.8pt }, hyphenate: false)
    set par(justify: false, leading: if is-wide { 0.44em } else { 0.52em })
    show raw: set text(size: if is-wide { 6.8pt } else { 8.0pt })
    it
  }

  show table.cell.where(y: 0): it => context {
    let is-wide = wide-table.get()
    set text(
      font: heading-family,
      size: if is-wide { 7.4pt } else { 8.6pt },
      weight: "semibold",
      fill: royal-violet,
    )
    it
  }

  // Links & citations
  show link: set text(fill: royal-violet)
  show cite: set text(fill: royal-violet)

  // Inline code pills (never touch newlines or code-block tokens)
  show raw.where(block: false): it => {
    if it.text == "\n" {
      linebreak()
    } else {
      box(
        fill: soft-tint,
        inset: (x: 3.5pt, y: 0pt),
        outset: (y: 2.5pt),
        radius: 2pt,
        text(font: codefont, size: 8.8pt, fill: ink-dark, it),
      )
    }
  }

  // Fallback styling when Pandoc Skylighting blocks are emitted
  show block.where(fill: rgb("#f1f3f5")): it => block(
    width: 100%,
    fill: soft-tint,
    stroke: (left: 2.5pt + royal-violet, rest: 0.5pt + pale-violet),
    inset: (x: 10pt, y: 8pt),
    radius: 3pt,
    breakable: true,
    {
      set par(justify: false, leading: 0.55em)
      set text(font: codefont, size: 8.2pt, fill: ink-dark)
      show raw.where(block: false): x => if x.text == "\n" { linebreak() } else { x }
      it.body
    },
  )

  // Fenced source code blocks & execution outputs (native Typst idiomatic mode)
  show raw.where(block: true): set par(justify: false, leading: 0.55em)
  show raw.where(block: true): set text(font: codefont, size: 8.2pt, fill: ink-dark)
  show raw.where(block: true): set block(
    width: 100%,
    fill: soft-tint,
    stroke: (left: 2.5pt + royal-violet, rest: 0.5pt + pale-violet),
    inset: (x: 10pt, y: 8pt),
    radius: 3pt,
    breakable: true,
  )
  show raw.where(block: true): it => {
    show raw.where(block: false): x => x
    if it.lang == none {
      set block(
        fill: rgb("#FCFAFF"),
        stroke: (left: 2.5pt + neon-violet, rest: 0.5pt + pale-violet),
      )
      it
    } else {
      it
    }
  }

  // Optional abstract block
  if abstract != none [
    #block(
      width: 100%,
      fill: soft-tint,
      stroke: (left: 2.5pt + royal-violet),
      radius: (right: 4pt),
      inset: (x: 12pt, y: 9pt),
      below: 1.2em,
    )[
      #if abstract-title != none [
        #text(font: heading-family, size: 8.5pt, weight: "bold", fill: royal-violet)[#upper[#abstract-title]]
        #v(4pt)
      ]
      #set text(size: 9.4pt)
      #abstract
    ]
  ]

  // Optional Table of Contents
  if toc {
    let title = if toc_title == none { auto } else { toc_title }
    block(above: 0em, below: 1.5em)[
      #outline(title: title, depth: toc_depth, indent: toc_indent)
    ]
  }

  // Body content
  if cols == 1 {
    doc
  } else {
    columns(cols, doc)
  }
}
