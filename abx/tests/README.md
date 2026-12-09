# Checks for the antibiotic dosing page

Same arrangement as `pkpd/tests/`. The generator reads `../index.html`, lifts the code between
`// MODEL START` and `// MODEL END`, and writes a self-contained HTML file into `build/` that
prints its results into a `<pre>`.

```bash
cd abx/tests
python3 mkfeat.py
chrome --headless --disable-gpu --virtual-time-budget=900000 --dump-dom \
  "file://$PWD/build/feat-tests.html" | sed -n 's/.*<pre[^>]*>\(.*\)<\/pre>.*/\1/p'
```

## What it checks

Every parameter against Leegwater's published control stream and Table 1; that free and total
concentration invert each other exactly; that a long infusion settles on rate ÷ clearance and a
bolus decays at CL/V; that the regimen builder delivers the grams it claims; that the EUCAST
breakpoints are the ones EUCAST printed; and, most importantly, the probability of target
attainment against the four thresholds the paper itself published.

Those four are the real test, because they exercise the whole chain at once — covariates, binding,
regimen, target and between-patient variability. Three reproduce exactly. The fourth is recorded as
a `note` with the number it actually gives, not adjusted until it agrees.

A `note` is not an assertion. It prints a derived quantity next to a published one for a human to
compare, and is the right place for anything informative but too soft to fail a build on. The
half-life note is the one worth reading: it is how you can tell the binding model is doing its job.

`build/` is generated. It is not committed.
