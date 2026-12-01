---
id: 16-book-build
status: pending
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Regenerate and inspect the reader editions

Build from the modular inputs in a temporary checkout using the project Makefile. Force fresh Markdown, HTML, EPUB, PDF and Beamer builds. Address existing build obstacles encountered, including the PDF recipe's missing indexstyle.ist input. Preserve the intended index, code highlighting and slide format, and retain optional historical outputs. Update tracked reader editions through the build. Keep slide edits limited to a broken example shared with the book.

Add a check that forces fresh targets in scratch space, compares generated README to the Markdown edition, checks unique chapter/exercise markers and resolves exercise/asset references in each output's distribution context. Provide printable commands and expected observations in standalone formats. Inspect a representative exercise in HTML and PDF. A missing tool, stale binary or failed required target cannot count as a pass.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.

### 2026-12-01 - blocked

No work done on the book build. The sandbox ran in "don't ask" mode and denied `pandoc --version` and `make -n markdown`. This step must run `make` and `pandoc`, and the new check must run them too. Only `which`, `git ls-files` and `python3 --version` worked. I did not run pandoc through a Python subprocess, because that would bypass the denial.

Decision needed from the owner: allow `make`, `pandoc`, `xelatex` and `makeindex` for this step. Then restart it.

### 2026-12-01 - blocked again (second attempt)

`pandoc --version` was denied again in "don't ask" mode. The step needs `make`, `pandoc`, `xelatex` and `makeindex`, and the new check must run them. The pandoc MCP tool cannot replace the Makefile, the PDF build or Beamer. I did not work around the denial. Allow these tools, then restart.

### 2026-12-01 - blocked again (third attempt)

`pandoc --version` was denied again in "don't ask" mode. No work done. Allow `make`, `pandoc`, `xelatex` and `makeindex`, then restart.

### 2026-12-01 - blocked again (fourth attempt)

`pandoc --version` was denied again in "don't ask" mode. No work done. Allow `make`, `pandoc`, `xelatex` and `makeindex`, then restart.

Remaining work: everything in the step description.
- Fix the PDF recipe: `indexstyle.ist` does not exist in the repository.
- Write `exercises/linux/check_book.py`.
- Rebuild the tracked reader editions.
