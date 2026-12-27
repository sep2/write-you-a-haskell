-- Keep language tags and mirror mdBook's hidden-line convention for Rust.
function CodeBlock(block)
  if block.classes:includes('fun') then
    block.classes = {'fun'}
  elseif block.classes:includes('rust') then
    local lines = {}
    for line in (block.text .. '\n'):gmatch('(.-)\n') do
      if line:match('^%s*##') then
        table.insert(lines, (line:gsub('^(%s*)##', '%1#', 1)))
      elseif not line:match('^%s*# ') and not line:match('^%s*#$') then
        table.insert(lines, line)
      end
    end
    block.text = table.concat(lines, '\n')
  end
  return block
end

function Table(t)
  -- Match mdBook's handling of escaped pipes inside inline code in tables.
  t = t:walk({ Code = function(c)
    c.text = c.text:gsub('\\|', '|')
    return c
  end })
  if #t.head.rows == 0 then return t end
  local cells = t.head.rows[1].cells
  if #cells == 2 and pandoc.utils.stringify(cells[1].contents) == '代码' then
    local body = pandoc.write(pandoc.Pandoc({t}), 'typst')
    return pandoc.RawBlock('typst', '#block(breakable: true)[\n#show figure: set block(breakable: true)\n#set table(inset: (x: 6pt, y: 3pt))\n' .. body .. '\n]')
  end
  if #cells == 4 and pandoc.utils.stringify(cells[2].contents) == 'ID' then
    t.colspecs = {{pandoc.AlignLeft, 0.15}, {pandoc.AlignRight, 0.09},
                  {pandoc.AlignLeft, 0.48}, {pandoc.AlignLeft, 0.28}}
  end
  -- Keep the short de Bruijn comparison on one page.
  if #cells == 3 and pandoc.utils.stringify(cells[2].contents):match('索引') then
    local body = pandoc.write(pandoc.Pandoc({t}), 'typst')
    return pandoc.RawBlock('typst', '#block(breakable: false)[\n' .. body .. '\n]')
  end
  if #cells ~= 3 or pandoc.utils.stringify(cells[1].contents) ~= '章号' then return t end
  t.colspecs = {{pandoc.AlignRight, 0.10}, {pandoc.AlignLeft, 0.28}, {pandoc.AlignLeft, 0.62}}
  local body = pandoc.write(pandoc.Pandoc({t}), 'typst')
  return pandoc.RawBlock('typst', '#block(breakable: true)[\n#show figure: set block(breakable: true)\n#set text(size: 9.2pt, hyphenate: false)\n#set par(justify: false, leading: 0.5em)\n' .. body .. '\n]')
end
