-- Markdown uses mdBook's per-page anchors. The original PDF also numbered
-- repeated Pandoc IDs across the entire book, e.g. ch02-parsing--theory-1.
-- Assign those names before resolving links, including forward references.
function Pandoc(doc)
  local seen, destinations = {}, {}
  doc = doc:walk({Header = function(h)
    local chapter, anchor = h.identifier:match('^(.-)%-%-(.+)$')
    if not chapter then return nil end
    local id = chapter
    if h.level > 1 then
      -- Pandoc retained the period in the English heading “S, K and I.”.
      if anchor == 's-k-and-i-functions-without-binders' then
        anchor = 's-k-and-i.-functions-without-binders'
      end
      local n = seen[anchor] or 0
      seen[anchor] = n + 1
      id = chapter .. '--' .. anchor .. (n > 0 and '-' .. n or '')
    end
    destinations[h.identifier] = id
    h.identifier = id
    return h
  end})

  return doc:walk({Div = function(div)
    local chapter = div.attributes['data-chapter']
    if not chapter then return nil end
    return div:walk({
      Link = function(link)
        local target, anchor = link.target:match('^([^#]+)%.md#?(.*)$')
        if not target then
          anchor = link.target:match('^#(.+)$')
          if not anchor then return nil end
          target = chapter
        end
        if anchor ~= '' then
          local key = target .. '--' .. anchor
          target = assert(destinations[key], 'Unknown heading: ' .. key)
        end
        link.target = '#' .. target
        return link
      end,
      Image = function(img)
        if img.src:sub(1, 4) == 'img/' then img.src = '../../book/src/' .. img.src end
        return img
      end
    })
  end})
end
