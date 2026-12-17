-- qa_polish.lua: Pandoc/Quarto Lua filter aligned with doc/quarto_correction_rules.md
-- 1. Strips any residual <!-- PROMPT: ... --> HTML comments before final rendering.
-- 2. Normalizes unknown callout types to "note" so Quarto rendering never fails.

function RawBlock(el)
  if el.format == "html" and el.text:match("^%s*<!%-%-%s*PROMPT:") then
    return {}
  end
end

function RawInline(el)
  if el.format == "html" and el.text:match("^%s*<!%-%-%s*PROMPT:") then
    return {}
  end
end

function Callout(callout)
  local valid_types = {
    note = true,
    tip = true,
    important = true,
    caution = true,
    warning = true
  }
  if callout.type and not valid_types[callout.type] then
    callout.type = "note"
  end
  return callout
end
