# Checks for the sedative and opioid dosing page

Five generators. Each reads `../index.html`, writes a self-contained HTML file into
`build/`, and that file prints its results into a `<pre>` when you open it. Nothing is
installed and nothing is mocked: the checks run the page's own code.

```bash
cd pkpd/tests
python3 mktests.py mkfeat.py mkdrive.py mkshare.py mksweep.py   # or one at a time
python3 -m http.server 8000                          # then open build/ in a browser
```

Headless, which is how they are usually run (any Chromium will do):

```bash
for f in model-tests feat-tests page-drive share-test panel-sweep; do
  chrome --headless --disable-gpu --virtual-time-budget=600000 --dump-dom \
    "file://$PWD/build/$f.html" | sed -n 's/.*<pre[^>]*>\(.*\)<\/pre>.*/\1/p'
done
```

`share-test.html` loads the page in an iframe, so it needs
`--allow-file-access-from-files` over `file://`, or serve the directory over HTTP.

## What each one does

| File | What it checks |
|---|---|
| `mktests.py` | The arithmetic every page shares: the matrix exponential against a Runge-Kutta reference, unit conversions, the dose-row parser, target-controlled infusion convergence. |
| `mkfeat.py` | Every drug model against the numbers its own paper printed. This is the important one. It lifts the code between `// MODEL START` and `// MODEL END` and calls it directly, so a check is a line from a table, not a screenshot. |
| `mkdrive.py` | Drives the real page through a long sequence of clicks and reports a snapshot after each, failing on a thrown error, an empty summary strip, or `NaN`/`undefined` reaching the screen. |
| `mksweep.py` | Reads each drug's endpoints out of `HP` and its metabolites out of `metDefs`, then drives the page and checks that every drug reaches exactly the panels its model supports and no others. Expectations come from the source, not from a list someone has to remember to update. |
| `mkshare.py` | Builds a case, copies the link, reloads from it in a second frame and compares every field; then feeds the restore path malformed and hostile links. |

## The rule the checks exist to enforce

A number appears on the page only if a paper published it. So a check is almost always
a value quoted from a table or a results sentence, with a tolerance no tighter than the
rounding in the source. Where a paper contradicts itself, the check pins the reading
that reproduces the paper's own simulations, and the page says on screen which reading
it took and why. Where a parameter was never published, there is no feature — not a
plausible default.

`note(...)` lines are not assertions. They print derived quantities next to the
published value for a human to compare, and are the right place for a comparison that
is informative but too soft to fail a build on.

`build/` is generated. It is not committed.
