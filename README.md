# Deny Everything: The Cat on the Keyboard

A one-frame picture entry for the make.fun bounty of the same name.

`main.py` draws the whole scene with nothing but the Python standard
library — a wide-eyed orange cat sitting squarely on a keyboard, one
paw still planted on the keys, the other raised in denial, a speech
bubble insisting "WASN'T ME!", while the monitor glows with the
gibberish it just typed (`ASDFGHJKL;;;;` … and one suspiciously
readable line: `> TREATS!`).

It writes a deterministic 1024×1024 PNG to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`),
reads it back, and verifies it. Two runs produce byte-identical
output. No dependencies, no network, no randomness.

Run it:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
```
