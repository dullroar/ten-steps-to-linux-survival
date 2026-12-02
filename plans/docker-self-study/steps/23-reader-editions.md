---
id: 23-reader-editions
status: blocked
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
evidence: "Gate (make companions && python3 course/publishing/check_editions.py && python3 exercises/linux/check_book.py), run 2026-12-02 with the TeX Live bin directory on PATH: make companions up to date; check_editions.py: ok, six artifacts, fresh scratch build equals the shipped editions, rebuild probes pass; check_book.py: FAILS with 2 problems, both PRE-EXISTING and independent of this step (the same two fail on a build from the unmodified HEAD Step-1.md, 223 pages): the Try it markers at Step07.md:116 ('dig asks a DNS server') and Step08.md:156 ('take one plain snapshot') straddle a PDF page break that carries a links-as-notes footnote, and check_book unpage() drops page numbers and running heads but not footnote text. Step-1.md cannot move them (chapters start on a new page); a Makefile test with raggedbottom did not either. Needs an owner decision (edit those two paragraphs, change the protected check, or change the book PDF layout). Other checks: course/check.py all ok; course/test_check.py 54 tests OK; scripts/check_context.py ok; check_editions.py --self-test 11 tests OK; coverage check.py audit all ok (1158 rows); check_inventory.py ok (283); docker.sh check start PASS (106 rows). Artifacts (pages, bytes): build/pdf/TenStepsToLinuxSurvivalStudyGuide.pdf 260 pages 558433; build/epub/TenStepsToLinuxSurvivalStudyGuide.epub 366254; build/pdf/TenStepsToLinuxSurvivalCurriculum.pdf 36 pages 133989; build/epub/TenStepsToLinuxSurvivalCurriculum.epub 189025; book build/pdf/TenStepsToLinuxSurvival.pdf 223 pages and book EPUB/HTML/Markdown/README rebuilt. Rendered pages inspected (pdftoppm): guide title page and contents (pdf p.2, 4), front matter (p.7-8), a unit trace with ssh output (p.18), unit with cat output (p.57), uname line wrapped with arrow (p.11), smbclient lines wrapped (p.189); curriculum contents (p.3), opening and Audience (p.6), module M12 (p.18), evidence log table (p.31), tasks code (p.34), rubric follow-up table (p.36); a reflowed EPUB unit chapter and the evidence table rendered with weasyprint at 4 in x 6.5 in. Fixes: code blocks wrap with a marked continuation (fvextra) at 8 pt; running head overprinted (long chapter title) so only the chapter title is kept; italic emphasis was lost because DejaVu Serif has no italic here (slanted copy); table columns sized by content (a 5-column table overflowed 94 pt); long inline code and file names break after punctuation; three-digit page numbers overflowed the contents list; book stylesheet min-width on pre in EPUB overridden; nested quotes in printed section names. Remaining: overfull boxes of at most 2.7 pt in two paragraphs and one heading of the guide PDF; on a 4 in wide EPUB page the 5-column evidence table breaks two words mid-word; EPUB layout checked with weasyprint and file inspection, not a real reader. Step-1.md gets a pointer paragraph (Docker quick start, launcher commands, both companions); start.tsv: cur_loc lines after 100 shifted by 12 and rows C-Step-1-020 and C-Step-1-021 (host-bootstrap) added."
---

# Build and link the three PDF and EPUB volumes

Use the existing Make/Pandoc conventions and license/credit information from this book. Add a `companions` target and include the companion editions in the documented full build. Give each volume separate metadata, ordered inputs and title. Add a short pointer in the introduction to the Docker quick start and all companion downloads. Put host bootstrap directions in prose or a clearly labeled host block. Regenerate README through Make. Keep chapter and slide build behavior intact. Generate and track the published outputs listed in R6 and any existing generated book artifacts affected by the introduction edit. Keep intermediates out except where this repository already tracks one.

Implement a clean scratch build and inspection in `course/publishing/check_editions.py`. Check six distinct files, real PDF text/pages and EPUB spine/content, metadata, expected unit order, navigation/TOC, example commands and capstone. Check output and source links, including links between separate volumes for a download-only reader. Compare fresh builds with shipped editions semantically where timestamps vary. Exercise rebuild dependencies by changing a guide source in scratch. Inspect representative rendered pages and a reflowed chapter for clipped code, bad wrapping and illegible tables. Record pages, headings and fix any issue before accepting.

## Resume notes

Record the last verified result and the next action here if interrupted.

Last result 2026-12-02: everything in this step is built and checked except the protected check_book.py, which fails on two Try it markers that straddle a PDF page break with a footnote (pre-existing, see evidence). Next action: the owner decides how to fix those two markers, then rerun the gate and set the status to done.
