import re, pathlib
# Paths are relative to this file so the harness runs from a fresh clone.
HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "index.html"
OUT  = HERE / "build"
OUT.mkdir(exist_ok=True)

model = re.search(r"// MODEL START\n(.*?)// MODEL END", PAGE.read_text(encoding="utf-8"), re.S).group(1)

tests = r"""
const out=[];let fails=0;
const f=(x,d=3)=>Number.isFinite(x)?x.toFixed(d):String(x);
function chk(name,got,want,tol){const ok=Math.abs(got-want)<=tol;if(!ok)fails++;
 out.push((ok?'PASS  ':'FAIL  ')+name+': got '+f(got)+' want '+f(want)+' +/- '+tol)}
function note(s){out.push('      '+s)}

// ---- the parameters, straight out of the control stream ----------------------------------------
{const p=cefParams({wt:70,clcr:76.1,alb:29,intermittent:false});
 chk('clearance at the model reference (L/h)',p.CL,6.79,0.005);
 chk('volume at 70 kg, continuous (L)',p.V,30.3,0.005);
 chk('Bmax at the reference albumin of 29 g/L (mg/L)',p.bmax,113,1e-9);
 chk('KD (mg/L)',p.kd,11.5,1e-9);
 const q=cefParams({wt:70,clcr:76.1,alb:29,intermittent:true});
 chk('intermittent dosing multiplies the volume by 2.5',q.V/p.V,2.5,1e-9);
 // the renal term is normalised to weight before the allometric term, so weight does not count twice
 const a=cefParams({wt:100,clcr:76.1,alb:29,intermittent:false});
 chk('clearance at 100 kg and the same creatinine clearance',
  a.CL,6.79*(70/100)*Math.pow(100/70,0.75),1e-9);
 chk('clearance is proportional to creatinine clearance',
  cefParams({wt:70,clcr:152.2,alb:29,intermittent:false}).CL,2*6.79,1e-9);
 chk('volume is proportional to weight',cefParams({wt:140,clcr:76.1,alb:29,intermittent:false}).V,60.6,1e-9);
}
// ---- albumin moves the binding capacity, linearly and centred on 29 ----------------------------
{const lo=cefParams({wt:70,clcr:76.1,alb:20,intermittent:false}).bmax;
 const hi=cefParams({wt:70,clcr:76.1,alb:40,intermittent:false}).bmax;
 chk('Bmax at albumin 20 g/L',lo,113*(1+0.0399*(20-29)),1e-9);
 chk('Bmax at albumin 40 g/L',hi,113*(1+0.0399*(40-29)),1e-9);
 note('albumin 20 leaves '+f(100*lo/113,0)+'% of the reference binding capacity, albumin 40 gives '
  +f(100*hi/113,0)+'%');
 chk('clearance does not move with albumin',
  cefParams({wt:70,clcr:76.1,alb:15,intermittent:false}).CL,6.79,1e-9);
}
// ---- binding: the two directions must be each other's inverse ----------------------------------
{const p=cefParams({wt:70,clcr:76.1,alb:29,intermittent:false});
 let worst=0;
 for(const ct of [0.5,1,5,20,50,100,200,400,800]){
  const cu=freeOf(p,ct);worst=Math.max(worst,Math.abs(totalOf(p,cu)-ct)/ct)}
 chk('free and total invert each other across three orders of magnitude',worst,0,1e-9);
 chk('nothing in gives nothing out',freeOf(p,0),0,1e-12);
 // the published binding is 85-95% at ordinary concentrations
 const fu50=fuOf(p,freeOf(p,50)),fu150=fuOf(p,freeOf(p,150));
 note('at a total of 50 mg/L the unbound fraction is '+f(100*fu50,1)+'%, at 150 mg/L '+f(100*fu150,1)
  +'%; the literature quotes 85-95% bound, i.e. 5-15% free');
 chk('binding saturates, so the unbound fraction rises with concentration',fu150>fu50?1:0,1,0);
 chk('and keeps rising',fuOf(p,freeOf(p,400))>fu150?1:0,1,0);
}
// ---- the kinetics ------------------------------------------------------------------------------
{const p=cefParams({wt:70,clcr:76.1,alb:29,intermittent:false});
 // a continuous infusion must land on rate over clearance
 const segs=[{a:0,b:480,rate:2000/24}];
 const c=curve(p,segs,480,4800);
 chk('a long continuous infusion settles at rate over clearance (mg/L free)',
  c[c.length-1][1],(2000/24)/p.CL,1e-4);
 // and the one-compartment decay must be exactly exponential once the input stops
 const d=curve(p,[{a:0,b:0.5,rate:4000}],24,2400);
 const k=p.CL/p.V,i1=d.findIndex(q=>q[0]>=4-1e-9),i2=d.findIndex(q=>q[0]>=12-1e-9);
 chk('free concentration decays with the expected rate constant',
  Math.log(d[i1][1]/d[i2][1])/(d[i2][0]-d[i1][0]),k,1e-6);
 // the 6-9 h usually quoted is the half-life of TOTAL drug. Free drug falls faster: as the
 // concentration drops the binding desaturates and holds proportionally more of what is left, so
 // the bound pool empties more slowly than the free one and total lags behind free.
 const dd=curve(p,[{a:0,b:0.5,rate:4000}],72,4320);
 const tt=t=>dd[Math.round(t/72*4320)][1];
 const hl=(read)=>{const c0=read(0.6),want=c0/2;
   for(let t=0.6;t<72;t+=0.02)if(read(t)<=want)return t-0.6;return NaN};
 const hFree=hl(t=>tt(t)),hTot=hl(t=>totalOf(p,tt(t)));
 chk('free drug halves at the rate constant says',hFree,Math.LN2/k,0.05);
 chk('and total drug takes longer, because binding desaturates as it falls',hTot>hFree?1:0,1,0);
 note('after a 2 g bolus in the reference patient free drug halves in '+f(hFree,1)+' h and total drug '
  +'in '+f(hTot,1)+' h. The 6-9 h usually quoted for ceftriaxone is the total-drug figure; the free '
  +'curve this page draws its target from falls faster than that, which is the whole argument.');
}
// ---- the regimen builder -----------------------------------------------------------------------
{const s=segments(REG.q24,48);
 chk('2 g daily over 48 h is two infusions',s.length,2,0);
 chk('each runs half an hour',s[0].b-s[0].a,0.5,1e-12);
 chk('and delivers 2 g',s[0].rate*(s[0].b-s[0].a),2000,1e-9);
 const ci=segments(REG.ci2,48);
 chk('a loaded continuous infusion is a load plus the infusion',ci.length,3,0);
 chk('the load is 500 mg',ci[0].rate*(ci[0].b-ci[0].a),500,1e-9);
 chk('the infusion starts as the load finishes',ci[1].a,0.5,1e-12);
 chk('and carries 2 g a day',ci[1].rate*24,2000,1e-9);
 const tot=k=>segments(REG[k],24).reduce((a,x)=>a+x.rate*(x.b-x.a),0);
 chk('2 g every 8 h is 6 g a day',tot('q8'),6000,1e-9);
 chk('the 4 g continuous arm runs at 4 g a day',segments(REG.ci4,48)[1].rate*24,4000,1e-9);
 chk('its first day is short by the half hour the load occupies',tot('ci4'),500+23.5*4000/24,1e-9);
}
// ---- against the paper's own simulations -------------------------------------------------------
// Leegwater simulated every regimen with a 500 mg loading dose and read the probability of a 100%
// T>MIC after 24 h. These regimens exist only here, to ask the question the way the paper asked it.
{const L=(dose,every,mins)=>({dose,every,mins,load:500,int:mins<1440});
 // "the PTA after 24 h of therapy": the interval that follows the first day, not the first day
 // itself, which still contains the climb from nothing and would measure the loading dose instead.
 const after24=(pt,r,mic,mult)=>{
  const rnd=mulberry(20200304);let hit=0;const N=2000;
  const base=cefParams({...pt,intermittent:r.int});
  for(let i=0;i<N;i++){const z=normals(rnd,3);
   const p={CL:base.CL*Math.exp(0.533*z[0]),V:base.V*Math.exp(0.498*z[1]),
            bmax:base.bmax*Math.exp(0.251*z[2]),kd:base.kd};
   const c=curve(p,segments(r,48),48,576);
   if(fracAbove(c,mic*mult,48-r.every,48)>=1-1e-9)hit++}
  return hit/N};
 const pt=a=>({wt:70,alb:29,clcr:a});
 const II24=L(2000,24,30),II12=L(2000,12,30),CI=L(2000,24,1440);
 note('PTA for a 100% T>MIC at an MIC of 1 mg/L, 70 kg, albumin 29, over the interval after 24 h:');
 for(const [nm,r] of [['2 g/24 h intermittent',II24],['2 g/12 h intermittent',II12],['2 g/24 h continuous',CI]]){
  const row=[30,60,90,120,180].map(cl=>f(100*after24(pt(cl),r,1,1),0)+'%');
  note('  '+nm.padEnd(24)+' CLcr 30/60/90/120/180: '+row.join(', '));
 }
 // the paper's conclusions, as thresholds
 chk('2 g/24 h intermittent holds at CLcr 30',after24(pt(30),II24,1,1)>=0.9?1:0,1,0);
 note('at CLcr 60 this gives '+f(100*after24(pt(60),II24,1,1),0)+'%, a few points under the 90% the '
  +'paper\u2019s \u201c0-60\u201d implies. Three of its four published thresholds reproduce exactly; this '
  +'one does not, and the likely reason is that the paper resampled its cohort while this holds weight at '
  +'70 kg and albumin at 29 g/L. It is recorded rather than tuned away.');
 chk('and fails by CLcr 90',after24(pt(90),II24,1,1)<0.9?1:0,1,0);
 chk('2 g/12 h intermittent holds at CLcr 90',after24(pt(90),II12,1,1)>=0.9?1:0,1,0);
 chk('2 g/24 h continuous holds at CLcr 180',after24(pt(180),CI,1,1)>=0.9?1:0,1,0);
 chk('and at CLcr 30',after24(pt(30),CI,1,1)>=0.9?1:0,1,0);
 note('the paper reports: intermittent 2 g/24 h reaches 90% only for CLcr 0-60, 2 g/12 h for 0-90, '
  +'and continuous 2 g/24 h across 0-180.');
 // the stricter target the paper also reports
 const c120=after24(pt(120),CI,1,4),c180=after24(pt(180),CI,1,4);
 note('on the stricter 4 x MIC target, continuous 2 g/24 h gives '+f(100*c120,0)+'% at CLcr 120 and '
  +f(100*c180,0)+'% at 180; the paper says it is sufficient up to CLcr 120.');
}
// ---- breakpoints are what EUCAST printed -------------------------------------------------------
{const by=k=>BUGS.find(b=>b.k===k);
 chk('Enterobacterales susceptible breakpoint (mg/L)',by('ent').s,1,0);
 chk('Enterobacterales resistant above (mg/L)',by('ent').r,2,0);
 chk('Haemophilus influenzae',by('hi').s,0.125,0);
 chk('Streptococcus pneumoniae, other indications',by('pneu').s,0.5,0);
 chk('S. pneumoniae, endocarditis or meningitis, resistant above',by('pneum').r,0.5,0);
 chk('Neisseria meningitidis',by('nm').s,0.125,0);
 chk('Moraxella catarrhalis',by('mcat').s,1,0);
 for(const k of ['psa','aci','efm'])
  chk('no ceftriaxone breakpoint for '+by(k).n,by(k).s===null?1:0,1,0);
 note('EUCAST v15.0, valid from 2025-01-01. Pseudomonas, Acinetobacter and Enterococcus have no '
  +'ceftriaxone breakpoint at all, which is the most useful thing the table says about them.');
}
// ---- the local guideline, and whether its answer to I actually works ---------------------------
{chk('the guideline standard dose names a real regimen',REG[AUMC.std]?1:0,1,0);
 chk('and so does its high dose',REG[AUMC.high]?1:0,1,0);
 chk('its standard is 2 g a day',REG[AUMC.std].dose*(24/REG[AUMC.std].every),2000,1e-9);
 chk('its high dose is 4 g a day',REG[AUMC.high].dose*(24/REG[AUMC.high].every),4000,1e-9);
 chk('the top of its range is 4 g once daily',
  REG.q24_4g.dose*(24/REG.q24_4g.every),4000,1e-9);
 // EUCAST I for ceftriaxone against Enterobacterales is above 1 and up to 2 mg/L
 const ent=BUGS.find(b=>b.k==='ent');
 chk('Enterobacterales have an I band',ent.r>ent.s?1:0,1,0);
 chk('Haemophilus influenzae does not',(()=>{const h=BUGS.find(b=>b.k==='hi');return h.r>h.s?0:1})(),1,0);
 // does twice-daily hold the I/R boundary? a typical 75 kg patient, albumin 25
 const pt=cl=>({wt:75,alb:25,clcr:cl,intermittent:true});
 const held=(k,cl,mic)=>{const r=REG[k],p=cefParams({...pt(cl),intermittent:r.int});
  const c=curve(p,segments(r,48),48,576);return fracAbove(c,mic,48-r.every,48)};
 for(const cl of [60,90,120]){
  note('at CLcr '+cl+' and an MIC of 2 mg/L, the I/R boundary: once daily holds '
   +f(100*held('q24',cl,2),0)+'% of the interval, twice daily '+f(100*held('q12',cl,2),0)
   +'%, continuous '+f(100*held('ci2',cl,2),0)+'%');
 }
 chk('twice daily beats once daily at the I/R boundary once renal clearance is high',
  held('q12',120,2)>held('q24',120,2)?1:0,1,0);
 chk('and the typical patient on once daily still holds it at CLcr 90',held('q24',90,2)>=1-1e-9?1:0,1,0);
 note('that is the arithmetic behind reporting I as susceptible-at-increased-exposure rather than as '
  +'resistant: the organism is not out of reach, the standard exposure is.');
 // the typical patient and the population are not the same question, and this is where they part
 {const rnd=()=>0,ptaAt=(k,cl,mic)=>{const r=REG[k];const base=cefParams({wt:75,alb:25,clcr:cl,intermittent:r.int});
   const g=mulberry(20200304);let hit=0;const N=2000;
   for(let i=0;i<N;i++){const z=normals(g,3);
    const p={CL:base.CL*Math.exp(0.533*z[0]),V:base.V*Math.exp(0.498*z[1]),
             bmax:base.bmax*Math.exp(0.251*z[2]),kd:base.kd};
    const c=curve(p,segments(r,48),48,576);
    if(fracAbove(c,mic,48-r.every,48)>=1-1e-9)hit++}
   return hit/N};
  note('but as a population, at CLcr 90 and the same MIC of 2 mg/L: once daily reaches '
   +f(100*ptaAt('q24',90,2),0)+'% of patients, twice daily '+f(100*ptaAt('q12',90,2),0)
   +'%, continuous '+f(100*ptaAt('ci2',90,2),0)+'%. The typical patient holding a target and nine in '
   +'ten patients holding it are different questions, and the page draws both because they disagree.');
 }
}

out.push(fails?('*** '+fails+' checks failed'):'All checks passed.');
document.getElementById('o').textContent=out.join('\n');
"""

page = ("<!DOCTYPE html><html><body><pre id='o'></pre><script>\n"
        + model + "\n" + tests + "\n</script></body></html>")
(OUT / "feat-tests.html").write_text(page, encoding="utf-8")
print("wrote feat-tests.html,", len(page), "bytes")
