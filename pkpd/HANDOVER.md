# Where this page stands

A note to whoever picks this up next, including a future me. `README.md` in the repo
root says what the page *does*; this says how it is built, what rules it follows, and
what is left.

## The one rule

**A number appears only if a paper published it.** Where something is missing, the page
says so on screen rather than filling the gap with a plausible default. That is why
midazolam has no effect site, why morphine and piritramide and methadone sit outside
the MAC-reduction scale, and why the propofol–midazolam BIS prediction is a band rather
than a line. The "critical illness" sliders are labelled a sensitivity test, not a
model, because nobody has fitted those covariates.

Three places where a source contradicted itself. In each the page follows the reading
that reproduces the paper's *own* simulations, and says so on screen:

- Lichtenbelt 2010 prints the heart-rate term on midazolam's fast distribution
  clearance as 3.10e-3. At that size it reproduces none of the three heart rates in the
  same paper's Table 3 and could not carry the significance mark it is given. 3.10e-2
  reproduces all three to three figures.
- Olofsen's thesis chapter gives an EC50 for mean pressure that its own kon, koff and
  gamma do not produce; the gamma implied is 1.191, the printed one 1.91, and 1.91 is
  what reproduces its simulated pressures.
- Henthorn 2026 prints the weight term as an unnormalised power of body weight, which
  would put V3 in the tens of thousands of litres. The exponent is the paper's; the
  page normalises to the 74 kg its volunteers averaged.

## How it is put together

One file, `index.html`, inline CSS and JS, no build step and no dependencies. The model
lives between `// MODEL START` and `// MODEL END` so the checks can lift it out and
call it directly.

Every drug is one linear system `dx/dt = Ax + bu` with an arbitrary number of states,
solved exactly by the matrix exponential of the augmented system rather than stepped.
That is what lets a three-compartment drug, a drug with two metabolites and a racemate
with fourteen states share one solver. Anything nonlinear cannot ride on it: the
propofol–midazolam receptor model is integrated separately with Runge-Kutta, and the
propofol–midazolam kinetic interaction is applied as a constant covariate per case,
which is also how both papers simulated it.

Edits were made with small Python splice scripts that assert each anchor string occurs
exactly once before writing. PowerShell here-strings eat JS template-literal backticks;
use Python for anything containing them.

## Checks

`pkpd/tests/` — 66 model checks, 173 feature checks, 75 driven UI states, a panel sweep over
every drug, and a share round-trip. See the README there. Run all four before committing; they have caught
every regression that mattered, including three cases where my own test was wrong and
the model was right.

Two traps worth knowing. The block between `// MODEL START` and `// MODEL END` is also
the checks' API, so a helper that looks unused in `index.html` may be called only from
`tests/mkfeat.py` — grep both before deleting one. And the UI checks are the only thing
that can catch a model wired to nothing: Colin's three dexmedetomidine endpoints were
implemented, tested at the model level, and unreachable on screen for months because
the drug's entry listed no endpoints. `mkdrive.py` now asserts, for every drug, whether
the effect panel should appear and whether the main chart may draw an effect-site line, and
`mksweep.py` does the same exhaustively with expectations read out of the source. Both were
confirmed against a copy with the bug put back, because a check that cannot fail is worthless.

## What is left

In the order I would do it:

1. **Breathing.** The page models sedation depth, pressure, pulse and output, and says
   nothing about ventilation. Nieuwenhuijs, Olofsen, Dahan et al., *Anesthesiology*
   2003;98:312–22 (doi 10.1097/00000542-200302000-00008) published a propofol–
   remifentanil response surface on resting ventilation using the same receptor
   formulation already implemented here for propofol–midazolam, and found the
   respiratory interaction strikingly synergistic while remifentanil did nothing to
   BIS. That contrast — the danger is invisible on the monitor you are watching — is
   the best teaching point left. Paywalled, but the propofol–midazolam surface was
   recovered from an open Leiden thesis, so look for the author's thesis first.
2. **Patients rather than volunteers.** Almost every model here is healthy volunteers
   or elective surgery. Zomorodi's midazolam (post-cardiac-surgery ICU) is the
   exception. An ICU propofol population model offered alongside Eleveld would turn the
   sensitivity sliders into something fitted.
3. **Days, not hours.** ICU sedation runs for days and none of these models include
   tolerance or changing organ function. The page will extrapolate a 72-hour infusion
   with fixed clearance and currently does not warn.
4. **The CRRT page.** M6G and CNS 7054 are renally cleared and `kidney/` already
   computes drug clearance on CRRT. The two could talk.
5. **Methadone enantiomer PD.** R(−) carries the opioid effect but there is no
   published analgesic effect site for either enantiomer, so the page draws plasma.

## Sources that could not be reached

- Olofsen et al., *Adv Exp Med Biol* 2001;499:303–8 (doi 10.1007/978-1-4615-1375-9_48)
  defines the interaction function I(Q). Without it the propofol–midazolam BIS surface
  is known only at three mixtures, which is why that prediction is a band. Getting this
  would turn the band into a line.
- Minto et al., *Anesthesiology* 2000;92:1603–16 — the response-surface method paper.
  Not needed for anything implemented, but it is the reference the thesis chapter
  builds on.
