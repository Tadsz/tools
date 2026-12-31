# tools

Single-file interactive pages for intensive care teaching and practice, served with GitHub Pages at <https://tadsz.github.io/tools/>.

| Page | Folder |
|---|---|
| [Acid–base analysis](https://tadsz.github.io/tools/acid-base/) | `acid-base/` |
| [One blood gas, three views](https://tadsz.github.io/tools/three-views/) | `three-views/` |
| [Fluids and SID](https://tadsz.github.io/tools/fluids/) | `fluids/` |
| [Sodium correction](https://tadsz.github.io/tools/sodium/) | `sodium/` |
| [Ventilator and mechanical power](https://tadsz.github.io/tools/ventilator/) | `ventilator/` |
| [CO₂ and dead space](https://tadsz.github.io/tools/co2/) | `co2/` |
| [Oxygenation](https://tadsz.github.io/tools/oxygenation/) | `oxygenation/` |
| [Venous return and cardiac output](https://tadsz.github.io/tools/guyton/) | `guyton/` |
| [Pressure–volume loops](https://tadsz.github.io/tools/pv-loop/) | `pv-loop/` |
| [Intracranial pressure and volume](https://tadsz.github.io/tools/icp/) | `icp/` |
| [CRRT dose and kinetic eGFR](https://tadsz.github.io/tools/kidney/) | `kidney/` |
| [Sedative and opioid dosing](https://tadsz.github.io/tools/pkpd/) | `pkpd/` |
| [Evidence and statistics](https://tadsz.github.io/tools/stats/) | `stats/` |
| [JPG to SVG for schematics](https://tadsz.github.io/tools/vectorise/) | `vectorise/` |

## Adding a page

1. Create a folder named after the page, for example `my-tool/`, containing a self-contained `index.html`: inline CSS and JavaScript, with any libraries loaded from a CDN.
2. Add a card for it to the list in `index.html`, and a row to the table above.
3. Commit and push to `main`. GitHub Pages republishes within a minute or two, at `https://tadsz.github.io/tools/my-tool/`.

`.nojekyll` tells GitHub Pages to serve the files exactly as they are.

Each page keeps its model between `// MODEL START` and `// MODEL END`, so the equations can be lifted out and tested on their own. `pkpd/tests/` does exactly that: four generators that build self-contained HTML check files from the page, covering the shared arithmetic, every drug model against the numbers its own paper printed, a long driven sequence of UI states, and the share-link round trip. `pkpd/HANDOVER.md` records the rules the page follows, the places where a source contradicts itself, and what is left to do.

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

## abx

Ceftriaxone in the critically ill, and the question of whether continuous infusion beats once-daily bolus. The model is Leegwater et al. (J Antimicrob Chemother 2020, <https://doi.org/10.1093/jac/dkaa067>), implemented from the NONMEM control stream published as Supplement S3 of chapter 3 of the author's Leiden dissertation (<https://hdl.handle.net/1887/4108512>) rather than from the paper's prose: a one-compartment system in the unbound concentration, clearance scaled to Cockcroft-Gault creatinine clearance and weight, and saturable albumin binding applied as an output transformation, so the kinetics stay linear and the one-compartment solution is exact.

The page draws free and total concentration against the MIC, reports the fraction of the interval above it, compares every regimen in the same patient, and runs the probability of target attainment two ways: against MIC at this patient's renal function, and against renal function at this MIC. Organisms come from the EUCAST v15.0 clinical breakpoint tables, including Pseudomonas, Acinetobacter and Enterococcus, which are on the list because ceftriaxone has no breakpoint against them at all.

- The model reproduces three of the paper's four published target-attainment thresholds exactly: 2 g/12 h intermittent reaching 90% at a creatinine clearance of 90 mL/min, continuous 2 g/24 h holding across 0-180, and, on the stricter 4 x MIC target, continuous infusion holding to 120. The fourth, 2 g/24 h intermittent at a clearance of 60, comes out at 85% rather than the 90% the paper's "0-60" implies; the checks record that rather than tune it away.
- After a 2 g bolus in the reference patient the model gives a total-drug half-life of 6.4 h, inside the 6-9 h usually quoted, while free drug halves in 3.1 h. That gap is the whole argument: binding desaturates as the concentration falls, so the bound pool empties more slowly than the free one, and the free curve the target is read from falls faster than the half-life anyone quotes.
- Albumin moves the binding capacity linearly, centred on 29 g/L: 64% of the reference capacity at 20 g/L and 144% at 40. The authors nonetheless concluded albumin need not drive dose adjustment, because a higher free fraction is met by a higher clearance of free drug, and the page says so.
- The model multiplies the volume of distribution by 2.5 for intermittent dosing. The authors call this a sampling artefact and say their conclusions do not turn on it. The page uses the published value and flags it wherever an intermittent curve is drawn, because it flatters both the peaks and the troughs of the arm it is meant to be arguing against.

Checks are in `abx/tests/`, same arrangement as `pkpd/tests/`.

Regimens are labelled against the Amsterdam UMC adult guideline (<https://amsterdamumc.adult.nl.antibiotica.app/>), which gives ceftriaxone 2 g once daily as standard and 2 g twice daily as its high dose and as its answer to an organism reported I, and which tells you to dose beta-lactams continuously where possible after a loading dose. EUCAST's I is handled as what it is since 2019 - susceptible at increased exposure - with buttons for either edge of the band.

### What is next here, and what is blocking it

- **Cefotaxime** is the obvious second drug: same class, same target, and Aardema et al. ran the Dutch randomised comparison in critical care (J Antimicrob Chemother 2020, <https://doi.org/10.1093/jac/dkz463>), 1 g every 6 h against 4 g/24 h continuous after a 1 g load, where 89.3% of the continuous arm held a total concentration of 4 mg/L against 50% of the intermittent arm. Those are two regimens and a validation target handed over ready-made. What is missing is a population model: that paper reports measured concentrations, not parameters. Cefotaxime also has an active metabolite, desacetylcefotaxime, which the trial measured, so a faithful model is two substances rather than one and cannot reuse the ceftriaxone shape unchanged.
- **A second ceftriaxone model** exists and would be worth drawing alongside the first, the way the propofol page carries three: Meenks et al. (Int J Clin Pharmacol Ther 2022, <https://doi.org/10.5414/CP204181>), two compartments, unbound, 91 critically ill patients, splitting hepatic from renal clearance. Paywalled.
- **Vancomycin and the aminoglycosides** each need a new pharmacodynamic layer rather than new plumbing: AUC24/MIC over a day for the first, Cmax/MIC with a toxicity trough for the second.
- The slow part of every one of these is finding a model whose equations are fully published, not writing the code. Where the main text is incomplete, the author's thesis in a university repository has twice been the answer.

## kidney

CRRT effluent dose corrected for predilution and downtime, filtration fraction and drug clearance (unbound fraction × effective effluent), with definitions from Neri et al. (Crit Care 2016, <https://doi.org/10.1186/s13054-016-1489-9>); kinetic eGFR after Chen (J Am Soc Nephrol 2013, <https://doi.org/10.1681/ASN.2012070653>) with a CKD-EPI 2021 baseline (Inker et al., N Engl J Med 2021, <https://doi.org/10.1056/NEJMoa2102953>). For education and cross-checking, not a prescription.

## pkpd

Any schedule of a sedative and an opioid, through published population models, solved exactly with the matrix exponential rather than stepped. A dose row is a bolus (with its own injection time, so 200 mg over 10 s is the short infusion it really is), an infusion step (in whatever unit the pump is set in — mg/kg/h, mg/h, µg/kg/min, µg/h, ng/kg/min — running for a length or until a timestamp), or a target handed to a simulated target-controlled pump. Overlapping steps add, so stepped and tapered schemes can be built as they are given. Every drug is one linear system `dx/dt = Ax + bu`, which is what lets a three-compartment drug and a drug with two metabolites share a solver.

Up to six drugs run at once, each with its own schedule and its own model, because that is how they are actually given — midazolam for a day, then propofol, with morphine throughout. One is the drug the page follows in detail; the rest are drawn beside it. Sedatives: propofol on three models, midazolam, remimazolam, dexmedetomidine, ketamine and esketamine. Opioids: remifentanil, fentanyl, sufentanil, alfentanil, morphine, piritramide, methadone. Patient factors: age, weight, height, sex, the fat-free and lean body masses the models compute (with an override), creatinine as eGFR, and albumin.

A case can be handed to someone else: `Copy a link to this case` puts the whole thing - drugs, doses, patient, multipliers - into the URL, about 600 characters for a four-drug case. A link is text someone else wrote, so everything in it is validated on the way in against the same rules as saved state, including that each row's unit is one its drug is actually written in; a malformed or hostile link falls back to what was already there rather than breaking the page.

A syringe belongs to a dose rather than to a drug: every row carries its own concentration, so the same propofol can be given as 1% by hand and run as 2% from the pump, and every row says what it comes to in mL/h. A drug can hold more than one card, one per line, added with `+ another line`; the cards are merged into one system, because a drug given through two lines is still one drug in one patient. `Round rates to a pump's steps` restricts delivery to whole steps of 0.01, 0.1 or 1 mL/h, applied inside the TCI control loop so the pump corrects for its own rounding on the next step. For a fixed rate that bites — remifentanil's 16.8 mL/h becomes 17, giving 850 µg/h instead of 840 — but a correcting pump absorbs it: propofol held at 3 µg/mL on a 1 mL/h grid stays within 0.003 µg/mL and delivers 0.02% more.

Variability is drawn, not asserted. `Show how much patients differ` samples forty virtual patients from the between-patient variance each paper reported and shades the band containing eight of ten of them — for propofol, Eleveld's 92% on the central volume, 55% on clearance and 101% on ke0, which turns a wake-up time of 17 minutes into a range of roughly 9 to 27 with some patients outside it altogether. A fixed seed keeps the band stable between redraws. Drugs whose papers did not publish the numbers (midazolam, dexmedetomidine, the opioids) get no band and say so.

Propofol and midazolam are modelled on each other, in both directions and in both senses, from three studies in the same eight Leiden volunteers. Midazolam slows propofol's three clearances (Vuyk 2009) and propofol cuts midazolam's central volume and two of its clearances (Lichtenbelt 2010); both papers fit every parameter as value x e^(alpha(covariate - median)), so against no co-drug the median cancels and what remains is a plain multiplier that lays over whichever propofol model is selected. Rebuilt from the printed tables the arithmetic returns each paper's own sentence: propofol Cl1 1.94 to 1.61 L/min and Cl2 2.86 to 1.52 at 225 ng/mL of midazolam, midazolam V1 5.37 to 2.98 L and Cl1 0.39 to 0.31 at 1.2 ug/mL of propofol. Both studies held the background drug at one steady concentration, so the page does too: it uses each drug's average across the dosing window, prints both, and holds them at the highest concentration either study reached rather than carrying an exponential past its data.

One correction was needed. Lichtenbelt's table 2 prints the heart-rate coefficient on midazolam's fast distribution clearance as 3.10e-3. At that size it reproduces none of the three heart rates in table 3 of the same paper, and it could not carry the significance mark the table gives it against a standard error of 6.69e-3; at 3.10e-2 it reproduces all three to three figures. The page uses 3.10e-2 and the tests pin it to that table.

The effects come from a response surface fitted to the same volunteers (Olofsen et al., chapter 6 of Lichtenbelt's dissertation). It is receptor occupancy rather than an effect site, which is how midazolam gets a time course without anyone inventing the ke0 it has never been published with, and it is the only model on the page that was never refereed - a thesis chapter with no journal reference - which the panel says on screen. For pressure, pulse and cardiac output the two drugs are additive, so those predictions are complete and reproduce the chapter's own simulation table: mean pressure 70.2 mmHg at 1.16 ug/mL of propofol alone, 78.8 at 0.19 with 39.7 ng/mL, heart rate 50.8 and cardiac output 5.73. For sedation they are synergistic. The chapter gives the strength of the interaction at its peak (0.325) and the mixture where it peaks, 4.688 ng of propofol per ng of midazolam, but never the shape of the curve between there and either axis, so BIS is drawn as a band between no interaction and the strongest one rather than as a line. What the band is for is the chapter's own argument: BIS 50 takes 6.7 ug/mL of propofol alone and the same model puts the mean pressure that follows at 34 mmHg, or 513 ng/mL of midazolam alone at 59 mmHg, or the two together at 0.58 and 123 at 71 mmHg.

Each of those papers also fitted one haemodynamic covariate - mean arterial pressure on propofol, heart rate on midazolam - and those are in the patient box, kept apart from the what-if multipliers because they are the only fitted haemodynamic covariates either model has. The pressure the surface predicts is not fed back into the kinetics, because neither paper did that.

Kinetics stay independent between every other pair of drugs, which the page states as an assumption rather than a finding. Opioids are added to each other on the MAC-reduction scale; any other two sedatives are never added, because the response surface for those pairs is not among the models here and the hypnotics are synergistic with each other. Those effect curves belong to one drug alone, and the page says so on screen whenever that matters.

Methadone: Henthorn & Kharasch (Clin Pharmacol Ther 2026, <https://doi.org/10.1002/cpt.70147>); QT slopes from Csajka et al. (Clin Pharmacokinet 2016, <https://doi.org/10.1007/s40262-016-0415-2>).

Propofol with midazolam: Vuyk et al. (Anesth Analg 2009, <https://doi.org/10.1213/ane.0b013e31819e4058>); Lichtenbelt et al. (Anesth Analg 2010, <https://doi.org/10.1213/ANE.0b013e3181da91bb>); the response surface is chapter 6 of Lichtenbelt's Leiden dissertation, 2013, open access (<https://hdl.handle.net/1887/20616>), unpublished elsewhere.

Propofol: Eleveld (Br J Anaesth 2018, <https://doi.org/10.1016/j.bja.2018.01.018>, with its corrigendum, <https://doi.org/10.1016/j.bja.2018.05.045>), with or without an opioid; Schnider (Anesthesiology 1998, <https://doi.org/10.1097/00000542-199805000-00006>, and 1999, <https://doi.org/10.1097/00000542-199906000-00003>); Marsh (Br J Anaesth 1991, <https://doi.org/10.1093/bja/67.1.41>) with ke0 1.21/min (Struys et al., Anesthesiology 2000, <https://doi.org/10.1097/00000542-200002000-00021>) or the Diprifusor's 0.26/min.

Opioids: remifentanil (Minto et al., Anesthesiology 1997, <https://doi.org/10.1097/00000542-199701000-00004>, with its age-dependent ke0); fentanyl (Bae et al., Br J Anaesth 2020, <https://doi.org/10.1016/j.bja.2020.06.066>, allometrically scaled, with Scott and Stanski's ke0 of 0.147/min); sufentanil (Gepts et al., Anesthesiology 1995, <https://doi.org/10.1097/00000542-199512000-00010>, with ke0 = ln 2 ÷ 6.2 min from Scott et al., <https://doi.org/10.1097/00000542-199101000-00007>); alfentanil (Maitre et al., Anesthesiology 1987, <https://pubmed.ncbi.nlm.nih.gov/3099604/>, with ke0 = ln 2 ÷ 1.1 min from Scott et al., <https://doi.org/10.1097/00000542-198503000-00005>). The four are put on one scale by the concentration that halves the MAC of isoflurane — remifentanil 1.37, fentanyl 1.67, sufentanil 0.145 and alfentanil 28.8 ng/mL (Lang et al. 1996, <https://doi.org/10.1097/00000542-199610000-00006>; McEwan et al. 1993, <https://doi.org/10.1097/00000542-199305000-00009>; Brunner et al. 1994, <https://doi.org/10.1093/bja/72.1.42>; Westmoreland et al. 1994, <https://doi.org/10.1213/00000539-199401000-00006>) — so the interaction models can be applied to whichever opioid is chosen.

Other sedatives: midazolam from Zomorodi et al. (Anesthesiology 1998, <https://doi.org/10.1097/00000542-199812000-00020>), with the Ramsay C50 ladder from its companion pharmacodynamic paper, Somma et al. (<https://doi.org/10.1097/00000542-199812000-00021>); remimazolam and its metabolite CNS 7054 from Chen et al. (Pharmaceutics 2024, <https://doi.org/10.3390/pharmaceutics16091122>, open access), cross-checked against Schüttler et al. (Anesthesiology 2020, <https://doi.org/10.1097/ALN.0000000000003103>). Morphine with M3G and M6G from Franken et al. (Clin Pharmacokinet 2016, <https://doi.org/10.1007/s40262-015-0345-4>, open access), whose metabolite clearances carry fitted effects of eGFR and albumin. Dexmedetomidine from Hannivoort et al. (Anesthesiology 2015, <https://doi.org/10.1097/ALN.0000000000000740>) for the kinetics and Colin et al. (Br J Anaesth 2017, <https://doi.org/10.1093/bja/aex085> and <https://doi.org/10.1093/bja/aex086>) for the effects. It is the one drug here whose pharmacodynamics are richer than its kinetics: five effect sites on the same plasma, equilibrating at different speeds, covering the bispectral index, the MOAA/S sedation score, mean arterial pressure and heart rate. Rousability is modelled, so the BIS chart carries two curves — the patient left alone and the same patient spoken to — and the gap between them is the drug's signature. References found through PubMed.

Target-controlled infusion is simulated, not approximated: the rate that lands the plasma on target at the end of each control step is solved from the same matrices as everything else (the scheme STANPUMP implements), and effect-site targeting follows Shafer & Gregg (J Pharmacokinet Biopharm 1992, <https://doi.org/10.1007/BF01070999>) — run flat out while the peak the effect site would reach if everything stopped now is still under target, then hold. It compiles to an ordinary list of infusion steps, so every chart and offset time downstream is blind to whether a person or a pump chose the rates. It is the arithmetic a pump does, not a pump.

The page reports when the effect-site concentration peaks after a bolus, how long it keeps rising after the last dose, and when it falls below a wake-up level (by default Schnider's age-adjusted C50 for no response to voice, 2.9 − 0.022 × age µg/mL), to half and to a fifth; how the time to wake grows with the length of the last infusion (the effect-site version of Hughes's context-sensitive half-time, Anesthesiology 1992, <https://doi.org/10.1097/00000542-199203000-00003>); where the drug is; with Eleveld, the BIS (slopes as in its Table 3: 1.89 below Ce50, 1.47 above; its text equation swaps them); and, with an opioid, the chance of tolerating laryngoscopy on the hierarchical model of Bouillon et al. (Anesthesiology 2004, <https://doi.org/10.1097/00000542-200406000-00006>) and a wake-up level lowered by the opioid as Mertens et al. measured (Anesthesiology 2003, <https://doi.org/10.1097/00000542-200308000-00016>). Because the opioid is itself falling, that level rises again as it wears off, and the page solves for the moment the two curves cross.

Two caveats on the interaction, stated on the page as well. Bouillon's own tables are behind a paywall, so its parameters are taken from the open-source Python Anesthesia Simulator, which cites the paper; Hannivoort et al.'s pooled reanalysis of the same structure (Br J Anaesth 2016, <https://doi.org/10.1093/bja/aew060>) gives a propofol Ce50 of 7.58 µg/mL against the 8.44 used here, a remifentanil concentration of 1.36 ng/mL to halve it against 1.12, and a slope of 5.22 against 5.1. And the opioid effect on waking is a one-parameter hyperbola fitted to Mertens's two published concentrations, not a published equation.

Four more caveats, all on the page too. Franken does not print the covariate medians it normalised to, so the absolute M3G and M6G concentrations carry that uncertainty while the proportional effects of eGFR and albumin are exact. Somma's abstract gives a C50 for each Ramsay score but not the slope, so midazolam's thresholds are drawn and no probability is claimed; midazolam has no published effect site here either, so plasma is what is shown. Chen's and Schüttler's remimazolam models disagree about offset by a factor of three because Chen's steady-state volume is nearly twice as large, and their ke0 values differ fivefold (venous against arterial) — both are offered rather than one being picked. And nothing in the literature maps an albumin, a capillary leak or a blood loss onto a propofol volume, so the critical-illness controls are plain multipliers on the volumes and clearances, labelled as a sensitivity test rather than a model of critical illness; kidney function and albumin act only where they were actually fitted, on the morphine metabolites.

Checked:

- Eleveld's reference patient (a man of 35 years, 70 kg, 170 cm, no opioid) gives V1 6.28, V2 25.5, V3 273 L and CL 1.79 L/min as in Table 2, and Q2 1.83 L/min as in the corrigendum; with an opioid, V3 168 L and CL 1.62 L/min, as stanpumpR computes. After a bolus, Ce peaks at 2.91 min (stanpumpR: about 2.9).
- Marsh peaks 1.61 min after a bolus with ke0 1.21/min and 4.50 min with 0.20/min, the 1.6 and 4.5 min of Struys et al.; with 0.26/min at 3.92 min (quoted as about 4 by Liu et al., Eur J Anaesthesiol 2006, <https://doi.org/10.1017/S0265021506000196>).
- The Schnider model at its reference covariates peaks 1.53 min after an instant bolus and 1.68 min after an 18 s injection, the median injection time in the study's volunteers; the paper predicted 1.69 min.
- Roberts's manual 10-8-6 scheme (Anaesthesia 1988, <https://doi.org/10.1111/j.1365-2044.1988.tb09061.x>), built as three infusion steps after a 1 mg/kg bolus and designed for a blood concentration of 3 µg/mL, gives 2.6–3.7 µg/mL on Marsh from 2 minutes to 2 hours (measured: 3.67). It is one of the page's cases.
- For stanpumpR's comparison patient (40-year-old man, 70 kg, 170 cm, 2 mg/kg then 100 µg/kg/min), plasma reaches 22.3 and 32.8 µg/mL after the bolus and Ce is 3.0 and 2.8 µg/mL at 30 minutes on Eleveld and Schnider, as stanpumpR reports.
- The opioid parameters reproduce their papers: Minto's V1 5.12 L and CL 2.61 L/min at 40 years and a lean body mass of 55.3 kg, with ke0 0.595/min falling to 0.385 at 70 years; Bae's V1 10.1 L and CL 0.704 L/min at 70 kg, scaling as weight<sup>1.23</sup> and weight<sup>0.313</sup>; Gepts's V1 14.3 L and steady-state volume 339 L; Maitre's V1 7.77 L and CL 0.356 L/min for a man under 40, 15% larger V1 in women and clearance 0.275 L/min at 70 years.
- Remifentanil's offset barely depends on the infusion: plasma halves in 2.1 min after 1, 3 or 8 hours and the effect site in 4.3 min, against the 3.2 ± 0.9 min and 5.4 ± 1.8 min Kapila et al. measured after 3 hours (Anesthesiology 1995, <https://doi.org/10.1097/00000542-199511000-00009>); their alfentanil values, 47 ± 12 and 54 ± 48 min, bracket the 36 min this page gives. Sufentanil stays ahead of alfentanil at 1, 3 and 8 hours (8, 19 and 31 min against 24, 36 and 42), converging as the case lengthens, as Shafer and Varvel predicted for operations shorter than 6–8 hours (Anesthesiology 1991, <https://doi.org/10.1097/00000542-199101000-00010>).
- Each opioid ke0 comes from a different study than its kinetics, which moves the time to peak, exactly as Minto et al. warned (Anesthesiology 2003, <https://doi.org/10.1097/00000542-200308000-00014>): the page's peaks after a bolus are remifentanil 1.43 min (1.2 at 20 years, 2.3 at 80), fentanyl 4.25, sufentanil 7.06 and alfentanil 2.99 min, against the 1.6, 3.6, 5.6 and 1.4 min stanpumpR holds its models to. The three-model table lists each, so the shift is visible rather than hidden.
- The interaction behaves as published at its anchor points: the propofol Ce50 for tolerating laryngoscopy is 8.44 µg/mL alone and exactly half that at 1.12 ng/mL of remifentanil, falling to 3.07 at 2 and 1.91 at 4 ng/mL; the fitted wake-up level reproduces Mertens's 3.5 µg/mL with no remifentanil and 0.6 µg/mL at 7 ng/mL, and passes through 1.47 at 2 ng/mL.
- The exact solution matches a Runge–Kutta integration to 5 × 10⁻¹⁴ over a schedule of three boluses and three overlapping infusion steps, and to 4 × 10⁻¹³ for a single bolus followed over 90 minutes. The seven-state remimazolam system (parent, effect site, transit and two metabolite compartments) and the four-state morphine system match it to 2 × 10⁻⁷ at a 2 × 10⁻⁵ min step, and morphine's mass balance — what is still in the body plus what has left — closes to 0.02 mg over 5 hours.
- Midazolam reproduces Zomorodi: V1 32.2 L, steady-state volume 330.2 L, a terminal half-life of 15.1 h against the paper's 15, and a steady-state plasma of 38.8 ng/mL per mg/h. Somma's residual-anaesthetic term is 256 ng/mL at the end of surgery and 120 ng/mL four hours later.
- Remimazolam reproduces Chen: clearance 1.21 L/min and steady-state volume 62.1 L at 60 kg, and the BIS falls to 65.3 at the IC50 of 504 ng/mL, half its maximum effect from a baseline of 92.5. Its context-sensitive half-time after a four-hour infusion is 21 min, against the 6.8 ± 2.4 min Schüttler simulated on his own model — a disagreement the page reports rather than hides.
- Morphine reproduces Franken: clearance 47.5 L/h and steady-state volume 433 L. The fitted covariates reproduce the paper's own simulations — dropping eGFR from 90 to 50 mL/min multiplies metabolite clearance by 0.673 against the ~0.69 its figure shows, and albumin from 35 to 25 g/L by 0.691 against its 0.667. At 2 mg/h for 48 hours, M6G rises from 115 ng/mL at eGFR 90 to 419 at eGFR 10 while morphine itself stays at 41.7, which is the point of showing it.
- Target-controlled infusion does what a pump does. Plasma targeting holds 3 µg/mL to within 0.02 µg/mL at every step after the first minute. Effect-site targeting reaches 95% of a 3 µg/mL target in 2.6 min and peaks at 3.001 — no overshoot — while the plasma it drives through peaks at 15.9 µg/mL on the way, which is the behaviour that distinguishes the two modes. A two-day effect-site TCI compiles to 755 steps in 21 ms and holds its target to within 0.03 µg/mL after the first hour.
- Methadone is modelled as two drugs. Henthorn & Kharasch 2026 gave 64 healthy adults 6 mg of racemic methadone hydrochloride intravenously and followed R(-), S(+) and both EDDP enantiomers in plasma and urine for 96 h. R(-) is the opioid, S(+) carries most of the QT risk, and S(+) stands higher in plasma from the first sample because every S volume is 0.60 of its R twin. The fourteen-state system reproduces the paper's own clearance split (R: 25% renal, 23% to EDDP, 51% unmeasured; S: 16, 34, 50) and, simulating the study's own dose, returns 20% of the R(-) and 14% of the S(+) in urine over 96 h against the measured 20 +/- 7 and 15 +/- 6. CYP2B6 genotype is selectable and acts only on the formation of EDDP, so *6/*6 slows total R(-) clearance by a tenth rather than by half. Table 2's weight term is printed as an unnormalised power of body weight, which cannot be read literally; the exponent is the paper's and the page normalises it to the 74 kg its volunteers averaged.
- The QT line is a graft and says so. Csajka 2016 gives 19.2 ms per 1000 ng/mL of S(+) and 9.9 for R(-) in patients on daily oral methadone. The two slopes come from separate models in the same patients, so they are shown side by side and never added, and what is drawn is the rise rather than the interval, because the intercepts belong to that cohort.
- Piritramide reproduces Bouillon's three stated half-lives almost exactly: 0.048, 1.335 and 10.398 h against 0.05, 1.34 and 10.43. After a 24 h infusion plasma halves in 6.4 h at 47 years and 9.2 h at 75, against the paper's simulated 7 and 10.5. Methadone reproduces Ward's table at 70 kg, with a steady-state volume of 581 L against adult estimates of 597 for R and 345 for S, and a terminal half-life of 45 h.
- Ketamine is carried in micromoles, not milligrams, because its model follows the parent into norketamine and on into two further metabolites, and those four substances have four different molecular weights. Conversion conserves molecules, not mass, so a mass-balance chain has to be molar or it leaks. Doses are typed and reported in milligrams; concentrations are drawn in nmol/mL, the unit Kamp reports and the only one in which parent and metabolites can share an axis.
- Ketamine and esketamine are kept apart because their enantiomers are. Kamp's model gives each its own two-compartment kinetics with the R forms cleared 11.5 to 49.3% more slowly, so after a racemic dose R stands higher than S — R/S 1.08 at the end of the study's own three-hour escalating infusion, matching the paper's observation of higher peak R than S. A racemic dose splits half into each enantiomer, an esketamine dose goes entirely into S, and an equipotent esketamine regimen lands S-ketamine at 1.160 nmol/mL against 1.162 from the racemate. The check that pins the transit compartments down is the delay: norketamine peaks 18 min after ketamine, against the 17 min the paper measured. Cardiac output reproduces Kamp 2021 exactly at both anchors — +25% at an S-ketamine effect-site concentration of 1.68 nmol/mL and −25% at an S-norketamine concentration of 0.673 — and the twenty-state system matches Runge–Kutta to 5 × 10⁻⁷.
- Dexmedetomidine's effects reproduce every figure Colin states independently of the tables: the stimulated C50 comes out at 2.63 × (1 + 1.71) = 7.13 ng/mL against the paper's 7.13; the MOAA/S C50 for the background-noise cohort at 0.428 × (1 − 0.316) = 0.293 against its 0.29; mean arterial pressure crosses back through baseline at 2.43 ng/mL against its "≈2.4" and saturates at +43.0% against its 43%; and baseline MAP rises 5.2% per decade, as stated. Heart rate floors at 22.5 beats/min with an initial slope of 4.37 per ng/mL, and the eight-state system matches Runge–Kutta to 2 × 10⁻⁷.
- Dexmedetomidine reproduces Hannivoort at 70 kg: V1 1.78 L, steady-state volume 84.1 L, clearance 0.686 L/min and intercompartmental clearances summing to 3.58 L/min, with volumes scaling linearly on weight and clearances as weight^0.75. The terminal half-life comes out at 2.18 h, inside the 2–3 h usually quoted, and 0.7 µg/kg/h in a 70 kg patient settles at 1.19 ng/mL — the bottom of the 1–8 ng/mL range Hannivoort's volunteers were targeted to. A 1 µg/kg load over 10 min on top of that peaks at 2.86 ng/mL as the load finishes.
- eGFR is the four-variable MDRD equation, the one Franken's covariates were fitted against: 68 mL/min/1.73m² for a 70-year-old man with a creatinine of 100 µmol/L, 51 for a woman of the same age and creatinine.

For education; real patients vary widely around these population curves, the drugs are assumed not to change each other's kinetics, and the target-controlled infusion is a simulation of a pump's arithmetic, not a pump.

## stats

Pre-test to post-test probability with likelihood ratios and a 100-patient picture; two-proportion sample size and power (Fleiss, no continuity correction); Fisher's exact test and the fragility index (Walsh et al., J Clin Epidemiol 2014, <https://doi.org/10.1016/j.jclinepi.2013.10.019>). Checked: 1251 per arm for 30% vs 25% at 80% power; Fisher p = 0.4857 for the tea-tasting table.

## vectorise

Traces a schematic, chart or line drawing saved as JPG (or PNG, WebP, GIF) into an SVG or a clean PNG. The image is never uploaded; the work is done in web workers. Photographs are not suitable, and the page says so.

**Shapes.** The page finds the drawing's flat colours, writes each blurred edge pixel as a mix of two of them, and uses the proportions to place edges between pixels (marching squares on the upsampled coverage). Outlines are fitted with lines, circles, ellipses and Bézier curves (Schneider, Graphics Gems, 1990). Lines become filled outlines.

**Text.** Lines of text are found at any angle and read with [Tesseract.js](https://github.com/naptha/tesseract.js). Each line is then drawn in 31 open font families and compared with the image's own pixels, which decides the font, size, weight, position and look-alike characters (hyphen or dash, 0 or O, x or ×). Arial, Times New Roman, Courier New, Calibri, Cambria, Georgia and Segoe UI have open fonts with the same measurements; anything else gets the closest match. A word that no font reproduces is traced instead. Each line can be corrected, given another font, or traced, and one switch turns recognition off for the whole drawing. The output is then what the tracer alone makes.

Tesseract, opentype.js and the fonts come from jsDelivr at first use, about 10 MB. Without a connection the page traces everything.

### Checks

Traced shapes, compared with the same drawing rendered at four times the size. Mean error per colour channel, on a scale of 0–255:

| Drawing | JPG, enlarged | Traced |
|---|---|---|
| Breathing circuit, 900 × 560 | 2.21 | 0.70 |
| Breathing circuit, 1800 × 1120 | 1.19 | 0.44 |
| Chart with gridlines and small text, 800 × 600 | 2.62 | 1.52 |
| Chart, 1600 × 1200 | 1.50 | 0.93 |

Text, on ten synthetic drawings at two sizes, saved as JPG (quality 0.6–0.7). A word counts as right only if every character is:

| Drawings | Words | Right at first try | Right now |
|---|---|---|---|
| Five used to build the method | 552 | – | 540 (98%) |
| Three added later | 304 | 251 (83%) | 296 (97%) |
| Two added last | 240 | 200 (83%) | 228 (95%) |

The faults found on the later drawings were fixed, so the last column flatters the method. For a new drawing, the 83% is the better guide. Of the 32 words not right now, 27 were traced, which keeps their shape, and 5 were set with a wrong character. Five small marks were read as text that was not there. So check numbers and units against the original.

Text under about 14 px high that is not recognised comes out misshapen. Sub- and superscripts and characters that touch each other are the most likely to be missed. The checks are in `vectorise/tests/`.

For education; none of these pages is a medical device.
