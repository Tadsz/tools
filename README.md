# tools

Single-file interactive pages for intensive care teaching and practice, served with GitHub Pages at <https://tadsz.github.io/tools/>.

| Page | Folder |
|---|---|
| [Acid–base analysis, live](https://tadsz.github.io/tools/acid-base/) | `acid-base/` |
| [One blood gas, three views](https://tadsz.github.io/tools/three-views/) | `three-views/` |
| [Fluids and SID, live](https://tadsz.github.io/tools/fluids/) | `fluids/` |
| [Sodium correction, live](https://tadsz.github.io/tools/sodium/) | `sodium/` |
| [Ventilator and mechanical power, live](https://tadsz.github.io/tools/ventilator/) | `ventilator/` |
| [CO₂ and dead space, live](https://tadsz.github.io/tools/co2/) | `co2/` |
| [Oxygenation, live](https://tadsz.github.io/tools/oxygenation/) | `oxygenation/` |
| [Venous return and cardiac output, live](https://tadsz.github.io/tools/guyton/) | `guyton/` |
| [Pressure–volume loops, live](https://tadsz.github.io/tools/pv-loop/) | `pv-loop/` |
| [Intracranial pressure and volume, live](https://tadsz.github.io/tools/icp/) | `icp/` |
| [CRRT dose and kinetic eGFR, live](https://tadsz.github.io/tools/kidney/) | `kidney/` |
| [Propofol bolus and infusion, live](https://tadsz.github.io/tools/propofol/) | `propofol/` |
| [Evidence and statistics, live](https://tadsz.github.io/tools/stats/) | `stats/` |

## Adding a page

1. Create a folder named after the page, for example `my-tool/`, containing a self-contained `index.html`: inline CSS and JavaScript, with any libraries loaded from a CDN.
2. Add a card for it to the list in `index.html`, and a row to the table above.
3. Commit and push to `main`. GitHub Pages republishes within a minute or two, at `https://tadsz.github.io/tools/my-tool/`.

`.nojekyll` tells GitHub Pages to serve the files exactly as they are.

Each page keeps its model between `// MODEL START` and `// MODEL END`, so the equations can be lifted out and tested on their own.

## Previewing locally

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/>.

## acid-base

A realtime version of the [acidbase.org](https://acidbase.org) analysis module, with sliders instead of input fields and a Simulate mode in which pH is calculated from SID, A<sub>TOT</sub> and PCO₂. Its *acidbase.org* model setting reproduces the site's output: HCO₃⁻, A⁻ and XA⁻ exactly, and the pH-effect bars to within 0.0003 pH. The equations, constants and reference values are listed in the page footer. For education; check clinical decisions against the reference implementation.

## three-views

One blood gas read three ways. View 1 uses bicarbonate, compensation rules (Winter's formula; Adrogué & Madias, J Am Soc Nephrol 2010, <https://doi.org/10.1681/ASN.2009121211>), the albumin-corrected anion gap (Figge, Crit Care Med 1998, <https://doi.org/10.1097/00003246-199811000-00019>) and the delta ratio. View 2 partitions standard base excess with Story's simplified Fencl–Stewart equations (Br J Anaesth 2004, <https://doi.org/10.1093/bja/aeh018>) and Schlichtig's base-excess compensation rules (Crit Care Med 1998, <https://doi.org/10.1097/00003246-199807000-00015>). View 3 uses the acid-base page's Stewart model and reference. The page then compares the three estimates of unmeasured anions, and says so when the published compensation rules disagree.

## fluids

A Stewart simulator for intravenous fluids. A chosen volume of fluid mixes into the extracellular fluid, water moves between cells and extracellular fluid until effective osmolality (2 × (Na⁺ + K⁺)) is equal, and pH is solved from the new SID, A<sub>TOT</sub> and PCO₂ with the acid-base page's model. Lactate and acetate are metabolised to a chosen fraction; gluconate is not. Albumin solutions stay in the plasma.

Checked against:

- Morgan, Venkatesh & Hall, Crit Care Med 2002 (<https://doi.org/10.1097/00003246-200201000-00022>): an isotonic crystalloid is pH-neutral when its effective SID equals plasma bicarbonate (23.7 mEq/L in diluted blood). The model reproduces this exactly, and orders their SID 0, 20, 30 and 40 solutions the same way.
- Morgan et al., Anaesth Intensive Care 2009 (<https://doi.org/10.1177/0310057X0903700304>): 4% albumin (vehicle SID 12) acidifies about as much as saline on dilution.
- Muir, J Vet Intern Med 2017 (<https://doi.org/10.1111/jvim.14803>): fluid compositions, and the rule that an effective SID above, below or equal to plasma bicarbonate raises, lowers or keeps pH.

## sodium

Plasma sodium as (exchangeable Na⁺ + K⁺) ÷ body water, tracked over 24 hours from a bolus, an infusion, free water, urine (with its Na⁺ + K⁺), insensible losses and an optional later water diuresis. With one litre and no losses it reproduces the Adrogué–Madias formula exactly (N Engl J Med 2000, <https://doi.org/10.1056/NEJM200005253422107>); a 150 mL bolus of 3% saline in a 60 kg woman gives the expected rise of about 2 mmol/L. Limits from the European guideline (Spasovski et al., Eur J Endocrinol 2014, <https://doi.org/10.1530/EJE-13-1020>); overcorrection by water diuresis as described by Mohmand et al. (Clin J Am Soc Nephrol 2007, <https://doi.org/10.2215/CJN.00910207>). For education and cross-checking, not a prescription.

## ventilator

A passive single-compartment lung (equation of motion) in volume or pressure control, solved analytically to its periodic steady state, so intrinsic PEEP emerges when expiration is too short. Mechanical power is the area under the inspiratory pressure–volume curve times the rate, split into PEEP, tidal elastic and resistive parts. Checked: the numerical energy integral matches the closed form; Gattinoni's equation (Intensive Care Med 2016, <https://doi.org/10.1007/s00134-016-4505-2>) and 0.098·RR·VT·(Ppeak − ΔP/2) equal the integral for square-wave flow without pause or intrinsic PEEP; Becher's formula (Intensive Care Med 2019, <https://doi.org/10.1007/s00134-019-05636-8>) is exact in pressure control; Giosa's surrogate (Intensive Care Med Exp 2019, <https://doi.org/10.1186/s40635-019-0276-8>) comes within 2% at a resistance of 10 cmH₂O/L/s.

## co2

The alveolar ventilation equation with apparatus, anatomical and alveolar dead space, end-tidal and mixed expired CO₂, the Bohr–Enghoff dead-space fraction and the ventilatory ratio (Sinha et al., Br J Anaesth 2009, <https://doi.org/10.1093/bja/aep054>). Checked: removing 60 mL of apparatus dead space in the ARDS case lowers PaCO₂ by 9.4 mmHg, against 11 ± 5 mmHg measured by Prin et al. (Intensive Care Med 2002, <https://doi.org/10.1007/s00134-002-1520-2>).

## oxygenation

Alveolar gas equation, a true shunt with the arteriovenous content difference taken from oxygen consumption and cardiac output, and Severinghaus's dissociation curve (J Appl Physiol 1979, <https://doi.org/10.1152/jappl.1979.46.3.599>) shifted for pH and temperature with his published coefficients; the temperature coefficient is corrected to constant pH. Checked: P50 26.9 mmHg, S(40 mmHg) 75%; iso-shunt values match Benatar, Hewlett & Nunn's diagram (Br J Anaesth 1973, <https://doi.org/10.1093/bja/45.7.711>), for example 30% shunt rising from about 53 to 104 mmHg between air and 100% oxygen.

## guyton

Venous return = (mean systemic filling pressure − right atrial pressure) ÷ resistance to venous return, with venous collapse below 0 mmHg, against a cardiac function curve from an exponential end-diastolic relation and Sunagawa's stroke volume formula. Juxtacardiac pressure (PEEP, tamponade) is added to the right atrial pressure. Defaults follow Maas et al. (Crit Care Med 2009, <https://doi.org/10.1097/CCM.0b013e3181961481>): filling pressure about 19 mmHg, compliance about 1 mL/mmHg/kg.

## pv-loop

A time-varying elastance left ventricle filling from a fixed left atrial pressure and ejecting into a three-element Windkessel (as in Stergiopulos et al., Am J Physiol 1996, <https://doi.org/10.1152/ajpheart.1996.270.6.H2050>), integrated beat by beat to a steady loop. Checked: simulated stroke volume matches Sunagawa's prediction (EDV − V₀) × Ees/(Ees + Ea) within 1 mL in every preset (Am J Physiol 1983, <https://doi.org/10.1152/ajpheart.1983.245.5.H773>); stroke work peaks at Ea/Ees ≈ 1, as Burkhoff & Sagawa predicted (Am J Physiol 1986, <https://doi.org/10.1152/ajpregu.1986.250.6.R1021>).

## icp

Marmarou's mono-exponential pressure–volume curve (J Neurosurg 1978, <https://doi.org/10.3171/jns.1978.48.3.0332>) with a normal pressure–volume index of 26 mL (Shapiro et al., Ann Neurol 1980, <https://doi.org/10.1002/ana.410070603>), elastance, the response to a 1 mL bolus, pulse amplitude proportional to ICP (Avezaat et al., J Neurol Neurosurg Psychiatry 1979, <https://doi.org/10.1136/jnnp.42.8.687>) and perfusion pressure against the Brain Trauma Foundation thresholds (Neurosurgery 2017, <https://doi.org/10.1227/NEU.0000000000001432>). The curve describes fast changes; slow lesions move the baseline.

## kidney

CRRT effluent dose corrected for predilution and downtime, filtration fraction and drug clearance (unbound fraction × effective effluent), with definitions from Neri et al. (Crit Care 2016, <https://doi.org/10.1186/s13054-016-1489-9>); kinetic eGFR after Chen (J Am Soc Nephrol 2013, <https://doi.org/10.1681/ASN.2012070653>) with a CKD-EPI 2021 baseline (Inker et al., N Engl J Med 2021, <https://doi.org/10.1056/NEJMoa2102953>). For education and cross-checking, not a prescription.

## propofol

A bolus at minute 0, then an infusion that starts, runs and stops when you say, through a three-compartment model with an effect site, solved exactly with the matrix exponential. Three models: Eleveld (Br J Anaesth 2018, <https://doi.org/10.1016/j.bja.2018.01.018>, with its corrigendum, <https://doi.org/10.1016/j.bja.2018.05.045>), with or without an opioid; Schnider (Anesthesiology 1998, <https://doi.org/10.1097/00000542-199805000-00006>, and 1999, <https://doi.org/10.1097/00000542-199906000-00003>); and Marsh (Br J Anaesth 1991, <https://doi.org/10.1093/bja/67.1.41>) with ke0 1.21/min (Struys et al., Anesthesiology 2000, <https://doi.org/10.1097/00000542-200002000-00021>) or the Diprifusor's 0.26/min. The page reports when the effect-site concentration peaks after the bolus, how long it keeps rising after the pump stops, and when it falls below a wake-up level (by default Schnider's age-adjusted C50 for no response to voice, 2.9 − 0.022 × age µg/mL), to half and to a fifth; how the time to wake grows with the length of the infusion (the effect-site version of Hughes's context-sensitive half-time, Anesthesiology 1992, <https://doi.org/10.1097/00000542-199203000-00003>); where the drug is; and, with Eleveld, the BIS (slopes as in its Table 3: 1.89 below Ce50, 1.47 above; its text equation swaps them).

Checked:

- Eleveld's reference patient (a man of 35 years, 70 kg, 170 cm, no opioid) gives V1 6.28, V2 25.5, V3 273 L and CL 1.79 L/min as in Table 2, and Q2 1.83 L/min as in the corrigendum; with an opioid, V3 168 L and CL 1.62 L/min, as stanpumpR computes. After a bolus, Ce peaks at 2.91 min (stanpumpR: about 2.9).
- Marsh peaks 1.61 min after a bolus with ke0 1.21/min and 4.50 min with 0.20/min, the 1.6 and 4.5 min of Struys et al.; with 0.26/min at 3.92 min (quoted as about 4 by Liu et al., Eur J Anaesthesiol 2006, <https://doi.org/10.1017/S0265021506000196>).
- The Schnider model at its reference covariates peaks 1.53 min after an instant bolus and 1.68 min after an 18 s injection, the median injection time in the study's volunteers; the paper predicted 1.69 min.
- Roberts's manual 10-8-6 scheme (Anaesthesia 1988, <https://doi.org/10.1111/j.1365-2044.1988.tb09061.x>), designed for a blood concentration of 3 µg/mL, gives 2.6–3.7 µg/mL on Marsh over the first 2 hours (measured: 3.67).
- For stanpumpR's comparison patient (40-year-old man, 70 kg, 170 cm, 2 mg/kg then 100 µg/kg/min), plasma reaches 22.3 and 32.8 µg/mL after the bolus and Ce is 3.0 and 2.8 µg/mL at 30 minutes on Eleveld and Schnider, as stanpumpR reports.
- The exact solution matches a Runge–Kutta integration to 2 × 10⁻¹³.

For education; real patients vary widely around these population curves, and the page is not a TCI controller.

## stats

Pre-test to post-test probability with likelihood ratios and a 100-patient picture; two-proportion sample size and power (Fleiss, no continuity correction); Fisher's exact test and the fragility index (Walsh et al., J Clin Epidemiol 2014, <https://doi.org/10.1016/j.jclinepi.2013.10.019>). Checked: 1251 per arm for 30% vs 25% at 80% power; Fisher p = 0.4857 for the tea-tasting table.

For education; none of these pages is a medical device.
