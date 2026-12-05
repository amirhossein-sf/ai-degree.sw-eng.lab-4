-- html-banner.lua — quarto-kit v0.1.1
-- Renders a domain-agnostic HTML-only collapsible top banner (`html-banner:`)
-- and compact bottom bar (`html-footer:`), resolving project-relative links via
-- `quarto.project.offset` so inner book chapters never emit broken paths.
-- Emits NOTHING in Typst, PDF, or DOCX outputs.

local function meta_str(val)
  if val == nil then
    return ""
  end
  return pandoc.utils.stringify(val)
end

local function html_escape(s)
  local out = (s or "")
    :gsub("&", "&amp;")
    :gsub("<", "&lt;")
    :gsub(">", "&gt;")
    :gsub('"', "&quot;")
    :gsub("'", "&#39;")
  return out
end

local function resolve_href(href)
  if href == "" then
    return href
  end
  -- Leave absolute URLs, schemes, root-relative paths, and same-page anchors untouched
  if href:match("^[a-zA-Z][a-zA-Z0-9+.-]*:") or href:match("^#") or href:match("^/") then
    return href
  end
  local offset = (quarto and quarto.project and quarto.project.offset) or ""
  if offset == "" or offset == "." or offset == "./" then
    return href
  end
  offset = offset:gsub("/+$", "")
  local cleaned = href:gsub("^%./", "")
  return offset .. "/" .. cleaned
end

local function is_landing_page()
  local input = (quarto and quarto.doc and quarto.doc.input_file) or ""
  if input == "" then
    local inputs = PANDOC_STATE and PANDOC_STATE.input_files or {}
    input = inputs[1] or ""
  end
  if input == "" then
    return true
  end
  local name = input:match("([^/\\]+)$") or ""
  return name == "index.qmd" or name == "index.md"
end

local function render_banner(banner, meta)
  if banner == nil then
    return nil
  end

  local title = meta_str(banner["title"])
  if title == "" then
    title = "Overview"
  end

  local open_mode = meta_str(banner["open"])
  local open_attr = ""
  if open_mode == "true" then
    open_attr = " open"
  elseif open_mode == "false" then
    open_attr = ""
  else
    -- Auto: expanded on landing page or standalone HTML, collapsed on inner book pages
    local is_book = meta["book"] ~= nil
    if (not is_book) or is_landing_page() then
      open_attr = " open"
    end
  end

  local badges = {}
  if banner["badges"] ~= nil and pandoc.utils.type(banner["badges"]) == "List" then
    for _, b in ipairs(banner["badges"]) do
      local bs = meta_str(b)
      if bs ~= "" then
        table.insert(badges, string.format('<span class="qk-banner-badge">%s</span>', html_escape(bs)))
      end
    end
  end

  local body_parts = {}
  local summary = meta_str(banner["summary"])
  if summary ~= "" then
    table.insert(body_parts, string.format('<p class="qk-banner-summary">%s</p>', html_escape(summary)))
  end

  if banner["fields"] ~= nil and pandoc.utils.type(banner["fields"]) == "List" then
    local field_items = {}
    for _, f in ipairs(banner["fields"]) do
      local lbl = meta_str(f["label"])
      local val = meta_str(f["value"])
      if lbl ~= "" and val ~= "" then
        table.insert(field_items, string.format(
          '<span><strong>%s:</strong> %s</span>',
          html_escape(lbl), html_escape(val)
        ))
      end
    end
    if #field_items > 0 then
      table.insert(body_parts, '<div class="qk-banner-fields">' .. table.concat(field_items, "") .. '</div>')
    end
  end

  if banner["items"] ~= nil and pandoc.utils.type(banner["items"]) == "List" then
    local list_items = {}
    for _, it in ipairs(banner["items"]) do
      local s = meta_str(it)
      if s ~= "" then
        table.insert(list_items, string.format('<li>%s</li>', html_escape(s)))
      end
    end
    if #list_items > 0 then
      table.insert(body_parts, '<ul class="qk-banner-items">' .. table.concat(list_items, "") .. '</ul>')
    end
  end

  if banner["links"] ~= nil and pandoc.utils.type(banner["links"]) == "List" then
    local link_items = {}
    for _, item in ipairs(banner["links"]) do
      local lbl = meta_str(item["label"])
      local href = resolve_href(meta_str(item["href"]))
      if lbl ~= "" and href ~= "" then
        table.insert(link_items, string.format(
          '<a class="qk-banner-link" href="%s">%s</a>',
          html_escape(href), html_escape(lbl)
        ))
      end
    end
    if #link_items > 0 then
      table.insert(body_parts, '<div class="qk-banner-links">' .. table.concat(link_items, "") .. '</div>')
    end
  end

  if #body_parts == 0 and #badges == 0 then
    return nil
  end

  return table.concat({
    string.format('<details class="qk-banner"%s>', open_attr),
    '  <summary>',
    '    <span class="qk-banner-title-wrap">',
    '      <span class="qk-banner-chevron" aria-hidden="true">&#9654;</span>',
    string.format('      <span>%s</span>', html_escape(title)),
    '    </span>',
    '    <span class="qk-banner-badges">' .. table.concat(badges, "") .. '</span>',
    '  </summary>',
    '  <div class="qk-banner-body">',
    '    ' .. table.concat(body_parts, "\n    "),
    '  </div>',
    '</details>',
  }, "\n")
end

local function render_footer(ft)
  if ft == nil then
    return nil
  end

  local text = meta_str(ft["text"])
  local link_items = {}
  if ft["links"] ~= nil and pandoc.utils.type(ft["links"]) == "List" then
    for _, item in ipairs(ft["links"]) do
      local lbl = meta_str(item["label"])
      local href = resolve_href(meta_str(item["href"]))
      if lbl ~= "" and href ~= "" then
        table.insert(link_items, string.format(
          '<a href="%s">%s</a>',
          html_escape(href), html_escape(lbl)
        ))
      end
    end
  end

  if text == "" and #link_items == 0 then
    return nil
  end

  local parts = { '<footer class="qk-footer">' }
  if text ~= "" then
    table.insert(parts, string.format('  <p class="qk-footer-text">%s</p>', html_escape(text)))
  end
  if #link_items > 0 then
    table.insert(parts, '  <nav class="qk-footer-links">' .. table.concat(link_items, " &middot; ") .. '</nav>')
  end
  table.insert(parts, '</footer>')
  return table.concat(parts, "\n")
end

function Pandoc(doc)
  if not (quarto and quarto.doc and quarto.doc.is_format("html")) then
    return nil
  end
  if doc.meta["__qk_html_applied"] then
    return nil
  end
  doc.meta["__qk_html_applied"] = true

  local banner_html = render_banner(doc.meta["html-banner"], doc.meta)
  if banner_html then
    table.insert(doc.blocks, 1, pandoc.RawBlock("html", banner_html))
  end

  local footer_html = render_footer(doc.meta["html-footer"])
  if footer_html then
    table.insert(doc.blocks, pandoc.RawBlock("html", footer_html))
  end

  return doc
end
