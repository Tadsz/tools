# tools

Single-file interactive pages, served with GitHub Pages at <https://tadsz.github.io/tools/>.

| Page | Folder |
|---|---|
| [Acid–base analysis, live](https://tadsz.github.io/tools/acid-base/) | `acid-base/` |

## Adding a page

1. Create a folder named after the page, for example `my-tool/`, containing a self-contained `index.html`: inline CSS and JavaScript, with any libraries loaded from a CDN.
2. Add a card for it to the list in `index.html`, and a row to the table above.
3. Commit and push to `main`. GitHub Pages republishes within a minute or two, at `https://tadsz.github.io/tools/my-tool/`.

`.nojekyll` tells GitHub Pages to serve the files exactly as they are.

## Previewing locally

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/>.

## acid-base

A realtime version of the [acidbase.org](https://acidbase.org) analysis module, with sliders instead of input fields and a Simulate mode in which pH is calculated from SID, A<sub>TOT</sub> and PCO₂. Its *acidbase.org* model setting reproduces the site's output: HCO₃⁻, A⁻ and XA⁻ exactly, and the pH-effect bars to within 0.0003 pH. The equations, constants and reference values are listed in the page footer. For education; check clinical decisions against the reference implementation.
