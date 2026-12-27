function BlockQuote(quote)
  local first = quote.content[1]
  if not first or not first.content then return nil end
  local label = first.content[1]
  if not label or label.t ~= 'Strong' then return nil end
  local kind = pandoc.utils.stringify(label)
  if kind ~= '注意' and kind ~= '旁注' and kind ~= '练习' then return nil end
  first.content:remove(1)
  local body = pandoc.write(pandoc.Pandoc(quote.content), 'typst')
  return pandoc.RawBlock('typst', '#callout("' .. kind .. '")[\n' .. body .. '\n]')
end
