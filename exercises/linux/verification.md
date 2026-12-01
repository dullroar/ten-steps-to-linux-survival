# Verification record

This file records the replay of the book from the 17-verify worktree. Date: 2026-12-01.

## Tool versions

- Bash: GNU bash 5.2.21
- Python: 3 (the gate scripts ran with `python3`)
- Pandoc: version not recorded. The command `pandoc --version` was denied in this session. The book build itself ran and passed.

## Gate results

| Command | Result |
|---|---|
| `python3 exercises/linux/check_inventory.py` | inventory ok: 283 entries |
| `bash exercises/linux/test_workspace.sh` | ALL PASS (2 passes of 10 cases, plus 8 root and refusal cases) |
| `python3 exercises/linux/test_verify.py` | 15 tests, OK |
| `python3 exercises/linux/verify.py --all` | 12 of 12 groups passed, 94 cases listed ok |
| `python3 exercises/linux/check_book.py` | book build check passed |
| `python3 scripts/check_context.py` | all five checks ok |

## Build formats

check_book.py built these files from the chapter sources:

- Markdown, 281934 bytes
- HTML, 350893 bytes
- EPUB, 420792 bytes
- PDF, 814329 bytes
- Beamer slides PDF, 657518 bytes

The sources hold 14 chapter headings, 87 "Try it" exercises and 63 "Check" lines. All 8 exercise or sample paths resolve.

## Manual observations

Not done. This session has no interactive terminal. The vi walkthrough, the clean-checkout reader setup as an ordinary user, and the prose review against the recorded baseline are not replayed here.

## Remaining blocker

The owner must replay the interactive vi walkthrough in a real terminal and record the result before sign-off. No failed case needs to return to an owner.
