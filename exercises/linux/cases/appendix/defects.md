# Defects in the appendix examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Appendices-b04 | Appendices.md, Chain Gangs, `ls` after the long way | The long way runs `cd /tmp`, `mkdir -p foo`, `cd foo`; it assumes no old `foo` and writes in shared `/tmp` | The exercise uses a scratch directory and removes the old `foo` first, so the short and long ways give the same listing | X-app-chain |
| Appendices-b05 | Appendices.md, Simple Scripts | The script needs `sudo`, the network and a source build; it fails on a fresh machine and changes the host | The exercise uses local stub commands and keeps the same shape | X-app-script |
