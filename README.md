# tools

Single-file interactive pages, served with GitHub Pages at <https://tadsz.github.io/tools/>.

| Page | Folder |
|---|---|
| [Acid–base analysis, live](https://tadsz.github.io/tools/acid-base/) | `acid-base/` |
| [Fluids and SID, live](https://tadsz.github.io/tools/fluids/) | `fluids/` |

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

## fluids

A Stewart simulator for intravenous fluids. A chosen volume of fluid mixes into the extracellular fluid, water moves between cells and extracellular fluid until effective osmolality (2 × (Na⁺ + K⁺)) is equal, and pH is solved from the new SID, A<sub>TOT</sub> and PCO₂ with the acid-base page's model. Lactate and acetate are metabolised to a chosen fraction; gluconate is not. Albumin solutions stay in the plasma.

Checked against:

- Morgan, Venkatesh & Hall, Crit Care Med 2002 (<https://doi.org/10.1097/00003246-200201000-00022>): an isotonic crystalloid is pH-neutral when its effective SID equals plasma bicarbonate (23.7 mEq/L in diluted blood). The model reproduces this exactly, and orders their SID 0, 20, 30 and 40 solutions the same way.
- Morgan et al., Anaesth Intensive Care 2009 (<https://doi.org/10.1177/0310057X0903700304>): 4% albumin (vehicle SID 12) acidifies about as much as saline on dilution.
- Muir, J Vet Intern Med 2017 (<https://doi.org/10.1111/jvim.14803>): fluid compositions, and the rule that an effective SID above, below or equal to plasma bicarbonate raises, lowers or keeps pH.

For education; not for prescribing.
