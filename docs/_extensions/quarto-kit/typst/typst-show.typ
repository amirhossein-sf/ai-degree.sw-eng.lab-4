#show: doc => article(
$if(title)$
  title: [$title$],
$endif$
$if(subtitle)$
  subtitle: [$subtitle$],
$endif$
$if(by-author)$
  authors: (
$for(by-author)$
$if(it.name.literal)$
    ( name: [$it.name.literal$],
      affiliation: [$for(it.affiliations)$$it.name$$sep$, $endfor$],
      email: [$it.email$] ),
$endif$
$endfor$
    ),
$endif$
$if(keywords)$
  keywords: ($for(keywords)$"$it$",$endfor$),
$endif$
$if(date)$
  date: [$date$],
$endif$
$if(lang)$
  lang: "$lang$",
$endif$
$if(region)$
  region: "$region$",
$endif$
$if(abstract-title)$
  abstract-title: [$abstract-title$],
$endif$
$if(abstract)$
  abstract: [$abstract$],
$endif$
$if(thanks)$
  thanks: [$thanks$],
$endif$
$if(fontsize)$
  fontsize: $fontsize$,
$endif$
$if(section-numbering)$
  sectionnumbering: "$section-numbering$",
$endif$
$if(toc)$
  toc: $toc$,
$endif$
$if(toc-title)$
  toc_title: [$toc-title$],
$endif$
$if(toc-depth)$
  toc_depth: $toc-depth$,
$endif$
$if(cover)$
  cover: $cover$,
$else$
$if(no-cover)$
  cover: false,
$endif$
$endif$
$if(masthead-primary)$
  masthead-primary: [$masthead-primary$],
$endif$
$if(masthead-secondary)$
  masthead-secondary: [$masthead-secondary$],
$endif$
$if(badge)$
  badge: [$badge$],
$endif$
$if(tag)$
  tag: [$tag$],
$endif$
$if(kicker)$
  kicker: [$kicker$],
$endif$
$if(cover-fields)$
  cover-fields: (
$for(cover-fields)$
    ( label: [$it.label$], value: [$it.value$] ),
$endfor$
  ),
$endif$
$if(cover-note-label)$
  cover-note-label: [$cover-note-label$],
$endif$
$if(cover-note)$
  cover-note: [$cover-note$],
$endif$
$if(prologue-label)$
  prologue-label: [$prologue-label$],
$endif$
$if(cover-image)$
  cover-image: "$cover-image$",
$endif$
$if(opening-quote)$
  opening-quote: [$opening-quote$],
$endif$
$if(header-left)$
  header-left: [$header-left$],
$endif$
$if(header-right)$
  header-right: [$header-right$],
$endif$
$if(footer-left)$
  footer-left: [$footer-left$],
$endif$
  doc,
)
