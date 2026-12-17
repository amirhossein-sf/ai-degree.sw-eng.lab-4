-- Map shared-asset references onto the in-project `shared` symlink.
-- Quarto compiles Typst with --root = the memoria project directory, so a
-- generated path like `chapters/../../shared/...` would escape the sandbox.
-- Rewriting the reference (never the source .qmd) keeps the book content intact.
local function inside(src)
  local mapped = src:gsub("^(.-)%.%.%/%.%.%/shared/", "shared/")
  return (mapped:gsub("^(.-)%.%.%/shared/", "shared/"))
end

function Image(img)
  img.src = inside(img.src)
  return img
end

function RawBlock(block)
  if block.format == "typst" then
    block.text = block.text:gsub('"%.%.%/shared/', '"shared/')
  end
  return block
end
