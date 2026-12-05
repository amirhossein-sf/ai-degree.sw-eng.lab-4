-- code-include.lua — quarto-kit v0.1.1
-- Deterministically includes full source files or named `@block <id>` ... `@endblock`
-- slices into documentation so code and prose share a single source of truth.
-- Supports `#`, `//`, and `--` comment prefixes.
-- Emits warnings on missing files/blocks; pass `strict="true"` to fail the build.

local EXT_TO_LANG = {
  py = "python",
  sh = "bash",
  bash = "bash",
  zsh = "bash",
  lua = "lua",
  js = "javascript",
  ts = "typescript",
  json = "json",
  yml = "yaml",
  yaml = "yaml",
  typ = "typst",
  c = "c",
  cpp = "cpp",
  h = "c",
  rs = "rust",
  java = "java",
  r = "r",
  sql = "sql",
  css = "css",
  scss = "scss",
  html = "html",
}

local function read_file(path)
  local f = io.open(path, "r")
  if not f then
    return nil
  end
  local content = f:read("*a")
  f:close()
  return content
end

local function match_block_start(line)
  return line:match("^%s*#%s*@block%s+(%S+)%s*$")
    or line:match("^%s*//%s*@block%s+(%S+)%s*$")
    or line:match("^%s*%-%-%s*@block%s+(%S+)%s*$")
end

local function match_block_end(line)
  return line:match("^%s*#%s*@endblock%s*$") ~= nil
    or line:match("^%s*//%s*@endblock%s*$") ~= nil
    or line:match("^%s*%-%-%s*@endblock%s*$") ~= nil
end

local function warn_or_fail(msg, strict)
  if strict then
    if quarto and quarto.log and quarto.log.error then
      quarto.log.error(msg)
    else
      io.stderr:write("ERROR: " .. msg .. "\n")
    end
    os.exit(1)
  end
  if quarto and quarto.log and quarto.log.warning then
    quarto.log.warning(msg)
  else
    io.stderr:write("WARNING: " .. msg .. "\n")
  end
end

local function extract_blocks(source_text, block_ids, rel_file, strict)
  local blocks = {}
  local current_id = nil
  local current_lines = {}

  for line in (source_text .. "\n"):gmatch("(.-)\n") do
    local start_id = match_block_start(line)
    if start_id then
      current_id = start_id
      current_lines = {}
    elseif current_id and match_block_end(line) then
      blocks[current_id] = table.concat(current_lines, "\n")
      current_id = nil
      current_lines = {}
    elseif current_id then
      table.insert(current_lines, line)
    end
  end

  local out = {}
  for _, bid in ipairs(block_ids) do
    if blocks[bid] then
      table.insert(out, blocks[bid])
    else
      local msg = "[code-include] Block not found: " .. bid .. " (in " .. rel_file .. ")"
      warn_or_fail(msg, strict)
      table.insert(out, msg)
    end
  end
  return table.concat(out, "\n\n")
end

local function split_csv(str)
  local items = {}
  for part in str:gmatch("[^,]+") do
    local trimmed = part:match("^%s*(.-)%s*$")
    if trimmed ~= "" then
      table.insert(items, trimmed)
    end
  end
  return items
end

local function infer_lang(rel_file)
  local ext = (rel_file:match("%.([^.]+)$") or ""):lower()
  return EXT_TO_LANG[ext] or ""
end

function Div(el)
  if not el.classes:includes("code-include") then
    return nil
  end

  local rel_file = el.attributes["file"]
  if not rel_file or rel_file == "" then
    return nil
  end

  local blocks_attr = el.attributes["blocks"] or el.attributes["block"] or ""
  local strict = (el.attributes["strict"] == "true")
  local lang = el.attributes["lang"] or infer_lang(rel_file)

  local base_dir = (quarto and quarto.project and quarto.project.directory) or "."
  local full_path = base_dir .. "/" .. rel_file
  local source_text = read_file(full_path)

  local code_text
  if not source_text then
    local msg = "[code-include] Could not read file: " .. rel_file
    warn_or_fail(msg, strict)
    code_text = msg
  elseif blocks_attr == "" then
    code_text = source_text:gsub("%s+$", "")
  else
    code_text = extract_blocks(source_text, split_csv(blocks_attr), rel_file, strict)
  end

  local classes = { "qk-code-include" }
  if lang ~= "" then
    table.insert(classes, 1, lang)
  end

  local attr = pandoc.Attr("", classes, {
    ["data-source-file"] = rel_file,
    ["data-source-blocks"] = blocks_attr,
  })
  return pandoc.CodeBlock(code_text, attr)
end
