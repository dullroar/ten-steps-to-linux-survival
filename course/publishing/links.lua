-- Pandoc Lua filter for the study guide and curriculum volumes.
--
-- Run me when: you change how the companion volumes render links, code
-- blocks or tables. See README.md in this folder.
--
-- The sources of the study guide and the curriculum link to chapter files and
-- to each other with relative Markdown links (../../Step02.md#anchor,
-- study-guide/files.md#u-step02, ../curriculum.md). Those links serve the
-- repository. A built PDF or EPUB holds one volume only, so the target of a
-- link to another volume is not a file there. The filter rewrites each link:
--
--   * a link into the SAME volume becomes an internal link (#anchor);
--   * a link into ANOTHER volume becomes printed navigation that works
--     offline: the volume title plus the exact section, unit or module name,
--     for example: *Ten Steps to Linux Survival*, section "Looking at Files";
--     *Ten Steps to Linux Survival Study Guide*, unit U-Step02-links;
--   * an external link (http, https, mailto) stays as it is;
--   * any other relative link stops the build with a clear message, so a built
--     volume never holds a dead link.
--
-- Metadata variable `volume` (set with -M volume=guide or -M volume=curriculum)
-- names the volume that is being built. Without it the filter does nothing
-- to links.
--
-- For LaTeX output the filter also sets code blocks in a wrapping, shaded
-- environment (see header-companion.tex) and gives tables column widths that
-- follow their content.

local BOOK = "Ten Steps to Linux Survival"
local TITLES = {
  book = BOOK,
  guide = BOOK .. " Study Guide",
  curriculum = BOOK .. " Curriculum",
}
local GUIDE_FILES = {
  ["front-matter"] = true, start = true, files = true, search = true,
  editor = true, network = true, operations = true, admin = true,
}
-- Source file of each volume, relative to the directory pandoc runs in, for
-- checking that a same-volume anchor exists.
local SOURCE_DIR = { guide = "course/study-guide/", curriculum = "course/" }

local volume = nil

local function die(msg)
  io.stderr:write("links.lua: " .. msg .. "\n")
  os.exit(1)
end

-- Which volume does a link target belong to?  Returns kind, file stem.
local function classify(path)
  local name = path
  local prev
  repeat  -- strip any run of leading ../ or ./ components
    prev = name
    name = name:gsub("^%.%.?/", "")
  until name == prev
  name = name:gsub("^study%-guide/", "")
  local stem = name:match("^([^/]+)%.md$")
  if not stem then return nil end
  if stem:match("^Step%-?%d+$") or stem == "Appendices" or stem == "Colophon" then
    return "book", stem
  end
  if stem == "curriculum" then return "curriculum", stem end
  if GUIDE_FILES[stem] then return "guide", stem end
  return nil
end

local anchor_cache = {}
local function explicit_ids(kind, stem)
  local file = SOURCE_DIR[kind] .. stem .. ".md"
  if anchor_cache[file] then return anchor_cache[file] end
  local ids, found = {}, false
  local fh = io.open(file, "r")
  if fh then
    found = true
    for line in fh:lines() do
      local id = line:match("^#+%s.-{[^}]-#([%w%-_.:]+)[^}]*}%s*$")
      if id then ids[id] = true end
    end
    fh:close()
  end
  anchor_cache[file] = found and ids or false
  return anchor_cache[file]
end

local function title_inline(kind)
  return pandoc.Emph({ pandoc.Str(TITLES[kind]) })
end

local function split_words(text)
  local out = {}
  for word in text:gmatch("%S+") do out[#out + 1] = word end
  return out
end

local function words_inlines(text)
  local out = {}
  for i, word in ipairs(split_words(text)) do
    if i > 1 then out[#out + 1] = pandoc.Space() end
    out[#out + 1] = pandoc.Str(word)
  end
  return out
end

local function append(list, items)
  for _, item in ipairs(items) do list[#list + 1] = item end
end

local function rewrite_inlines(inlines)
  if volume == nil then return nil end
  -- Which volume titles does this list already print in emphasis?
  local mentioned = {}
  for _, el in ipairs(inlines) do
    if el.t == "Emph" then mentioned[pandoc.utils.stringify(el)] = true end
  end
  local changed = false
  local out = pandoc.Inlines({})
  for _, el in ipairs(inlines) do
    if el.t ~= "Link" or el.target:match("^[%a][%w+.-]*:") or el.target:sub(1, 1) == "#" then
      out[#out + 1] = el
    else
      changed = true
      local path, frag = el.target:match("^([^#]*)#?(.*)$")
      local kind, stem = classify(path)
      if not kind then
        die("a link points to something that is not part of any volume: " .. el.target)
      end
      local text = pandoc.utils.stringify(el.content)
      if kind == volume then
        -- Same volume: internal link.
        if frag == "" then
          die("a link inside the volume needs an anchor: " .. el.target)
        end
        local ids = explicit_ids(kind, stem)
        if ids and not ids[frag] then
          die("anchor #" .. frag .. " does not exist in " .. SOURCE_DIR[kind] .. stem .. ".md")
        end
        out[#out + 1] = pandoc.Link(el.content, "#" .. frag, el.title, el.attr)
      elseif frag == "" and kind ~= "book" then
        -- Whole other volume: keep the words, name the volume once.
        append(out, el.content)
        if not mentioned[TITLES[kind]] then
          out[#out + 1] = pandoc.Space()
          out[#out + 1] = pandoc.Str("(")
          out[#out + 1] = title_inline(kind)
          out[#out + 1] = pandoc.Str(")")
          mentioned[TITLES[kind]] = true
        end
      else
        local label = {}
        if kind == "book" then
          -- A heading that is itself a quotation keeps its own quotes; any
          -- other heading goes in double quotes, with inner double quotes
          -- turned to single ones.
          local named
          if #el.content == 1 and el.content[1].t == "Quoted" then
            named = el.content[1]
          else
            local inner = pandoc.Inlines(el.content):walk({
              Quoted = function(q)
                if q.quotetype == "DoubleQuote" then
                  return pandoc.Quoted("SingleQuote", q.content)
                end
              end })
            named = pandoc.Quoted("DoubleQuote", inner)
          end
          append(label, { pandoc.Str("section"), pandoc.Space(), named })
        elseif kind == "guide" and frag:match("^u%-") then
          if text:lower() ~= frag then
            die("link text " .. text .. " does not match unit anchor #" .. frag)
          end
          append(label, { pandoc.Str("unit"), pandoc.Space(), pandoc.Str(text) })
        elseif kind == "curriculum" and frag:match("^m%d+$") then
          if text:lower() ~= frag then
            die("link text " .. text .. " does not match module anchor #" .. frag)
          end
          append(label, { pandoc.Str("module"), pandoc.Space(), pandoc.Str(text) })
        else
          die("cannot name the target of the link " .. el.target)
        end
        if not mentioned[TITLES[kind]] then
          out[#out + 1] = title_inline(kind)
          out[#out + 1] = pandoc.Str(",")
          out[#out + 1] = pandoc.Space()
          mentioned[TITLES[kind]] = true
        end
        append(out, label)
      end
    end
  end
  if changed then return out end
  return nil
end

-- Column widths for pipe tables, from the content of the cells: a column is
-- never narrower than its longest word, and long cells get diminishing extra
-- width.
local LINE_CHARS = 62  -- about how many characters of table text fit a line

local function longest_word(text)
  local n = 0
  for word in text:gmatch("%S+") do
    if #word > n then n = #word end
  end
  return n
end

local function table_widths(tbl)
  local ncols = #tbl.colspecs
  local want, floor = {}, {}
  for i = 1, ncols do want[i] = 6; floor[i] = 3 end
  local function visit(rows)
    for _, row in ipairs(rows) do
      for i, cell in ipairs(row.cells) do
        if i <= ncols then
          local text = ""
          for _, block in ipairs(cell.contents) do
            text = text .. " " .. pandoc.utils.stringify(block)
          end
          local len = #text
          local w = math.min(len, 48) + math.max(len - 48, 0) * 0.35
          if w > want[i] then want[i] = w end
          local lw = longest_word(text)
          if lw > floor[i] then floor[i] = lw end
        end
      end
    end
  end
  visit(tbl.head.rows)
  for _, body in ipairs(tbl.bodies) do visit(body.body) end
  local total = 0
  for i = 1, ncols do total = total + want[i] end
  local widths = {}
  for i = 1, ncols do widths[i] = want[i] / total end
  -- Raise every column that is narrower than its longest word, taking the
  -- space from the columns that have some to spare. If the longest words
  -- alone do not fit a line, share the line in proportion to them.
  local minimum, msum = {}, 0
  for i = 1, ncols do
    minimum[i] = (floor[i] + 4) / LINE_CHARS
    msum = msum + minimum[i]
  end
  if msum >= 1 then
    for i = 1, ncols do widths[i] = minimum[i] / msum end
    return widths
  end
  for _ = 1, 3 do
    local short, spare = 0, 0
    for i = 1, ncols do
      if widths[i] < minimum[i] then
        short = short + (minimum[i] - widths[i])
        widths[i] = minimum[i]
      else
        spare = spare + (widths[i] - minimum[i])
      end
    end
    if short == 0 then break end
    for i = 1, ncols do
      if widths[i] > minimum[i] then
        widths[i] = widths[i] - (widths[i] - minimum[i]) / spare * short
      end
    end
  end
  return widths
end

local function style_table(tbl)
  local widths = table_widths(tbl)
  for i, spec in ipairs(tbl.colspecs) do
    tbl.colspecs[i] = { spec[1], widths[i] }
  end
  return tbl
end

-- Inline code in LaTeX: allow a line break after path and option punctuation
-- so that a long token cannot run off the page.
local function inline_code(code)
  if not FORMAT:match("latex") or #code.text < 18 then return nil end
  local tex = pandoc.write(pandoc.Pandoc({ pandoc.Plain({ code }) }), "latex")
  tex = tex:gsub("%s+$", "")
  if not tex:match("^\\texttt{") then return nil end
  tex = tex:gsub("([/%.%-=:,])", "%1\\allowbreak{}"):gsub("(\\_)", "%1\\allowbreak{}")
  return pandoc.RawInline("latex", tex)
end

local function code_block(block)
  if not FORMAT:match("latex") then return nil end
  local text = block.text:gsub("\n+$", "")
  return pandoc.RawBlock("latex",
    "\\begin{CompanionCode}\n" .. text .. "\n\\end{CompanionCode}")
end

-- Stable identifiers must not break across lines in the PDF: unit IDs
-- (U-Step02-links), module IDs (M07) and coverage IDs (C-Step02-014). A
-- coverage range (C-Step02-014..C-Step02-020) may break only at the "..".
local ID_PATTERNS = {
  { "C%-[%w%-]*%-%d%d%d+%.%.C%-[%w%-]*%-%d%d%d+", "range" },
  { "C%-[%w%-]*%-%d%d%d+", "id" },
  { "U%-[%w%-]*%w", "id" },
  { "M%d%d", "word" },
}

local function id_tex(kind, text)
  if kind == "range" then
    local a, b = text:match("^(.-)%.%.(.*)$")
    return "\\mbox{" .. a .. "}..\\hspace{0pt}\\mbox{" .. b .. "}"
  end
  return "\\mbox{" .. text .. "}"
end

local function protect_ids(str)
  if not FORMAT:match("latex") then return nil end
  local text = str.text
  if not (text:find("U%-") or text:find("C%-") or text:find("M%d%d")) then return nil end
  local out, pos = {}, 1
  while pos <= #text do
    local best, bs, be, bkind
    for _, pat in ipairs(ID_PATTERNS) do
      local s, e = text:find(pat[1], pos)
      if s and (not best or s < bs) then
        local ok = true
        if pat[2] == "word" then  -- a whole token, not part of a longer word
          local before = s > 1 and text:sub(s - 1, s - 1) or ""
          local after = text:sub(e + 1, e + 1)
          ok = not before:match("[%w%-]") and not after:match("[%w%-]")
        elseif s > 1 and text:sub(s - 1, s - 1):match("[%w]") then
          ok = false
        end
        if ok then best, bs, be, bkind = pat, s, e, pat[2] end
      end
    end
    if not best then
      out[#out + 1] = pandoc.Str(text:sub(pos))
      break
    end
    if bs > pos then out[#out + 1] = pandoc.Str(text:sub(pos, bs - 1)) end
    out[#out + 1] = pandoc.RawInline("latex", id_tex(bkind, text:sub(bs, be)))
    pos = be + 1
  end
  if #out == 1 and out[1].t == "Str" then return nil end
  return out
end

-- Inline code that is exactly an identifier is kept whole as well.
local function protect_code(code)
  if not FORMAT:match("latex") then return nil end
  local t = code.text
  if t:match("^U%-[%w%-]*%w$") or t:match("^C%-[%w%-]*%-%d%d%d+$") or t:match("^M%d%d$") then
    return pandoc.RawInline("latex", "\\mbox{\\texttt{" .. t .. "}}")
  end
  return nil
end

function Pandoc(doc)
  local v = doc.meta.volume
  if v then volume = pandoc.utils.stringify(v) end
  if volume and not TITLES[volume] then die("unknown volume " .. volume) end
  doc = doc:walk({
    Inlines = rewrite_inlines,
    CodeBlock = code_block,
    Table = style_table,
  })
  -- Whole-ID code first (before inline_code adds break points), then text.
  return doc:walk({ Code = protect_code }):walk({ Code = inline_code }):walk({ Str = protect_ids })
end
