# Acceptance agreement

### R1. Preserve the book
Compare the authored chapter and slide diffs to `8fa3620`. Keep the explanations, asides, sequence, artwork and credits. Inventory all demonstrations. Make each necessary factual correction traceable to an example.

### R2. Put the reader at the keyboard
Every instructional demonstration gets a runnable exercise or a documented equivalent that tests the same skill. Each has setup, a command or keystrokes, a variation and a visible check. The final inventory reconciliation fails on uncovered work.

### R3. Make the examples repeatable
Practice and cleanup stay in disposable directories under an ordinary user account. Verify expected successes and intended errors, plus reset and rerun. Substitute local fixtures for host changes or third-party services. Fix every confirmed example bug and retain a case that would have caught it.

Docker, BusyBox and Windows Sandbox are available as optional demo or exercise environments. Choose one when it helps teach a specific example. Keep the ordinary Bash setup usable on its own.

### R4. Publishable source and reader editions
The Makefile builds fresh book and slide targets. The generated Markdown supplies README. A reader can find and follow the exercise from the source, rendered or printed edition.

## Authority and evidence

The owner requested an interactive revision of this open-source edition. The directory names, exercise interface and step boundaries are implementation choices. Use the local edition as the editorial baseline. Preserve voice, sequence, attribution and licensing. Limit prose changes to exercise instructions, transitions, factual corrections and the setup they require. Review prose diffs against that baseline. Leave publisher material outside the source set.

The executor can repair examples, fixtures and reader instructions inside the step scope. Record each reproduced bug with its original location, failing input, expected behavior and passing check. If a fix belongs to a later step, hand it off by inventory ID. A final audit must account for every defect. A failing check needs a diagnosis or an explicit blocker. Keep evidence compact and keep machine-specific logs outside Git.
