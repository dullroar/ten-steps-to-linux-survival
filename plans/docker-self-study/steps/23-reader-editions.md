---
id: 23-reader-editions
status: done
depends_on: [22-curriculum]
touches:
  - Makefile
  - Step-1.md
  - course/study-guide/front-matter.md
  - course/publishing/*
  - README.md
  - build/pdf/*
  - build/epub/*
  - build/markdown/*
  - build/html/*
lane: none
gate: make companions && python3 course/publishing/check_editions.py && python3 exercises/linux/check_book.py
requirements: [R4, R5, R6]
claimed_by: "implementer"
claimed_at: "2026-12-02"
evidence: "Gate (make companions && python3 course/publishing/check_editions.py && python3 exercises/linux/check_book.py), 2026-12-02, TeX Live on PATH: exit 0; check_editions ok (six artifacts, fresh scratch build equals shipped, rebuild probes pass); check_book: book build check passed. Two Try it markers (Step07.md 'dig asks', Step08.md 'take one plain snapshot') straddled a PDF page break with a footnote (a consequence of the lab edits, not of this step). Fixed by a layout-only raw LaTeX inline hint, dropped in EPUB, HTML, Markdown and README (verified): a needspace-like test that starts a new page when fewer than 7 baselines remain (raw inline latex: par, ifdim dimexpr pagegoal minus pagetotal less than 7 baselineskip, ifdim pagegoal less than maxdimen, vfil penalty -10000). In Step07.md it is its own paragraph before the Try it paragraph (2 lines added, network.tsv cur_loc shifted +2 for Step07 rows after line 115); in Step08.md it ends the Note line before the Try it paragraph (no line change). Other checks: course/check.py all ok; course/test_check.py 54 OK; check_context ok; check_editions --self-test 11 OK; coverage audit all ok (1158 rows); check_inventory ok (283); docker.sh check start, network and operations PASS. Artifacts (pages, bytes): book PDF 223 pages 823715, book EPUB 423475; study guide PDF 260 pages 558433, EPUB 366254; curriculum PDF 36 pages 133989, EPUB 189025. Rendered pages inspected: guide title, contents, front matter, ssh trace, cat output, wrapped uname and smbclient lines; curriculum contents, opening, module M12, evidence table, task code, rubric tables; a reflowed EPUB chapter and the evidence table (weasyprint at 4 in). Fixes: wrapping shaded code blocks, running head, slanted emphasis, content-sized table columns, breakable inline code, wider contents page numbers, EPUB pre min-width override, nested quotes. Remaining: overfull boxes up to 2.7 pt in the guide PDF; at 4 in width the 5-column EPUB table breaks two words; EPUB checked with weasyprint, not a real reader. Step-1.md pointer paragraph; start.tsv cur_loc shifted +12 after line 100 plus host-bootstrap rows C-Step-1-020 and C-Step-1-021.

Addendum 2026-12-02 (identifier line breaks): the final walkthrough found unit IDs breaking after a hyphen at a line end in the companion PDFs. Fix in course/publishing/links.lua (LaTeX output only): unit IDs, module IDs and coverage IDs in text and inline code are wrapped in an unbreakable box; a coverage range may break only at the two dots. header-companion.tex: emergencystretch 8em and tolerance 1500 so the unbreakable IDs leave no overfull line (the guide PDF now has none; before it had up to 2.7 pt). check_editions.py now fails when extracted PDF text shows a split identifier (the previous shipped PDFs had 13 in the curriculum and 19 in the guide; the new ones have 0); self-test has 12 tests, all OK. Rendered pages inspected: curriculum p.25 (Guide and Lab fields; one loose justified line in the M22 Guide list, no overflow) and guide p.102 (Covers field and Trace IDs). No source of the published volumes changed since the last build (the intervening commits touched env, labs, exercises/linux/README.md and plan records only); all six editions were rebuilt through Make anyway. Gate exit 0 (check_editions ok, check_book passed); course/check.py all ok; check_context ok. Page counts unchanged (book 223, guide 260, curriculum 36). Bytes: book PDF 823715, book EPUB 423478, guide PDF 558166, guide EPUB 366256, curriculum PDF 133871, curriculum EPUB 189026."
---

# Build and link the three PDF and EPUB volumes

Use the existing Make/Pandoc conventions and license/credit information from this book. Add a `companions` target and include the companion editions in the documented full build. Give each volume separate metadata, ordered inputs and title. Add a short pointer in the introduction to the Docker quick start and all companion downloads. Put host bootstrap directions in prose or a clearly labeled host block. Regenerate README through Make. Keep chapter and slide build behavior intact. Generate and track the published outputs listed in R6 and any existing generated book artifacts affected by the introduction edit. Keep intermediates out except where this repository already tracks one.

Implement a clean scratch build and inspection in `course/publishing/check_editions.py`. Check six distinct files, real PDF text/pages and EPUB spine/content, metadata, expected unit order, navigation/TOC, example commands and capstone. Check output and source links, including links between separate volumes for a download-only reader. Compare fresh builds with shipped editions semantically where timestamps vary. Exercise rebuild dependencies by changing a guide source in scratch. Inspect representative rendered pages and a reflowed chapter for clipped code, bad wrapping and illegible tables. Record pages, headings and fix any issue before accepting.

## Resume notes

Record the last verified result and the next action here if interrupted.

Last result 2026-12-02: all checks pass; step complete.
