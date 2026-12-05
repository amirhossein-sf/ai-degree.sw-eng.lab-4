-- typst-meta.lua — quarto-kit v0.1.1
-- 1. Bridges `cover: false` to `no-cover: true` for standalone Typst documents
--    (Pandoc `$if(cover)$` treats false as falsy).
-- 2. Bridges generic YAML `doc-meta:` metadata into parameterized Typst variables
--    and Editorial Violet `brand-color.primary` defaults for Quarto Books
--    (`project: type: book`) alongside Quarto's built-in `orange-book` layout.

local function script_dir()
  local path = PANDOC_SCRIPT_FILE or ""
  return path:match("^(.*)[/\\]") or "."
end

local function read_file(path)
  local f = io.open(path, "r")
  if not f then
    return nil
  end
  local content = f:read("*a")
  f:close()
  return content
end

local function meta_str(val)
  if val == nil then
    return ""
  end
  return pandoc.utils.stringify(val)
end

local function typst_escape(s)
  local out = (s or ""):gsub("\\", "\\\\"):gsub('"', '\\"')
  return out
end

local function typst_content_escape(s)
  local out = (s or ""):gsub("\\", "\\\\"):gsub("#", "\\#"):gsub("%[", "\\["):gsub("%]", "\\]")
  return out
end

local function build_vars_block(dm, meta)
  local accent = meta_str(dm["accent-color"])
  if accent == "" then accent = "#7C2AE8" end

  local neon = meta_str(dm["highlight-color"])
  if neon == "" then neon = "#B535FF" end

  local tint = meta_str(dm["surface-color"])
  if tint == "" then tint = "#F8F4FF" end

  local border = meta_str(dm["border-color"])
  if border == "" then border = "#E7D5FF" end

  local header_left = meta_str(dm["header-left"])
  if header_left == "" then header_left = meta_str(meta["title"]) end

  local header_right = meta_str(dm["header-right"])
  local footer_left = meta_str(dm["footer-left"])
  if footer_left == "" then footer_left = meta_str(dm["organization"]) end

  return table.concat({
    '// Auto-generated metadata bridge from YAML doc-meta (quarto-kit)',
    string.format('#let qk-accent = rgb("%s")', typst_escape(accent)),
    string.format('#let qk-neon = rgb("%s")', typst_escape(neon)),
    string.format('#let qk-tint = rgb("%s")', typst_escape(tint)),
    string.format('#let qk-border = rgb("%s")', typst_escape(border)),
    '#let qk-ink = rgb("#171024")',
    '#let qk-muted = rgb("#5E5470")',
    string.format('#let qk-header-left = "%s"', typst_escape(header_left)),
    string.format('#let qk-header-right = "%s"', typst_escape(header_right)),
    string.format('#let qk-footer-left = "%s"', typst_escape(footer_left)),
    '',
  }, "\n")
end

local function build_book_cover_block(dm)
  local explicit_accent = meta_str(dm["accent-color"])
  local accent = (explicit_accent ~= "") and explicit_accent or "#7C2AE8"

  local logo = meta_str(dm["logo"])
  local logo_width = meta_str(dm["logo-width"])
  if logo_width == "" then logo_width = "5.4cm" end

  local org = meta_str(dm["organization"])
  local affil = meta_str(dm["affiliation"])
  local subline = meta_str(dm["subtitle-line"])

  local contributors = {}
  if dm["contributors"] ~= nil and pandoc.utils.type(dm["contributors"]) == "List" then
    for _, item in ipairs(dm["contributors"]) do
      local s = meta_str(item)
      if s ~= "" then
        table.insert(contributors, typst_content_escape(s))
      end
    end
  end

  local cover_note = meta_str(dm["cover-note"])

  local pieces = {}
  if logo ~= "" then
    table.insert(pieces, string.format(
      '      place(top + center, dy: 2.5cm, image("%s", width: %s))',
      typst_escape(logo), logo_width
    ))
  end

  local info_lines = {}
  if org ~= "" then
    table.insert(info_lines, string.format('#strong[%s]', typst_content_escape(org)))
  end
  if affil ~= "" then
    table.insert(info_lines, typst_content_escape(affil))
  end
  if subline ~= "" then
    table.insert(info_lines, typst_content_escape(subline))
  end

  if #info_lines > 0 then
    table.insert(pieces, table.concat({
      '      place(',
      '        top + center,',
      '        dy: 19.8cm,',
      '        align(center, text(font: ("Montserrat", "Open Sans"), size: 11.5pt, fill: rgb("#171024"))[',
      '          #set par(leading: 0.78em)',
      '          ' .. table.concat(info_lines, ' \\\n          '),
      '        ]),',
      '      )',
    }, "\n"))
  end

  if #contributors > 0 or cover_note ~= "" then
    local body = table.concat(contributors, ' \\\n          ')
    if cover_note ~= "" then
      local note_block = string.format(
        '#v(4pt)\n          #text(size: 8.6pt, fill: rgb("#5E5470"))[%s]',
        typst_content_escape(cover_note)
      )
      body = (body ~= "") and (body .. "\n          " .. note_block) or note_block
    end
    table.insert(pieces, table.concat({
      '      place(',
      '        bottom + center,',
      '        dy: -2.4cm,',
      string.format('        align(center, text(font: ("Open Sans", "Noto Sans"), size: 9.6pt, fill: rgb("%s"))[', typst_escape(accent)),
      '          #set par(leading: 0.72em)',
      '          ' .. body,
      '        ]),',
      '      )',
    }, "\n"))
  end

  local brand_color_line
  if explicit_accent ~= "" then
    brand_color_line = string.format(
      '#let brand-color = (..brand-color, primary: rgb("%s"))',
      typst_escape(accent)
    )
  else
    brand_color_line = string.format(
      '#let brand-color = if "primary" in brand-color { brand-color } else { (..brand-color, primary: rgb("%s")) }',
      typst_escape(accent)
    )
  end

  local header_lines = {
    '// Apply quarto-kit Editorial Violet primary color to orange-book without requiring _brand.yml',
    brand_color_line,
    '// Weak pagebreaks prevent blank spacer pages in digital book PDFs',
    '#show pagebreak.where(to: "odd"): pagebreak(weak: true)',
    '#show pagebreak.where(to: "even"): pagebreak(weak: true)',
  }

  if #pieces > 0 then
    table.insert(header_lines, '#set page(numbering: none, background: context {')
    table.insert(header_lines, '  if counter(page).get().first() == 1 {')
    for _, p in ipairs(pieces) do
      table.insert(header_lines, p)
    end
    table.insert(header_lines, '  }')
    table.insert(header_lines, '})')
  end

  return table.concat(header_lines, "\n") .. "\n"
end

function Meta(meta)
  if not (quarto and quarto.doc and quarto.doc.is_format("typst")) then
    return nil
  end

  -- Bridge explicit `cover: false` for standalone `quarto-kit-typst` documents
  -- because Pandoc template `$if(cover)$` treats boolean false as falsy.
  if meta["cover"] == false then
    meta["no-cover"] = true
  end

  if meta["__qk_typst_applied"] then
    return meta
  end

  local dm = meta["doc-meta"] or {}
  local layout = meta_str(dm["layout"])
  if layout == "" then
    layout = (meta["book"] ~= nil) and "book" or "document"
  end

  -- Standalone documents use `typst-template.typ`; book injection targets Quarto Books.
  if layout ~= "book" then
    return meta
  end

  meta["__qk_typst_applied"] = true

  local typst_dir = script_dir() .. "/../typst"
  local vars_code = build_vars_block(dm, meta)
  local book_code = read_file(typst_dir .. "/book-setup.typ") or ""
  local common_code = read_file(typst_dir .. "/common-tables.typ") or ""

  quarto.doc.include_text("in-header", build_book_cover_block(dm))
  quarto.doc.include_text("before-body", vars_code .. "\n" .. book_code .. "\n" .. common_code)

  return meta
end
