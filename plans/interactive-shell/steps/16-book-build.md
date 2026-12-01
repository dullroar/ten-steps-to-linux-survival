---
id: 16-book-build
status: blocked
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
