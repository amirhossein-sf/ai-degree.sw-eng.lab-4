// Book running header, boxed page-number footer, and Part mini-TOC — quarto-kit v0.1.1
// Injected in include-before-body to override Quarto orange-book defaults.
// Expects qk-* variables emitted by typst-meta.lua.

// Wrap orange-book's `part()` to emit a deterministic marker on every Part page so
// both header (pre-body) and footer (post-body) reliably suppress running chrome.
#let _qk-orig-part = part
#let part(title) = {
  _qk-orig-part(title)
  [#metadata("part") <qk-part-page>]
}

#let _qk-is-part-page(pnum) = {
  query(<qk-part-page>).any(m => m.location().page() == pnum)
}

#set page(
  paper: "a4",
  margin: (top: 2.4cm, bottom: 2.3cm, left: 2.2cm, right: 2.2cm),
  header-ascent: 28%,
  footer-descent: 32%,
  header: context {
    let pnum = counter(page).get().first()
    if pnum > 1 and not _qk-is-part-page(pnum) {
      if qk-header-left != "" or qk-header-right != "" {
        set text(font: ("Montserrat", "Open Sans"), size: 7.5pt)
        grid(
          columns: (1fr, auto),
          align: (left + bottom, right + bottom),
          column-gutter: 10pt,
          text(fill: qk-muted, weight: "medium", tracking: 0.8pt)[#upper(qk-header-left)],
          text(fill: qk-accent, weight: "bold", tracking: 1.2pt)[#upper(qk-header-right)],
        )
        v(4pt)
        line(length: 100%, stroke: 0.6pt + qk-border)
      }
    }
  },
  footer: context {
    let pnum = counter(page).get().first()
    if pnum > 1 and not _qk-is-part-page(pnum) {
      line(length: 100%, stroke: 0.5pt + qk-border)
      v(5pt)
      grid(
        columns: (1fr, auto),
        align: (left + horizon, right + horizon),
        text(font: ("Open Sans", "Noto Sans"), size: 8pt, fill: qk-muted)[#qk-footer-left],
        box(
          fill: qk-tint,
          stroke: 0.6pt + qk-border,
          radius: 3pt,
          inset: (x: 7pt, y: 2.5pt),
        )[
          #text(
            font: ("Montserrat", "Open Sans"),
            size: 8pt,
            weight: "bold",
            fill: qk-accent,
          )[#counter(page).display("1")]
        ],
      )
    }
  },
)

// Clean mini-TOC on Part cover pages (chapters only, prevent overflow)
#show outline.entry: set block(breakable: true)
#state("outline-small-depth-state", none).update(1)
#state("outline-small-width-state", none).update(13cm)
