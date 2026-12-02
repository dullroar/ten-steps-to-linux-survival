# Coverage contract

This folder defines how a printed Linux example earns a passing result. It owns `check.py` (the checker), `test_check.py` (its tests) and, later, the catalog shards `catalog/GROUP.tsv`. The older `../inventory.tsv`, `../check_inventory.py` and `../verify.py` stay as regression checks. They describe commit `8fa3620`. This contract audits the book at baseline `b30be8b` and at its current text.

The contract has three parts. The **catalog** says what the book asks the reader to do. A **replay** (labs, in `../labs/GROUP/`) does it in the reader image. The **report** says what happened. `check.py audit` proves that the catalog is complete. `check.py results` proves that every action in the catalog has a real, passing result.

Python 3 standard library only. Run me when: you write a catalog shard, edit a chapter, write a replay, or review the plan.

## Commands

| Command | Where | Needs |
| --- | --- | --- |
| `check.py audit GROUP` | host | the shard, the current chapters, `../inventory.tsv`, Git history with `b30be8b` |
| `check.py audit all` | host | all seven shards |
| `check.py results GROUP REPORT` | host or reader image | the shard, the current chapters, `../inventory.tsv`, the report. No Git. |
| `check.py results all REPORT` | host or reader image | all seven shards |
| `check.py candidates GROUP` | host | the current chapters. Prints a worksheet of locators. |

Options: `--catalog-dir DIR` (default `catalog/` here), `--book-dir DIR` (default the repository root), `--inventory FILE`, `--baseline-ref REF` (default `b30be8b`), `--baseline-dir DIR` (read baseline files from a folder, for tests).

`audit` finds its candidates in the book sources. It never reads `../cases/` or `../labs/`. A case that exists cannot hide a row that is missing, and a missing case does not hide a row.

Exit status:

| Code | Meaning |
| --- | --- |
| 0 | Every check passed. |
| 1 | A coverage or result problem. Each problem prints as `FAIL [group] message`. |
| 2 | The check cannot run: unknown group, missing shard (`audit GROUP` fails when its shard is missing, `audit all` when any of the seven is missing), missing chapter, no Git history, missing or unreadable report, report header without the required columns. Print `CANNOT RUN: reason`. |

## Groups and source partitions

These names and partitions come from `plans/archive/docker-self-study/plan.md`. Slides are outside the scope.

| Group | Chapter sources | Legacy case groups |
| --- | --- | --- |
| `start` | `Step-1.md`, `Step00.md`, `Step01.md`, `Colophon.md` | intro, shell |
| `files` | `Step02.md` | files |
| `search` | `Step03.md`, `Step04.md`, `Step05.md` | find, grep, pipes |
| `editor` | `Step06.md` | vi |
| `network` | `Step07.md` | network |
| `operations` | `Step08.md`, `Step09.md` | process, help |
| `admin` | `Step10.md`, `Appendices.md` | scripts, appendix |

A row may name only a source of its own group.

## Catalog shard: `catalog/GROUP.tsv`

One tab-separated file for each group. The first line is exactly this header. Use no quoting. A cell holds no tab or newline. Use `-` for a cell that has no value. Row order is the order of the scenario: rows of the same scenario run in file order.

| # | Column | Meaning |
| --- | --- | --- |
| 1 | `id` | Stable ID, `C-STEM-NNN` (see the next section). |
| 2 | `legacy` | Space-separated IDs from `../inventory.tsv` (for example `Step07-b03`), or `-`. |
| 3 | `base_loc` | Locator in the baseline text of `b30be8b`, or `new` (text added after the baseline). |
| 4 | `cur_loc` | Locator in the current text, or `-` (only for kind `removed`). |
| 5 | `anchor` | A literal piece of the source line (see Locators). |
| 6 | `heading` | The chapter heading. For people. Not checked. |
| 7 | `kind` | The disposition (see Dispositions). |
| 8 | `action` | The exact command, script file or keys the reader types. |
| 9 | `start_state` | Directory, user and filesystem state before the action. |
| 10 | `tools` | Fixtures, services and tools the action needs, or `none`. For kind `platform-excluded`, the platform name. |
| 11 | `expected_status` | `0`, `1` to `255`, `nonzero` or `n/a`. |
| 12 | `observable` | What a replay must observe: stdout, stderr, a file, a state change, a protocol exchange or a screen. For an error, name the diagnostic. |
| 13 | `binding` | The replay scenario, `GROUP/NAME` (or `legacy:GROUP/NAME` for a case under `../cases/`). `-` until integration. |
| 14 | `reason` | Why the row is not executable, or the adaptation (see Dispositions). |

### IDs

A row ID is `C-STEM-NNN`: `C-` plus the chapter stem of the row's file (`Step07`, `Step-1`, `Appendices`) plus a number of three or more digits. Examples: `C-Step07-014`, `C-Appendices-102`.

- Number rows 001, 002, ... in source order the first time you audit a chapter. After that, an ID is permanent. Never renumber, never reuse an ID. A new row takes the next unused number, even if it sits in the middle of the chapter.
- The ID does not contain a line number. Line numbers move; the ID stays.
- Link each legacy inventory entry of your sources: write its ID in `legacy`. One row may carry several legacy IDs, and several rows may carry the same legacy ID (a legacy block that you split). The audit fails for a legacy entry of your sources that no row links, for an unknown legacy ID, and for a legacy ID that belongs to another file.
- A new ID is unique within the shard. The audit fails for a duplicate ID and for a duplicate locator.

### Locators

A locator is `FILE.md:S#TAG` or `FILE.md:S-E#TAG`. `S` and `E` are 1-based line numbers, `E` is optional (default `S`). `base_loc` counts lines of `git show b30be8b:FILE.md`. `cur_loc` counts lines of the chapter now. Both use the same format. Tags:

| Tag | Where it points | `S` is |
| --- | --- | --- |
| `fence` | a fenced code block | the line of the opening fence (give `S` only, or `S-E` with `E` the closing fence) |
| `cmd` | one prompted command line inside a fence, with its `\` continuation lines | the line where the command starts (`E` is its last line) |
| `try` | an inline `**Try it:**` marker | the line that has the marker |
| `check` | an inline `Check:` marker | the line that has the marker |
| `variation` | an inline `Variation:`, `Variations:` or `Vary:` marker | the line that has the marker |
| `image` | an image reference | the line of the image |
| `prose` | an action that only the prose names (not enumerated by the checker) | the first line of the sentence |

A line that holds two markers (`Check:` ... `Variation:`) has two rows, one with each tag. A prose row may share its line with another, but its `anchor` must differ.

The `anchor` is a literal part of the source line, at least one visible word, spaces collapsed. For tag `fence` the anchor line is the first non-empty line inside the block. For other tags it is the line at `S`. The audit fails with `stale locator` when the anchor is not found at `cur_loc` (and with `stale base_loc` when it is not found at `base_loc` in the baseline). Choose an anchor that holds in both texts. If the text changed so that no common part exists, write a `removed` row for the baseline and a new row (`base_loc` = `new`) for the current text.

### Candidates the checker enumerates

For each chapter, the checker finds, independently of any case:

- every fenced block (`fence`);
- every prompted command line inside a fence (`cmd`): prompts `$ `, `% `, a decorated prompt such as `~ $ ` or `user@host:~$ `, a root prompt `# ` followed by a known command word, and the Windows prompts `C:\>` and `PS>`. A decorated prompt word never ends with `:`, so grep-style output such as `./dir/file:# text` or `file:12:# text` is output, not a command. A mixed command and output block gets one `cmd` candidate for each command line. Output lines belong to the command above them;
- every inline `Try it`, `Check` and `Variation` marker outside a fence;
- every image reference.

The audit runs the same enumeration on the baseline text. It fails when:

1. a current candidate has no row (a fence is covered by a row whose start line is inside it, for example the rows of its commands); the message is `missing row for TAG at FILE:LINE`;
2. a baseline candidate has no row whose `base_loc` names it. Use a `removed` row when the text is gone;
3. a locator names no candidate of its tag (except tag `prose`), or two rows share one locator.

The checker cannot find every instruction in prose. See What an audit author must read.

### Dispositions (`kind`)

Rows that a replay must prove (bound kinds). They need `action`, `start_state`, `tools`, `expected_status` and `observable`. Their `reason` is `-`, or starts `adapted:` when the book text is not run verbatim (an operand changed for a local target, a stale command corrected). Name the legacy ID in the reason.

| Kind | Use for |
| --- | --- |
| `exercise` | A command, script run or action the reader performs and that succeeds. |
| `error` | An intended failure. `expected_status` is the failing command's own status (an integer, or `nonzero` when it varies). `observable` names the diagnostic, or the no-change effect. |
| `script` | A script or file the reader writes, then runs or reads. |
| `keys` | An interactive session: editor keys, a pager, a prompt. |
| `variation` | A follow-up `Variation:` or `Vary:` action. If it fails on purpose, use `error` with tag `variation`. |
| `check` | The observation that a `Check:` or similar statement claims. |

Only an `error` row may expect a failing status. All other bound rows expect `0` or `n/a`.

Rows that no replay result is required for. They need a `reason`.

| Kind | Use for | Must not cover |
| --- | --- | --- |
| `output` | Printed output of an earlier command, or a fence with no command. | any command, marker, or a fence that starts with a command and operands |
| `artwork` | A picture, mascot or badge. | any command or marker |
| `glossary` | A bare term or definition with no action. | any command or marker |
| `narrative` | Prose, a table or a quotation that asks the reader to do nothing. | any command or marker |
| `syntax` | A bare syntax or option listing with no operands. A command shown with operands is an audit candidate: classify it as `exercise` or `error`. | any command or marker, or a fence that starts with a command and operands |
| `platform-excluded` | BSD-only or PowerShell/CMD text. Put the platform in `tools`: `windows`, `cmd`, `powershell`, `bsd` or `macos`. | a Linux command (see below) |
| `host-bootstrap` | A host-only Docker or launcher command (`docker ...`, a path ending `docker.sh`). | any other command |
| `blocked` | A Linux action that cannot be done inside the boundary. `reason` starts `blocked:`, names the command, the observed failure and the `decision` needed. | Only the owner can approve an exception. |
| `removed` | Baseline text that no longer exists. `cur_loc` is `-`. | n/a |

Exclusion rules that the audit enforces:

- A `$ ` or `% ` command line inside an excluded row's range (the row's `S-E`, or the whole fence or command) is a Linux command. `output`, `artwork`, `glossary`, `narrative`, `syntax` and `host-bootstrap` rows fail for it (host-bootstrap allows only `docker...` and `...docker.sh`).
- `platform-excluded` passes only when the range, or the 6 lines before it, hold evidence for the named platform (a Windows prompt such as `C:\>`, or a word such as `CMD`, `PowerShell`, `FreeBSD`). A `$ ` command inside a `windows`, `cmd` or `powershell` row fails. A `$ ` or `% ` command is allowed only for `bsd` or `macos` with that evidence. In a mixed example keep the Linux actions: give the Linux command its own `cmd` row and exclude only the other platform's lines.
- An `output`-style row may not cover a `try`, `check` or `variation` marker. A marker with a Linux action is a bound row.
- A `blocked` row is not a skip. `audit` prints it. `results` fails for it until the owner decides.

### Binding and ordered scenarios

`binding` ties a row to a replay scenario named `GROUP/NAME`. One scenario can bind many rows: a lesson in which each step depends on the earlier ones is one scenario, and each row has its own line in the report with its own assertions. Rows of one scenario are run in catalog order. The binding may be `-` while the catalog is audited. Integration (labs, image and combined replay) fills it. When a binding is present, the report's `scenario` must equal it.

## Replay report

A replay writes one tab-separated report. The first line is the header below (extra columns are allowed, these are required). Lines that start with `#` and blank lines are ignored. A report holds one line for each bound row, and may hold lines for other rows.

| Column | Meaning |
| --- | --- |
| `row` | The catalog ID. |
| `status` | `pass`, `fail`, `skip` or `timeout`. Only `pass` is accepted. |
| `assertions` | The number of checks that were evaluated for this row. A `pass` needs at least 1. |
| `expected_status` | Copied from the catalog. It must equal the catalog value, so a report cannot relax an expectation. |
| `observed_status` | The exit status of the row's own command. A later command cannot replace it. `n/a` only when the catalog says `n/a`. |
| `command` | The command or keys the replay ran for this row. Its first word must appear in the row's `action` (or in the source command). If the `action` has no word at all (a key such as the vi key `$`), the command must start with the exact action or hold it as a separate whitespace-delimited token. |
| `diagnostic` | The observed error text or error class. Required for an `error` row. |
| `scenario` | The scenario, `GROUP/NAME`. |
| `seq` | The position of the row in its scenario, 1, 2, 3 ... in catalog order. |
| `detail` | Free text. Not checked. |

`results` fails for: a missing result for a bound row; a duplicate result; a result for a row that is not in the shard (rows of another group are ignored when a single group is checked); `status` other than `pass`; a pass with zero assertions; an `expected_status` that differs from the catalog; an observed status that differs from the expectation (an `error` row whose command succeeded; a different integer than the one the book shows); an `error` row without a diagnostic; a command unrelated to the action; a scenario that differs from the binding; `seq` that is repeated or out of catalog order; a `blocked` row; and any problem that `audit` finds in the current text (stale locator, missing row, bad disposition). `results` does not read Git, so it works in the reader image from baked chapter files and `inventory.tsv`.

## Worked example

Current text of `Step07.md` (invented lines for the example):

```text
12  **Try it:** Log in to the practice server and list your home folder.
13
14  ```bash
15  $ ssh -p 2222 learner@localhost ls
16  notes.txt
17  $ ssh -p 2222 nobody@localhost
18  Permission denied (publickey).
19  ```
20
21  Check: you see `notes.txt`. Variation: log in as `nobody` and read the error.
```

The catalog has one row for each candidate. The fence needs no row of its own, because the rows of its two commands start inside it. The table shows the useful columns; the file has all 14. In each row `base_loc` equals `cur_loc` when the chapter has not changed since the baseline.

| id | cur_loc | anchor | kind | action | expected_status | observable | binding |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `C-Step07-001` | `Step07.md:12#try` | `Try it:** Log in` | `exercise` | `ssh -p 2222 learner@localhost` | `0` | login succeeds over the loopback SSH service | `network/ssh-login` |
| `C-Step07-002` | `Step07.md:15#cmd` | `ssh -p 2222 learner` | `exercise` | `ssh -p 2222 learner@localhost ls` | `0` | stdout is `notes.txt` | `network/ssh-login` |
| `C-Step07-003` | `Step07.md:17#cmd` | `ssh -p 2222 nobody` | `error` | `ssh -p 2222 nobody@localhost` | `255` | stderr says `Permission denied` | `network/ssh-login` |
| `C-Step07-004` | `Step07.md:21#check` | `Check: you see` | `check` | `ssh -p 2222 learner@localhost ls` | `0` | stdout contains the line `notes.txt` | `network/ssh-login` |
| `C-Step07-005` | `Step07.md:21#variation` | `Variation: log in as` | `error` | `ssh -p 2222 nobody@localhost` | `255` | stderr says `Permission denied` | `network/ssh-login` |

Row 005 is a variation that fails on purpose, so its kind is `error` (an error row may carry any tag). A variation that succeeds is kind `variation`.

An old inventory row for these lines might say that `ssh -G` is enough. This catalog does not allow that: a configuration dump is not a login. `ssh -G` can be a row only if the book asks the reader to run `ssh -G`.

The replay writes this report. All five rows belong to one scenario, in catalog order. Row 003 shows an intended error: the status is the failing command's own status and the diagnostic is observed text.

```text
row	status	assertions	expected_status	observed_status	command	diagnostic	scenario	seq	detail
C-Step07-001	pass	2	0	0	ssh -p 2222 learner@localhost true		network/ssh-login	1	adapted host
C-Step07-002	pass	2	0	0	ssh -p 2222 learner@localhost ls		network/ssh-login	2
C-Step07-003	pass	2	255	255	ssh -p 2222 nobody@localhost	Permission denied (publickey).	network/ssh-login	3
C-Step07-004	pass	1	0	0	ssh -p 2222 learner@localhost ls		network/ssh-login	4
C-Step07-005	pass	2	255	255	ssh -p 2222 nobody@localhost	Permission denied (publickey).	network/ssh-login	5
```

Run `check.py audit network` on the host, and `check.py results network report.tsv` in the image. A report line with `observed_status` 0 for row 003, a report without row 004, `assertions` 0, or `command` `true` for row 003 each fails.

## What an audit author must read

Each audit step owns one shard. The author:

1. Reads `AGENTS.md`, this file, and the group's chapters in full, twice: once at `b30be8b` (`git show b30be8b:FILE.md`) and once as the current file. Read the prose. The checker lists fences and markers; only a person finds an action in a sentence.
2. Runs `check.py candidates GROUP` and gives each candidate a row. Reads every Try it box, Check statement and Variation. Reads tables, definition lists and glossary entries.
3. Reads fenced transcripts in every prompt style (`$`, `%`, `~ $`, `user@host:~$`, `#`, and a bare command line with no prompt), standalone scripts and configuration files, `\` continuations, editor and pager keys, and follow-up variations that the prose describes ("try it with `-l`", "remove the quotes").
4. Reads the legacy rows of the group in `../inventory.tsv`. Re-judges every legacy `narrative`, `reference` and `shared` row: a command with operands is an action. A configuration dump, a staged-file listing or a stored transcript cannot stand in for a login, a copy or a protocol exchange; give that action its own row and say in `observable` what proves it.
5. Chooses the disposition of every row from the table above and records, for every bound row, a start state, tools and fixtures, the expected status and what a replay must observe. For a mixed command and output block, one row for each command line.
6. Writes an `error` row for each intended failure (the book says "this fails", shows an error message, or the exercise is "make this fail"), with the status of that command alone.
7. Uses `blocked` (never a silent `output` or `narrative`) for any Linux action that cannot be achieved in the disposable container, with the failing command and the decision needed.
8. Runs `check.py audit GROUP` until it prints `audit ok`, then re-runs it after any change to the chapters.

## What the final reviewer must check

1. `python3 exercises/linux/coverage/check.py audit all` and `python3 exercises/linux/coverage/test_check.py` pass on a full checkout. `python3 exercises/linux/check_inventory.py` still passes.
2. All seven shards exist, none is empty, and each is the shard of its group (the sources in the table above).
3. Sample at least five rows from every shard against the book text, including every `blocked`, `platform-excluded`, `host-bootstrap` and `syntax` row of the sample: the reason is true, and no Linux action hides behind it.
4. Every legacy row that was `reference`, `narrative` or `shared` and shows a command with operands has an executable row.
5. Every `error` row has the failing status the book implies and a named diagnostic. No row's `expected_status` was changed to make a replay pass.
6. For each `adapted:` row, the changed text keeps the operation and the teaching result, and the book text shows the container version.
7. After a replay: `check.py results all REPORT` passes inside the reader image, with no exit status 2, no `blocked` row, and every row of a scenario in catalog order. Spot-check three rows: the stored assertions test a visible result, and the command in the report is the one the reader types.
8. `check.py audit all` runs again after the last book edit. A stale locator means the shard is stale.
