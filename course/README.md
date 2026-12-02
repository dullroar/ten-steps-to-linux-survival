# Course contract: study guide and curriculum

This folder holds the handwritten study guide and the self-study curriculum for *Ten Steps to Linux Survival*. `check.py` checks their source. `test_check.py` tests the checker. Python 3 standard library only.

Run me when: you write or edit a study guide file, the curriculum, a chapter heading that they link to, or a coverage catalog shard.

## Files

| File | Purpose |
| --- | --- |
| `study-guide/GROUP.md` | One guide file per group, with one unit per instructional chapter. GROUP is `start`, `files`, `search`, `editor`, `network`, `operations` or `admin`. |
| `curriculum.md` | The route through the units, the evidence log and the capstone. |
| `check.py` | The checks. |
| `test_check.py` | Tests with miniature valid and broken fixtures. |

The three volumes have fixed names, and every file must use them in text, so a reader of one PDF or EPUB can find the other two without links:

- *Ten Steps to Linux Survival* (the book)
- *Ten Steps to Linux Survival Study Guide*
- *Ten Steps to Linux Survival Curriculum*

## Run the checks

Run from the repository root.

```sh
python3 course/check.py guide files      # one group
python3 course/check.py guide all        # every group
python3 course/check.py curriculum
python3 course/check.py all              # all groups and the curriculum
python3 course/test_check.py             # the tests
```

Exit status follows the coverage checker: 0 all checks pass, 1 a problem (each prints as `FAIL [scope] message`), 2 the check cannot run (unknown group, missing catalog shard, missing chapter source). `all` fails when any guide file or the curriculum is missing. The options `--root DIR` and `--catalog-dir DIR` point the checker at another tree; the tests use them.

The checker reads sources only: chapter files, catalog shards and the course files. It never opens built files, and a link into `build/` fails. **A passing check proves structure, links, headings and coverage mapping. It does not run a printed command.** Every command that the guide or curriculum prints still needs execution in the chapter lab (`bash exercises/linux/env/docker.sh check GROUP`) or in the final walkthrough, and the author records that result as evidence in the step file.

## Groups and sources

| Group | Chapter sources | Unit required for |
| --- | --- | --- |
| start | `Step-1.md`, `Step00.md`, `Step01.md`, `Colophon.md` | `Step-1` and `Step00` (orientation), `Step01` |
| files | `Step02.md` | `Step02` |
| search | `Step03.md`, `Step04.md`, `Step05.md` | each |
| editor | `Step06.md` | `Step06` |
| network | `Step07.md` | `Step07` |
| operations | `Step08.md`, `Step09.md` | each |
| admin | `Step10.md`, `Appendices.md` | `Step10`, and appendix practice |

**Colophon.** It records the tools that produced the book. It teaches no skill, so it needs no unit of its own. It has one bound catalog row (the `uname -rv` command). The coverage rule below still applies to that row: map it from a `start` unit, for example the orientation unit that teaches `uname`. A unit may also link to `Colophon.md` if an author wants one.

**Appendices.** `Appendices.md` is one source with a cheat sheet and worked examples. It needs a unit. At least one unit whose Book link targets `Appendices.md` must link to the `Examples` heading or a heading under it, so that the appendix practice is taught and not only the reference tables. All bound `Appendices` rows are mapped like any other.

## Study guide file

A guide file starts with one level-1 heading, a navigation paragraph and the units. The navigation paragraph names the book and the curriculum volume and links to `../curriculum.md`. Other level-2 headings (for example "How to use this guide") are allowed if they do not start with `Unit `.

### Unit syntax

A unit is a level-2 heading and these labeled fields. A field starts on a line that begins with `**Label:**` and runs to the next label or the next heading. Every field must be present and not empty.

| Field | Content |
| --- | --- |
| `Book` | Exactly one link. The link text is a heading of the unit's chapter, exactly as the chapter prints it. The link target is `../../FILE.md#anchor`. The line also names *Ten Steps to Linux Survival*. The chapter must belong to the group. |
| `Objective` | What the learner can observe or do. |
| `Lab` | A `Directory:` line (the starting directory) and at least one `*Container Bash:*` block. Show the host command that gets the learner there in a `*Host shell:*` block. |
| `Predict` | What the learner writes down before running. |
| `Trace` | At least one fenced worked example and at least one coverage ID. |
| `Vary` | A fenced variation or intended failure. |
| `Expect` | The expected result or error of the variation. |
| `Diagnose` | What to check if the result differs. |
| `Reset` | The command that restores the starting state. |
| `Check` | A question with an `Answer:` line, or a task with an `Evidence:` line. |
| `Covers` | A compact index of the catalog rows that the unit teaches (see below). |

Every fenced block in a unit needs a label line before it: `*Host shell:*` (commands typed on the learner's own machine), `*Container Bash:*` (commands typed at the Bash prompt inside the lab) or `*Output:*` (what the learner should see). Put a blank line between the label line and the fence. A `Container Bash` block must not contain a `docker` command, because that command runs on the host.

### Unit and anchor names

- Unit ID: `U-STEM`, where STEM is the chapter file name without `.md`: `U-Step-1`, `U-Step00`, `U-Step02`, `U-Appendices`. For a second unit in one chapter add a lowercase suffix: `U-Step01-pipes`.
- Anchor: the unit ID in lowercase, written as an explicit Pandoc attribute: `{#u-step02}`. Never rely on a generated anchor.
- Never rename or reuse an ID. Other files and a reader's notes point at it. A reader of a PDF or EPUB finds a unit by its ID in the heading, because the heading prints `Unit U-Step02`.
- Cross-volume pointers use names, not file paths: the book chapter heading, the unit ID, the module ID. Source links such as `../../Step02.md#anchor` serve the repository and the check; the printed name serves the offline reader.

### Coverage IDs and mapping

Cite catalog IDs exactly as the shard prints them, for example `C-Step02-014`. A range is two IDs of the same chapter joined by two dots: `C-Step02-014..C-Step02-020`. A range stands for every shard row of that chapter whose number lies between the two ends, inclusive. Both ends must exist. Put the IDs anywhere in the unit; `Covers` holds the compact index and `Trace` holds the worked ones.

The checker computes the mapping as follows. It reads `exercises/linux/coverage/catalog/GROUP.tsv` and collects every row whose kind is `exercise`, `error`, `script`, `keys`, `variation` or `check` (the bound kinds). It collects every ID and range cited in all the units of the group, and fails for each bound row that no unit cites. An ID that is not in the shard fails as unknown. An ID of a chapter that the group does not own fails as out-of-group. Rows of other kinds (`output`, `narrative` and so on) need no mapping, and a range may pass over them.

### Smallest valid unit

The tests extract this block and check it, so it stays valid. The tilde fence on the outside only protects the inner fences here; do not copy the outer fence.

~~~~markdown
## Unit U-Step02: File Under "Directories" {#u-step02}

**Book:** *Ten Steps to Linux Survival*, [File Under "Directories"](../../Step02.md#file-under-directories)

**Objective:** List the root directory and find `etc` and `usr` in it.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell
```

*Container Bash:*

```sh
cd ~/practice
```

**Predict:** Write down which of `etc` and `usr` you expect to see.

**Trace:** Covers C-Step02-001.

*Container Bash:*

```sh
ls / | grep -x -e etc -e usr
```

*Output:*

```text
etc
usr
```

**Vary:** Search for a name that does not exist.

*Container Bash:*

```sh
ls / | grep -x nothing-here
```

**Expect:** No output, and the exit status of `grep` is 1.

**Diagnose:** If `ls` says "No such file or directory", you are not in the container; start it from the host.

**Reset:** Type `exit`, then start the lab again with the host command above.

**Check:** Which two names did `grep` print? Answer: `etc` and `usr`.

**Covers:** C-Step02-001..C-Step02-004
~~~~

## Curriculum file

`curriculum.md` has one level-1 heading and these level-2 sections, with exactly these titles: "Audience and prerequisites", "Outcomes", "Route", "Evidence log", "Capstone". It names the book and the study guide volume (*Ten Steps to Linux Survival Study Guide*) in its text.

**Route.** Each module is a level-3 heading inside "Route": `### Module M01: Title {#m01}`. Number modules M01, M02, ... in order, with the anchor in lowercase. Together the modules must read orientation (`Step-1`, `Step00`), `Step01` to `Step10` and `Appendices`, in book order, and must use every guide unit. Fields (all required, none empty):

| Field | Content |
| --- | --- |
| `Prerequisites` | Earlier modules, or "None". |
| `Time` | An estimate such as `90 minutes` or `2 hours`. |
| `Read` | Links to book headings, `[Heading](../FILE.md#anchor)`, exactly as in a unit's `Book` field. |
| `Guide` | Links to units: `[U-Step02](study-guide/files.md#u-step02)`. The text holds the unit ID, the file is the unit's group file, the anchor is the lowercase ID. |
| `Lab` | The lab action: a `*Container Bash:*` block, or catalog IDs that exist. |
| `Checkpoint` | The test that shows mastery. |
| `Remediation` | What to revisit if the checkpoint fails. |
| `Evidence` | What to save in the evidence log. |

**Evidence log.** A table with at least the columns Prediction and Observed, a line "Filled example" and one fully filled row.

**Capstone.** Two level-3 subsections, "Expected artifacts" (a list or table) and "Rubric". The rubric is a table with the columns Criterion and Points, at least three criteria, and a line `Passing score: N`.

### Smallest valid module

The tests put this block into a valid curriculum and check it. As above, do not copy the outer fence.

~~~~markdown
### Module M01: Find your way around {#m01}

**Prerequisites:** None.

**Time:** 90 minutes.

**Read:** [File Under "Directories"](../Step02.md#file-under-directories)

**Guide:** [U-Step02](study-guide/files.md#u-step02) (*Ten Steps to Linux Survival Study Guide*)

**Lab:**

*Container Bash:*

```sh
ls / | grep -x -e etc -e usr
```

**Checkpoint:** You can name the two directories without looking.

**Remediation:** Repeat unit U-Step02 and its variation.

**Evidence:** One line in the evidence log with your prediction and what you saw.
~~~~

## Links and navigation

The checker resolves every relative link in a guide file and in the curriculum: the file must exist and an anchor must be a heading id of that Markdown file (an explicit `{#id}` or the Pandoc id of the heading). External links are not fetched. A link into `build/` fails, so navigation never depends on a built file. Every guide file must link `../curriculum.md`. Guide steps run before the curriculum is written, so `check.py guide GROUP` (and `guide all`) prints a NOTE and does not fail when that link's target, exactly `course/curriculum.md`, does not exist yet; every other unresolved link or anchor still fails, and an anchor into the curriculum is checked once the file exists. `check.py curriculum` fails while the file is missing, and `check.py all` resolves every guide-to-curriculum link in full, so the release gate loses nothing. Book to guide and curriculum navigation is the book's job (the publishing step adds it); the guide and curriculum point back with the volume names and source links above.

## Pandoc compatibility

Write plain Pandoc Markdown that the repository build already handles: ATX headings, explicit `{#id}` attributes, fenced blocks with a language word, pipe tables. Use no raw LaTeX, so the guide and the curriculum can later be built to PDF and EPUB as separate volumes without restructuring: each file is one input, its level-1 heading is the volume part title and its units are sections.
