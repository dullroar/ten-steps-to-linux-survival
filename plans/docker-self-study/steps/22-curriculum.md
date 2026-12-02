---
id: 22-curriculum
status: done
depends_on: [19-guide-basics, 20-guide-tools, 21-guide-systems]
touches:
  - course/curriculum.md
lane: none
gate: python3 course/check.py curriculum
requirements: [R5]
claimed_by: "implementer"
claimed_at: "2026-12-02"
evidence: "Gate python3 course/check.py curriculum: curriculum ok (2026-12-02). Also check.py all: all ok; course/test_check.py: 54 tests OK; scripts/check_context.py: ok. course/curriculum.md has 28 modules (M01-M28, orientation, Steps 1-10, appendix practice; all 119 guide units used) and about 54 hours of module time (3240 minutes) plus a 1 hour capstone. Capstone rehearsal on 2026-12-02 in image tsl-reader:733e64daf32f00df, fresh docker.sh shell operations on a real pty, commands extracted mechanically from the published capstone blocks: invoices 11 lines; report.txt = 3, 1500, 3300, 9200 (sum 14003); error.txt = 'cat: /etc/shadow: Permission denied' with status 1; pid.txt 1 line; gone.txt = 1 after kill; option.txt = '-a, --all'. All 9 command checks matched; log criterion met by predictions written before the run. Score 20/20, passing score 16. The filled log example (grep tractor invoices gives status=1, then grep -i -c gives 3) was run in a fresh docker.sh shell search. A first rehearsal showed that lab reset as the first command in the start directory prints a harmless getcwd error, so the Start block now does cd ~ first. Transcripts: logs/22/rehearsal2.log, example-run.log, rehearsal1.log, predictions.txt (outside the checkout)."
---

# Write the self-study route and capstone

Read the finished guide and the reference curriculum sources named in plan.md. Sequence orientation, Steps 1–10 and the appendix practice into manageable modules. Give a self-paced time estimate and a mastery checkpoint per module. Link actual book headings, guide unit IDs and lab actions. Name prerequisites, the evidence to save and what to revisit if the check fails. Keep scheduling flexible for a learner working alone.

Provide a short prediction/run/result log with a filled example. Finish with a capstone assembled from already verified lab actions (for example inspect invoices, filter and summarize, redirect a report and investigate an error), expected artifacts and a rubric that the learner can score without an instructor. Rehearse the capstone from a clean lab and record the result.

## Resume notes

Record the last verified result and the next action here if interrupted.
