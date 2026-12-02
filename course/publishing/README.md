# Publishing the study guide and the curriculum

Run me when: you change the study guide, the curriculum, the companion rules in the Makefile or a file in this folder, or you must rebuild the shipped PDF and EPUB volumes.

Three volumes go together: the book *Ten Steps to Linux Survival*, *Ten Steps to Linux Survival Study Guide* and *Ten Steps to Linux Survival Curriculum*. The book has its own build and check (`exercises/linux/check_book.py`). This folder builds and checks the two companions. Each companion is published as a PDF in `build/pdf/` and an EPUB in `build/epub/`, with the names `TenStepsToLinuxSurvivalStudyGuide` and `TenStepsToLinuxSurvivalCurriculum`. All six files are tracked.

## Build

Run from the repository root. `xelatex` must be on `PATH` (it is not needed for the EPUB files).

```sh
make companions      # both volumes, PDF and EPUB
make guide           # the study guide only
make curriculum      # the curriculum only
make all             # the full build: Markdown, book, slides and companions
```

Each volume has its own inputs, in this order:

| Volume | Inputs |
| --- | --- |
| Study guide | `metadata.yaml`, `studyguide.yaml`, `course/study-guide/front-matter.md`, then `start`, `files`, `search`, `editor`, `network`, `operations`, `admin` in `course/study-guide/` |
| Curriculum | `metadata.yaml`, `curriculum.yaml`, `curriculum-front.md`, then `course/curriculum.md` |

Pandoc takes the last value of a metadata key. So `metadata.yaml` (the book's author, rights, language and subject) comes first, and the volume's own YAML file sets its title, subtitle, date and description. The PDF uses the same engine, class, page size and fonts as the book. Two small differences: one-sided pages (no blank versos), and a slanted copy of DejaVu Serif for emphasis, because the family often has no italic installed. The EPUB uses `companion.css` to wrap code and tables.

The PDF is built in `build/pdf/work-*`, which the Makefile removes after a good build. Only the two PDFs and two EPUBs stay. The book's own `.tex` is tracked for historical reasons; the companions' is not.

## Links between the volumes

The sources link with relative Markdown links. These work in the repository and are checked by `course/check.py`. A built volume holds one file, so `links.lua` (a Pandoc Lua filter) rewrites every link:

| Source link | Printed in the volume |
| --- | --- |
| Same volume, with an anchor (`start.md#u-step-1`) | An internal link (PDF and EPUB). The filter stops the build if the anchor does not exist. |
| Into the book (`../../Step02.md#looking-at-files`) | *Ten Steps to Linux Survival*, section "Looking at Files" |
| Into the study guide (`study-guide/files.md#u-step02`) | *Ten Steps to Linux Survival Study Guide*, unit U-Step02 |
| Into the curriculum (`../curriculum.md#m05`) | *Ten Steps to Linux Survival Curriculum*, module M05 |
| Into another volume as a whole (`../curriculum.md`) | The words of the link, then the volume title in parentheses |
| `http`, `https`, `mailto` | Unchanged (a PDF prints the address as a footnote) |
| Anything else relative | The build stops with a message |

The volume title is printed once for each paragraph or list: later links in the same paragraph give only the section, unit or module name. A section name is the heading as the book prints it. The unit and module IDs are the stable names that each unit or module prints in its heading. The front matter of each companion names the three volumes and their file names, and gives the repository address and the launcher command, so a reader who has only one PDF or EPUB can find the rest.

The filter also sets code blocks in the PDF in a shaded, wrapping environment (a small arrow starts a continued line), gives table columns widths that follow their content, and lets long inline code break after `/`, `.`, `-`, `=`, `:` and `,`.

## Check

```sh
python3 course/publishing/check_editions.py              # the full check, under a minute
python3 course/publishing/check_editions.py --self-test  # tests of the check
```

The check builds all volumes in a temporary folder and checks them as described in its header. Exit status: 0 pass, 1 a problem, 2 it cannot run (a tool is missing). When it says a shipped file is stale, run `make companions` and commit the result. The self-test proves that the check catches a missing artifact, a stale shipped edition, a wrong unit order, a dead EPUB link and a dead PDF link.

Rendering is not fully checkable by a program. After a change to the LaTeX, CSS or filter, render pages with `pdftoppm -r 80 -png -f N -l N FILE.pdf PREFIX` and look at a page with a long code block, a table, a unit trace with output, the contents list and the title page.
