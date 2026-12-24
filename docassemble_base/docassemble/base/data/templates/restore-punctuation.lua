-- When user input is inserted into Markdown, docassemble replaces
-- punctuation that Markdown would interpret (e.g., "*" or "#") with
-- similar-looking Unicode characters (e.g., U+2217 or U+FF03). Many
-- fonts used for LaTeX lack those characters, so this filter changes
-- them back to ASCII. It runs after the Markdown has been parsed, and
-- pandoc's LaTeX writer escapes the ASCII characters as necessary.

local replacements = {
  ["\u{2217}"] = "*",
  ["\u{2212}"] = "-",
  ["\u{2223}"] = "|",
  ["\u{2236}"] = ":",
  ["\u{223C}"] = "~",
  ["\u{FF03}"] = "#",
  ["\u{FF06}"] = "&",
  ["\u{FF09}"] = ")",
  ["\u{FF0B}"] = "+",
  ["\u{FF0E}"] = ".",
  ["\u{FF1C}"] = "<",
  ["\u{FF1D}"] = "=",
  ["\u{FF1E}"] = ">",
  ["\u{FF3B}"] = "[",
  ["\u{FF3D}"] = "]",
  ["\u{FF3F}"] = "_",
  ["\u{FF40}"] = "`",
  ["\u{FF5B}"] = "{",
  ["\u{FF5D}"] = "}",
}

function Str(el)
  local text = el.text:gsub(utf8.charpattern, replacements)
  if text == el.text then
    return nil
  end
  if not text:find("`", 1, true) then
    return pandoc.Str(text)
  end
  -- The LaTeX writer does not escape "`", which LaTeX would typeset
  -- as an opening quotation mark.
  local inlines = pandoc.Inlines({})
  for part, tick in text:gmatch("([^`]*)(`?)") do
    if part ~= "" then
      inlines:insert(pandoc.Str(part))
    end
    if tick ~= "" then
      inlines:insert(pandoc.RawInline("latex", "\\textasciigrave{}"))
    end
  end
  return inlines
end
