---
id: 23-reader-editions
status: pending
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Build and link the three PDF and EPUB volumes

Use the existing Make/Pandoc conventions and license/credit information from this book. Add a `companions` target and include the companion editions in the documented full build. Give each volume separate metadata, ordered inputs and title. Add a short pointer in the introduction to the Docker quick start and all companion downloads. Put host bootstrap directions in prose or a clearly labeled host block. Regenerate README through Make. Keep chapter and slide build behavior intact. Generate and track the published outputs listed in R6 and any existing generated book artifacts affected by the introduction edit. Keep intermediates out except where this repository already tracks one.

Implement a clean scratch build and inspection in `course/publishing/check_editions.py`. Check six distinct files, real PDF text/pages and EPUB spine/content, metadata, expected unit order, navigation/TOC, example commands and capstone. Check output and source links, including links between separate volumes for a download-only reader. Compare fresh builds with shipped editions semantically where timestamps vary. Exercise rebuild dependencies by changing a guide source in scratch. Inspect representative rendered pages and a reflowed chapter for clipped code, bad wrapping and illegible tables. Record pages, headings and fix any issue before accepting.

## Resume notes

Record the last verified result and the next action here if interrupted.
