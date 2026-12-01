# Defects reproduced in Step07.md

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step07-b16, Slides07-b01 | "Using telnet to diagnose SMTP" | A bare `HELO` with no host name | The protocol needs a host name after `HELO`. A strict server answers `501`. The book now shows `HELO myhost`. Before: 501 reply. After: 250 reply | X-net-smtp |
