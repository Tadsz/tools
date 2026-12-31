# Checks for the JPG to SVG page

`mktext.py` copies `../index.html` to `build/page.html` and writes `build/text-test.html` next to it. That page draws ten
diagrams with known words, fonts, sizes and angles, saves each as JPG at two sizes, runs them through the real page in an
iframe, and compares the result with what was drawn. It needs a web server, because it looks inside the iframe, and an
internet connection for Tesseract and the fonts.

```bash
python3 vectorise/tests/mktext.py
python3 -m http.server 8123 --bind 127.0.0.1
```

Then open <http://localhost:8123/vectorise/tests/build/text-test.html>. The full run takes about 45 seconds.
Add `#fresh`, `#last` or names such as `#chart,flow` to run a part. Reload with another query (`?2`) after a change.

The drawings use the fonts of macOS (Helvetica, Gill Sans, Menlo and others). On another system the browser substitutes
them, and the scores will differ.

## What it reports

For every word that was drawn: `right` (set in a font, every character correct), `wrong` (set in a font with another
character) or `traced` (not accepted, so its shapes were traced). `extra` is text that was set where none was drawn.
After an arrow comes what was read, then the misfit and Tesseract's confidence. The errors are the mean difference per
colour channel from the original drawing, for the enlarged JPG, for tracing only, and with text set in fonts. With a
closest font instead of the real one, that last error is higher than for tracing: the letters are clean, but not the same.

Wrong is worse than traced. A change that turns traced words into wrong ones is not an improvement.

## Results

31 December 2026, 1096 words: 1064 right, 5 wrong, 27 traced, 5 extra.

| Drawings | Words | First run | Now |
|---|---|---|---|
| `circuit`, `chart`, `fonts`, `angles`, `flow` | 552 | – | 540 |
| `pump`, `tabel`, `lung` (`#fresh`) | 304 | 251 | 296 |
| `shock`, `monitor` (`#last`) | 240 | 200 | 228 |

The first run on `#fresh` and `#last` was before anything was tuned on them. They are no longer unseen. To measure how
well the page does on new material, add a new drawing and note its first score.

Known misses: CO₂-like subscripts in small text, `cm5` with a raised 5, a hyphen for a dash in 0.05–0.5 at small size, and
± in small tables.

Checked by hand, not by this script: with recognition switched off, the SVG was identical to that of the version before
text recognition, on four drawings; and pieces of dashed lines are not read as 1 or 7.

`build/` is generated. It is not committed.
