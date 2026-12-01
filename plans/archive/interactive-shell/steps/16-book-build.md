---
id: 16-book-build
status: done
depends_on: [04-intro, 05-shell, 06-files, 07-find, 08-grep, 09-pipes, 10-vi, 11-network, 12-process, 13-help, 14-scripts, 15-appendix]
touches:
  - Makefile
  - header.tex
  - before.tex
  - after.tex
  - indexstyle.ist
  - .gitignore
  - README.md
  - build/*
  - Slides*.md
  - exercises/linux/check_book.py
lane: none
gate: python3 exercises/linux/check_book.py
requirements: [R1, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:02:36Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Regenerate and inspect the reader editions

Build from the modular inputs in a temporary checkout using the project Makefile. Force fresh Markdown, HTML, EPUB, PDF and Beamer builds. Address existing build obstacles encountered, including the PDF recipe's missing indexstyle.ist input. Preserve the intended index, code highlighting and slide format, and retain optional historical outputs. Update tracked reader editions through the build. Keep slide edits limited to a broken example shared with the book.

Add a check that forces fresh targets in scratch space, compares generated README to the Markdown edition, checks unique chapter/exercise markers and resolves exercise/asset references in each output's distribution context. Provide printable commands and expected observations in standalone formats. Inspect a representative exercise in HTML and PDF. A missing tool, stale binary or failed required target cannot count as a pass.

## Resume notes

### 2026-12-01 - done

Tools: PATH set to the user TeX Live 2026 (scheme-medium), `/usr/bin`; pandoc 3.1.3, GNU make, xelatex, makeindex, pdftotext.

Makefile changes for pandoc 3.1: `--latex-engine=xelatex` became `--pdf-engine=$(PDF_ENGINE)`; `--to=markdown_github` became `--to=gfm-footnotes` (plain `gfm` writes `[^1]:` footnote definitions, which `scripts/check_links.py` reads as broken links in README.md; `gfm-footnotes` keeps the old `[1] text` form); `--no-tex-ligatures` removed (no longer exists); `--self-contained` became `--embed-resources`. The PDF recipe no longer copies `indexstyle.ist` into `build/pdf` (makeindex reads it from the root). New `indexstyle.ist` (centered bold group headings, dotted leaders); `.gitignore` gained `!indexstyle.ist` because `*.ist` is ignored. New `MONOFONT` variable defaults to DejaVu Sans Mono: the installed Ubuntu Mono is a variable font and xdvipdfmx aborts with "Invalid font" on it (override with `MONOFONT="Ubuntu Mono"` where a static copy exists). `.PHONY` now lists `markdown`, `beamer`, `slides`, `debug`. Kept: `--no-highlight` for HTML, EPUB and Markdown, `tango` for the PDF, makeindex index, Beamer Hannover 16:9, KindleGen line (failure ignored; the tracked `.mobi` was not rebuilt because KindleGen is absent).

Extra TeX Live packages installed with tlmgr: `placeins`, `tocloft`, `tocbibind` (`caption`, `float`, `flafter`, `framed`, `fancyhdr` were already present).

Rebuilt tracked editions with `make -B markdown html epub pdf beamer`; README.md was refreshed from the Markdown edition. All five targets build. PDF is 189 pages, Beamer 297 pages (same as before); the PDF index has 1281 entries.

Gate: `python3 exercises/linux/check_book.py` exits 0 (about 20 s). It copies tracked and unignored files except `build/` and `reveal.js/` to a temporary directory, runs `make -B` for the five targets, and checks: required tools and pandoc 3 or newer; README equals the Markdown edition and the tracked README, Markdown, HTML, EPUB (members except `.opf` and `.ncx`), PDF and Beamer text; 14 unique chapter headings; 87 unique `Try it` markers (first 16 words including the command block) and 63 `Check:` lines appear the same number of times in README, Markdown, HTML, EPUB and PDF text; the PDF index file exists; images, stylesheet and links resolve in the repository (README, Markdown), `build/html` and the EPUB archive; no HTML or EPUB link points at `exercises/` or `samples/`; every `exercises/linux/` and `samples/` path named in a chapter exists. The worktree stays clean. Negative runs: with a PATH lacking `xelatex` it fails, and with a modified README it fails.

Inspection of `Try it: count the processors on your system` (Step08): HTML shows the paragraph, a `<pre class="bash">` block with `$ grep -c '^processor' /proc/cpuinfo`, and the `Check:` line. The PDF text (pdftotext) shows the same three parts; the lead sentence is at the foot of page 154 and the command block starts the next page.

Known limits: the `.mobi` cannot be checked or rebuilt without KindleGen. PDF and EPUB are compared by text and members, not by bytes, because they embed build times. Chapter files were not changed.
