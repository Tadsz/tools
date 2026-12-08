import re
import pathlib
# Paths are relative to this file so the harness runs from a fresh clone.
HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "index.html"
OUT  = HERE / "build"
OUT.mkdir(exist_ok=True)
sp = OUT
model = re.search(r"// MODEL START\n(.*?)// MODEL END",
                  PAGE.read_text(encoding="utf-8"), re.S).group(1)

tests = r"""
const out=[];let fails=0;
const f=(x,d=3)=>Number.isFinite(x)?x.toFixed(d):String(x);
function chk(name,got,want,tol){const ok=Math.abs(got-want)<=tol;if(!ok)fails++;
 out.push((ok?'PASS  ':'FAIL  ')+name+': got '+f(got)+' want '+f(want)+' +/- '+tol)}
function note(s){out.push('      '+s)}
const f2=x=>x.toFixed(2);
const PT={age:40,wt:70,ht:170,male:true,opioid:true,ke0m:1.21,egfr:96,alb:26,rmKe0:1.38,mods:NOMODS};

// ---- generic Runge-Kutta cross-check of the n-state solver -------------------------------------
function rk(p,d,T,h){
 let x=new Array(p.n).fill(0);
 for(const b of d.bol)if(b.t<=0)for(let i=0;i<p.n;i++)if(p.b[i])x[i]+=b.amt*p.b[i];
 let t=0;
 const der=(x,u)=>p.A.map((row,i)=>row.reduce((s,a,j)=>s+a*x[j],0)+p.b[i]*u);
 while(t<T-1e-12){const u=rateAt(d,t+h/2);
  const k1=der(x,u),k2=der(x.map((v,i)=>v+h/2*k1[i]),u),k3=der(x.map((v,i)=>v+h/2*k2[i]),u),k4=der(x.map((v,i)=>v+h*k3[i]),u);
  x=x.map((v,i)=>v+h/6*(k1[i]+2*k2[i]+2*k3[i]+k4[i]));t+=h;
  for(const b of d.bol)if(b.t>0&&Math.abs(b.t-t)<h/2)for(let i=0;i<p.n;i++)if(p.b[i])x[i]+=b.amt*p.b[i]}
 return x}
function relerr(a,b){return Math.max(...a.map((v,i)=>Math.abs(v-b[i])/Math.max(1e-9,Math.abs(b[i]))))}

// ---- 1. remimazolam, Chen 2024 -----------------------------------------------------------------
{const p=remimazParams({...PT,wt:60});
 chk('remimazolam CL at 60 kg (L/min)',p.CL,1.21,1e-9);
 chk('remimazolam Vss at 60 kg (L)',p.Vss,62.1,1e-9);
 const tHalf=Math.LN2/rates(p)[2];
 note('remimazolam terminal half-life '+f(tHalf,1)+' min (Schuttler 2020 reported 70 +/- 10 min on his own model)');
 const d=regimen([],[{a:0,b:240,r:1}]);
 const csht=cpFallTo(p,stateAt(p,d,240),cp(p,stateAt(p,d,240))/2,2880);
 note('remimazolam plasma half-time after a 4 h infusion '+f(csht,1)+' min (Schuttler simulated 6.8 +/- 2.4 min)');
 chk('remimazolam BIS at Ce = IC50',rmzBis(504),92.5-54.5/2,1e-9);
 chk('remimazolam BIS with no drug',rmzBis(0),92.5,1e-12);
 // the 7-state system against Runge-Kutta
 const d2=regimen([{t:0,amt:12},{t:20,amt:5}],[{a:0,b:30,r:0.5},{a:15,b:60,r:0.2}]);
 chk('remimazolam 7-state exact vs RK (h=2e-5)',relerr(stateAt(p,d2,75),rk(p,d2,75,2e-5)),0,2e-7);
 // the metabolite is slower than the parent, which is the whole point of showing it
 const x=stateAt(p,d2,75);
 note('at 75 min, remimazolam '+f(cp(p,x)*p.cf,1)+' ng/mL, CNS 7054 '+f(x[p.metIdx]/p.V5*p.cf,1)+' ng/mL');
 const tP=cpFallTo(p,x,cp(p,x)/2,2880);
 let y=x,tM=0;{const h=1/6,c0=x[p.metIdx]/p.V5;while(tM<2880){const z=adv(p,y,h,0);if(z[p.metIdx]/p.V5<=c0/2)break;y=z;tM+=h}}
 note('after that, remimazolam halves in '+f(tP,1)+' min and CNS 7054 in '+f(tM,0)+' min');
}
// ---- 2. midazolam, Zomorodi 1998 ---------------------------------------------------------------
{const p=midazParams(PT);
 chk('midazolam V1 (L)',p.V1,32.2,1e-9);chk('midazolam Vss (L)',p.Vss,330.2,1e-9);
 chk('midazolam has no published effect site',p.ce===null?1:0,1,0);
 const tHalf=Math.LN2/rates(p)[2]/60;
 chk('midazolam terminal half-life (h), paper says 15',tHalf,15,1.0);
 chk('midazolam steady-state plasma for 1 mg/h (ng/mL)',1/60/p.CL*p.cf,1/60/0.43*1000,1e-6);
 note('Somma Ramsay C50 ladder: '+RAMSAY.map(r=>'R'+r[0]+' '+r[1]).join(', ')+' ng/mL');
 chk('Somma residual term at t=0 (ng/mL)',midazResid(0,true),256,1e-9);
 chk('Somma residual term after 4 h',midazResid(4,true),256*Math.exp(-0.76),1e-9);
}
// ---- 3. morphine with M3G and M6G, Franken 2016 -------------------------------------------------
{const p=morphineParams(PT);
 chk('morphine CL (L/h)',p.CL*60,47.5,1e-9);
 chk('morphine Vss (L)',p.Vss,433,1e-9);
 chk('morphine steady state for 1 mg/h (ng/mL)',1/60/p.CL*p.cf,1/(47.5)*1000,1e-6);
 // the two fitted covariates, checked as ratios against the paper's own simulations
 chk('metabolite CL ratio, eGFR 90 -> 50',metScale(50,25)/metScale(90,25),(50/90)**0.673,1e-12);
 note('  paper simulated M3G CL 1.6 -> 1.1 L/h, a factor of '+f(1.1/1.6,3)+'; the model gives '+f((50/90)**0.673,3));
 chk('metabolite CL ratio, albumin 35 -> 25',metScale(78,25)/metScale(78,35),(25/35)**1.1,1e-12);
 note('  paper simulated M3G CL 2.1 -> 1.4 L/h, a factor of '+f(1.4/2.1,3)+'; the model gives '+f((25/35)**1.1,3));
 const d=regimen([],[{a:0,b:2880,r:2/60}]); // 2 mg/h for two days
 for(const e of [90,30,10]){const q=morphineParams({...PT,egfr:e});const x=stateAt(q,d,2880);
  note('2 mg/h for 48 h at eGFR '+e+': morphine '+f(cp(q,x)*q.cf,1)+', M3G '+f(x[q.m3Idx]/q.vM3*q.cf,0)+', M6G '+f(x[q.m6Idx]/q.vM6*q.cf,0)+' ng/mL (morphine equivalents)')}
 const d2=regimen([{t:0,amt:10}],[{a:5,b:65,r:0.05}]);
 chk('morphine 4-state exact vs RK (h=2e-5)',relerr(stateAt(p,d2,120),rk(p,d2,120,2e-5)),0,2e-7);
 // mass balance: what is still in the body plus what has left equals what was given
 {const T=300,x=stateAt(p,d2,T),h=0.02;let elim=0,y=new Array(p.n).fill(0);
  for(const b of d2.bol)if(b.t<=0)y[0]+=b.amt;
  for(let t=0;t<T-1e-9;t+=h){const mid=span(p,d2,y,t,t+h/2);
   elim+=h*(p.k10*(1-MOR.fm3-MOR.fm6)*mid[0]+p.clM3/p.vM3*mid[2]+p.clM6/p.vM6*mid[3]);
   y=span(p,d2,y,t,t+h)}
  const inBody=x[0]+x[1]+x[2]+x[3];
  chk('morphine mass balance (mg)',inBody+elim,given(d2,T),0.02)}
}
// ---- 4. target-controlled infusion --------------------------------------------------------------
{const p=pkParams('eleveld',PT);
 // plasma targeting: on target at every control step after the first
 {const segs=tciSegs(p,regimen([],[]),3,'cp',0,60,200,1/6);
  const d=regimen([],segs);let worst=0,n=0;
  for(let t=1;t<=60;t+=0.5){worst=Math.max(worst,Math.abs(cp(p,stateAt(p,d,t))-3));n++}
  chk('plasma TCI 3 ug/mL: largest error after the first minute',worst,0,0.02);
  note('plasma TCI used '+segs.length+' steps and '+f(given(d,60),0)+' mg over the hour');
  const x=stateAt(p,d,60);note('at 60 min Ce is '+f(x[3],2)+' ug/mL');}
 // effect-site targeting: reaches the target, and does not overshoot it meaningfully
 {const segs=tciSegs(p,regimen([],[]),3,'ce',0,60,200,1/6);
  const d=regimen([],segs);let peak=0,tReach=null;
  for(let t=0;t<=60;t+=1/60){const ce=stateAt(p,d,t)[3];if(ce>peak)peak=ce;
   if(tReach===null&&ce>=3*0.95)tReach=t}
  chk('effect-site TCI 3 ug/mL: peak Ce (no overshoot)',peak,3,0.05);
  chk('effect-site TCI: Ce at 60 min',stateAt(p,d,60)[3],3,0.02);
  note('effect site reached 95% of target at '+f(tReach,2)+' min; '+f(given(d,60),0)+' mg over the hour');
  note('plasma peaked at '+f(Math.max(...Array.from({length:361},(_,i)=>cp(p,stateAt(p,d,i/6)))),2)+' ug/mL on the way');}
 // a TCI step up, on top of a manual bolus already given
 {const back=regimen([{t:0,amt:100}],[]);
  const segs=tciSegs(p,back,4,'cp',10,40,200,1/6);
  const d=regimen(back.bol,segs);
  chk('TCI started after a 100 mg bolus holds 4 ug/mL at 40 min',cp(p,stateAt(p,d,40)),4,0.02);
  note('the pump waited '+f(segs.length?segs[0].a-10:0,2)+' min before it had to give anything');}
 // targeting works for a drug with no effect site, by falling back to plasma
 {const q=midazParams(PT),segs=tciSegs(q,regimen([],[]),200,'ce',0,120,10,1/6);
  const d=regimen([],segs);
  chk('midazolam TCI 200 ng/mL falls back to plasma targeting',cp(q,stateAt(q,d,120))*q.cf,200,1);}
}
// ---- 5. a two-day TCI, and the cost of compiling it ---------------------------------------------
{const p=pkParams('eleveld',PT),t0=performance.now();
 const segs=tciSegs(p,regimen([],[]),2,'ce',0,2880,200,1/6);
 const tc=performance.now()-t0,d=regimen([],segs);
 note('two-day effect-site TCI compiled to '+segs.length+' steps in '+f(tc,0)+' ms');
 let worst=0;for(let t=60;t<=2880;t+=5)worst=Math.max(worst,Math.abs(stateAt(p,d,t)[3]-2));
 chk('two-day TCI holds 2 ug/mL after the first hour',worst,0,0.03);
 const t1=performance.now();curve(p,d,0,2880,420);
 note('drawing a 420-point curve over the two days took '+f(performance.now()-t1,0)+' ms');
 note('total propofol over the two days: '+f(given(d,2880)/1000,1)+' g');}
// ---- 6. the "what if" multipliers and the renal helper -------------------------------------------
{const base=pkParams('eleveld',PT),big=pkParams('eleveld',{...PT,mods:{...NOMODS,v1:1.5,cl:0.6}});
 chk('a 1.5x central volume is passed through',big.V1,base.V1*1.5,1e-9);
 chk('a 0.6x clearance is passed through',big.CL,base.CL*0.6,1e-9);
 chk('the untouched volumes are left alone',big.V3,base.V3,1e-9);
 const xb=stateAt(base,regimen([{t:0,amt:140}],[]),0),xm=stateAt(big,regimen([{t:0,amt:140}],[]),0);
 chk('a bigger central volume lowers the first plasma level',cp(big,xm)*1.5,cp(base,xb),1e-9);
 note('steady-state plasma for 6 mg/kg/h rises from '+f(7/base.CL,2)+' to '+f(7/big.CL,2)+' ug/mL when clearance falls 40%');
 // four-variable MDRD, against a worked value: 70 y man, creatinine 100 umol/L
 chk('eGFR, 70 y man, creatinine 100 umol/L',eGFR(100,70,true),186*(100/88.4)**-1.154*70**-0.203,1e-9);
 note('that is '+f(eGFR(100,70,true),0)+' mL/min/1.73m2; a woman of the same age and creatinine, '+f(eGFR(100,70,false),0));}
// ---- 7. dexmedetomidine, Hannivoort 2015 ---------------------------------------------------------
{const p=dexParams(PT);
 chk('dexmedetomidine V1 at 70 kg (L)',p.V1,1.78*70/70,1e-9);
 chk('dexmedetomidine Vss at 70 kg (L)',p.Vss,1.78+30.3+52.0,1e-9);
 chk('dexmedetomidine CL at 70 kg (L/min)',p.CL,0.686,1e-9);
 chk('dexmedetomidine Q2, Q3 (L/min)',p.Q2+p.Q3,2.98+0.602,1e-9);
 chk('the BIS effect site is the one drawn as Ce',p.ce,3,0);
 chk('its ke0 is the BIS one',p.ke0,0.120,1e-12);
 // weight is the only covariate, applied allometrically
 {const q=dexParams({...PT,wt:100});
  chk('volumes scale with weight',q.V1,1.78*100/70,1e-9);
  chk('clearance scales with weight^0.75',q.CL,0.686*(100/70)**0.75,1e-9)}
 // 0.7 ug/kg/h at 70 kg, the usual maintenance rate, against rate / clearance
 {const rate=0.7*70/60;chk('steady state for 0.7 ug/kg/h (ng/mL)',rate/p.CL,1.190,0.002);
  const d=regimen([],[{a:0,b:1440,r:rate}]),x=stateAt(p,d,1440);
  note('after 24 h at 0.7 ug/kg/h it has reached '+f(cp(p,x),2)+' ng/mL of that '+f(rate/p.CL,2))}
 note('dexmedetomidine terminal half-life '+f(Math.LN2/rates(p)[2]/60,2)+' h');
 {const d=regimen([],[{a:0,b:480,r:0.7*70/60}]),x=stateAt(p,d,480);
  note('plasma half-time after an 8 h infusion: '+f(cpFallTo(p,x,cp(p,x)/2,2880),0)+' min')}
 // a loading dose over 10 min, which is how it is actually given
 {const d=regimen([],[{a:0,b:10,r:70/10},{a:0,b:1440,r:0.7*70/60}]);
  let hi=0,ht=0;for(let t=0;t<=60;t+=0.25){const c=cp(p,stateAt(p,d,t));if(c>hi){hi=c;ht=t}}
  note('1 ug/kg over 10 min plus 0.7 ug/kg/h peaks at '+f(hi,2)+' ng/mL at '+f(ht,1)+' min')}
}
// ---- 8. dexmedetomidine pharmacodynamics, Colin 2017 ---------------------------------------------
{const p=dexParams(PT);
 chk('five effect sites on one system',p.n,8,0);
 // BIS: Table 1, and the 7.13 ng/mL the paper states for the stimulated curve
 chk('BIS with no drug',dexBis(0,false),96.8,1e-9);
 chk('BIS at the unstimulated C50 is half the baseline',dexBis(2.63,false),96.8/2,1e-9);
 chk('stimulated C50, paper says 7.13 ng/mL',2.63*(1+1.71),7.13,0.005);
 chk('BIS at 7.13 when stimulated is half the baseline',dexBis(7.13,true),96.8/2,0.02);
 note('at 2.63 ng/mL the BIS reads '+f(dexBis(2.63,false),1)+' left alone and '+f(dexBis(2.63,true),1)+' when spoken to');
 // MOAA/S: the noise cohort C50 the paper states, and a proper probability distribution
 chk('MOAA/S C50 with background noise, paper says 0.29',0.428*(1-0.316),0.29,0.003);
 chk('MOAA/S probabilities sum to 1',dexMoaaBars(0.5,false).reduce((a,b)=>a+b,0),1,1e-12);
 chk('awake with no drug: MOAA/S 5',dexMoaaBars(0,false)[5],1-1/(1+Math.exp(-(-10.1+0.394+1.83+1.13+1.55))),1e-12);
 note('with no drug, '+f(100*dexMoaaBars(0,false)[5],1)+'% score MOAA/S 5; at saturation '+f(100*dexMoaa(1e6,false)[0],0)+'% reach 0');
 note('chance of MOAA/S <= 4 reaches half at '+f(0.428,3)+' ng/mL by construction: '+f(100*dexMoaa(0.428,false)[4],1)+'%');
 // MAP: the paper states it returns to baseline near 2.4 ng/mL and tops out 43% above
 {const B=dexMapBase(20);chk('baseline MAP at 20 y',B,80.4,1e-9);
  chk('baseline MAP rises 5.2% per decade',dexMapBase(30)/B,1.052,0.001);
  let cross=null;for(let c=0.01;c<6;c+=0.001){if(dexMap(c,c,20)>=B&&c>0.5){cross=c;break}}
  chk('MAP back through baseline, paper says about 2.4 ng/mL',cross,2.4,0.05);
  chk('MAP saturates 43% above baseline',dexMap(1e7,1e7,20)/B,1.43,1e-6);
  let lo=1e9,lt=0;for(let c=0;c<3;c+=0.001){const m=dexMap(c,c,20);if(m<lo){lo=m;lt=c}}
  note('at steady state MAP bottoms at '+f(lo,1)+' mm Hg ('+f(100*(lo/B-1),1)+'%) around '+f(lt,2)+' ng/mL')}
 // heart rate
 chk('heart rate with no drug',dexHr(0),59.6,1e-9);
 chk('heart rate floor',dexHr(1e9),22.5,1e-6);
 chk('initial slope is S0',(dexHr(0)-dexHr(0.001))/0.001,4.37,0.01);
 note('heart rate at 1, 2 and 4 ng/mL: '+[1,2,4].map(c=>f(dexHr(c),1)).join(', ')+' beats/min');
 note('effect-site half-times: BIS '+f(Math.LN2/DPD.ke0b,1)+', MOAA/S '+f(Math.LN2/DPD.ke0m,1)+', MAP down '+f(Math.LN2/DPD.ke0lo,1)+', MAP up '+f(Math.LN2/DPD.ke0hi,1)+', heart rate '+f(Math.LN2/DPD.ke0hr,2)+' min');
 // the 8-state system against Runge-Kutta
 {const d=regimen([{t:0,amt:78}],[{a:0,e:0,b:1440,r:0.7*78/60}]);
  chk('dexmedetomidine 8-state exact vs RK',relerr(stateAt(p,d,240),rk(p,d,240,2e-5)),0,2e-7)}
}
// ---- 9. ketamine and esketamine, Kamp 2020 -------------------------------------------------------
{const PT80={...PT,wt:83};               // the study's mean weight
 const rac=ketParams(PT80,true),esk=ketParams(PT80,false);
 const sc=83/70;
 chk('twenty states',rac.n,20,0);
 chk('ketamine V1 at 83 kg (L)',rac.V1,25.8*sc,1e-9);
 chk('ketamine V2 at 83 kg (L)',rac.V2,115*sc,1e-9);
 chk('ketamine CL at 83 kg (L/h)',rac.CL*60,106.8*sc**0.75,1e-9);
 chk('a racemic dose splits in half',rac.b[0]+rac.b[rac.iR],1,1e-12);
 chk('  half into each enantiomer',rac.b[0]-rac.b[rac.iR],0,1e-12);
 chk('esketamine is all S',esk.b[0],1,1e-12);
 chk('esketamine puts nothing into R',esk.b[esk.iR],0,1e-12);
 // the study's own escalating infusion, and the delay the paper measured
 const reg=u=>regimen([],[{a:0,b:60,r:0.28*u*83*KMOL/60},{a:60,b:120,r:0.57*u*83*KMOL/60},{a:120,b:180,r:1.14*u*83*KMOL/60}]);
 {const d=reg(1);let kt=0,kv=0,nt=0,nv=0;
  for(let t=1;t<=400;t+=0.5){const x=stateAt(rac,d,t);
   const k=(x[0]+x[rac.iR])/rac.V1,n=(x[rac.iNKs]+x[rac.iNKr])/rac.nkV1;
   if(k>kv){kv=k;kt=t}if(n>nv){nv=n;nt=t}}
  chk('norketamine peaks after ketamine by (min), paper says 17',nt-kt,17,4);
  note('racemic: ketamine peaks '+f(kv,2)+' nmol/mL at '+f(kt,0)+' min, norketamine '+f(nv,2)+' at '+f(nt,0));
  note('  that is '+f(kv*237.73,0)+' ng/mL of ketamine at the peak')}
 // R is cleared more slowly, so it stands higher than S after the same racemic dose
 {const d=reg(1),x=stateAt(rac,d,180);
  const s=x[0]/rac.V1,r=x[rac.iR]/rac.V1;
  chk('R-ketamine exceeds S after a racemic dose',r>s?1:0,1,0);
  note('at 180 min, S-ketamine '+f(s,3)+' and R-ketamine '+f(r,3)+' nmol/mL, R/S = '+f(r/s,3))}
 // esketamine at half the dose should land near the S-half of the racemate
 {const dr=reg(1),de=regimen([],[{a:0,b:60,r:0.14*83*KMOL/60},{a:60,b:120,r:0.28*83*KMOL/60},{a:120,b:180,r:0.57*83*KMOL/60}]);
  const xr=stateAt(rac,dr,180),xe=stateAt(esk,de,180);
  note('S-ketamine at 180 min: '+f(xr[0]/rac.V1,3)+' from racemic, '+f(xe[0]/esk.V1,3)+' from the equipotent esketamine dose')}
 // cardiac output, Kamp 2021
 chk('cardiac output with no drug',ketCO(0,0),6.8,1e-12);
 chk('S-ketamine at its C25 raises output 25%',ketCO(1.68,0),6.8*1.25,1e-9);
 chk('S-norketamine at its C25 lowers it 25%',ketCO(0,0.673),6.8*0.75,1e-9);
 note('cardiac-output effect sites: S-ketamine half-equilibrated in '+f(Math.LN2/KET.ke0co,2)+' min, S-norketamine in '+f(Math.LN2/KET.ke0nk,1));
 // the whole 20-state system against Runge-Kutta
 {const d=regimen([{t:0,amt:0.5*83*KMOL}],[{a:0,b:180,r:0.3*83*KMOL/60}]);
  chk('ketamine 20-state exact vs RK',relerr(stateAt(rac,d,240),rk(rac,d,240,2e-5)),0,5e-7)}
 // a bolus must split like an infusion does
 {const d=regimen([{t:0,amt:100}],[]),x0=stateAt(rac,d,0);
  chk('a racemic bolus arrives half in each enantiomer',x0[0]-x0[rac.iR],0,1e-12);
  chk('  and all of it arrives',x0[0]+x0[rac.iR],100,1e-12);
  const x1=stateAt(rac,d,30);
  note('30 min later they have parted: S '+f(x1[0],3)+' vs R '+f(x1[rac.iR],3)+' umol, because R is cleared more slowly');
  const e0=stateAt(esk,regimen([{t:0,amt:100}],[]),0);
  chk('an esketamine bolus is all S',e0[0],100,1e-12)}
}
// ---- 10. piritramide, Bouillon 1999 --------------------------------------------------------------
{const med={...PT,age:47,wt:74},p=pirParams(med);
 chk('piritramide V1 (L)',p.V1,50.5,1e-9);
 chk('piritramide V2 at the median age (L)',p.V2,150,1e-9);
 chk('piritramide V3 at the median age (L)',p.V3,212,1e-9);
 chk('piritramide CL at the median age (L/min)',p.CL,0.56,1e-9);
 chk('piritramide Q2 at the median weight (L/min)',p.Q2,8.25,1e-9);
 // the three half-lives the paper states for its median patient
 const hl=rates(p).map(r=>Math.LN2/r/60);
 chk('rapid distribution half-life (h), paper says 0.05',hl[0],0.05,0.012);
 chk('slow distribution half-life (h), paper says 1.34',hl[1],1.34,0.15);
 chk('terminal half-life (h), paper says 10.43',hl[2],10.43,0.6);
 // and its simulated context-sensitive half-time after a day
 {const d=regimen([],[{a:0,b:1440,r:1}]),x=stateAt(p,d,1440);
  const t50=cpFallTo(p,x,cp(p,x)/2,10080);
  chk('plasma half-time after 24 h, paper simulates about 7 h',t50/60,7,1.6);
  const old=pirParams({...med,age:75}),d2=regimen([],[{a:0,b:1440,r:1}]),x2=stateAt(old,d2,1440);
  note('after a 24 h infusion plasma halves in '+f(t50/60,1)+' h at 47 years and '
   +f(cpFallTo(old,x2,cp(old,x2)/2,10080)/60,1)+' h at 75, against the paper\'s 7 and 10.5')}
 // age and weight move the parameters in the directions the paper reports
 {const y=pirParams({...med,age:25}),o=pirParams({...med,age:80});
  chk('clearance falls with age',o.CL<y.CL?1:0,1,0);
  chk('the peripheral volumes grow with age',o.V2>y.V2&&o.V3>y.V3?1:0,1,0);
  const hv=pirParams({...med,wt:110});chk('Q2 grows with weight',hv.Q2>p.Q2?1:0,1,0)}
}
// ---- 12. what a pump can actually deliver --------------------------------------------------------
{const p=pkParams('eleveld',PT);
 // the grid itself: 1% propofol, 0.1 and 1 mL/h steps
 {const r1=pumpRounder('prop',10,0.1),r2=pumpRounder('prop',10,1);
  const rate=16.8*10/60; // 16.8 mL/h of 10 mg/mL, as mg/min
  chk('16.8 mL/h on a 0.1 grid stays 16.8',mlPerH(r1(rate),'prop',10),16.8,1e-9);
  chk('16.8 mL/h on a 1 mL/h grid becomes 17',mlPerH(r2(rate),'prop',10),17,1e-9);
  chk('a rounded rate is an exact multiple of the step',
   Math.abs(mlPerH(r2(rate),'prop',10)/1-Math.round(mlPerH(r2(rate),'prop',10)/1)),0,1e-9)}
 // ketamine is carried in micromoles but the syringe is labelled in mg/mL
 {const r=pumpRounder('ket',10,0.1),rate=5*10*KMOL/60; // 5 mL/h of 10 mg/mL
  chk('a ketamine syringe is read in mg/mL',mlPerH(r(rate),'ket',10),5,1e-9)}
 // a target-controlled infusion corrects for its own rounding, so the target still holds
 {const exact=tciSegs(p,regimen([],[]),3,'ce',0,120,200,1/6,null);
  const r=pumpRounder('prop',10,1);
  const rough=tciSegs(p,regimen([],[]),3,'ce',0,120,200,1/6,r);
  const de=regimen([],exact),dr=regimen([],rough);
  let worst=0;for(let t=30;t<=120;t+=1)worst=Math.max(worst,Math.abs(stateAt(p,dr,t)[3]-3));
  chk('on a 1 mL/h grid the effect site still holds 3 ug/mL',worst,0,0.05);
  const ge=given(de,120),gr=given(dr,120);
  note('over 2 h the pump gave '+f(gr,0)+' mg against the ideal '+f(ge,0)+', a difference of '+f(100*Math.abs(gr-ge)/ge,2)+'%');
  chk('every step is on the grid',rough.every(g=>Math.abs(mlPerH(g.r,'prop',10)-Math.round(mlPerH(g.r,'prop',10)))<1e-9)?1:0,1,0)}
 // where it bites: a low rate on a coarse grid
 {const q=dexParams({...PT,wt:70});
  const exact=tciSegs(q,regimen([],[]),1,'cp',0,240,20,1/6,null);
  const rough=tciSegs(q,regimen([],[]),1,'cp',0,240,20,1/6,pumpRounder('dex',4,1));
  const de=regimen([],exact),dr=regimen([],rough);
  let worst=0;for(let t=60;t<=240;t+=1)worst=Math.max(worst,Math.abs(cp(q,stateAt(q,dr,t))-1));
  note('dexmedetomidine held at 1 ng/mL on a 1 mL/h grid wanders by up to '+f(worst,3)+' ng/mL, '
   +f(100*worst,1)+'% of target; on 0.1 mL/h it would be a tenth of that');
  note('  and delivered '+f(given(dr,240),0)+' ug against the ideal '+f(given(de,240),0))}
}
// ---- propofol and midazolam on each other's kinetics -------------------------------------------
{// Vuyk 2009 table 2, rebuilt from the printed parameters, has to give back the paper's own sentence.
 const cl1=c=>1.77*Math.exp(-8.18e-4*(c-112.375)),cl2=c=>2.09*Math.exp(-2.80e-3*(c-112.375)),
  cl3=(c,map)=>0.85*Math.exp(-5.23e-4*(c-112.375))*Math.exp(1.40e-2*(map-74.017));
 chk('Vuyk propofol Cl1 with no midazolam (L/min)',cl1(0),1.94,0.005);
 chk('Vuyk propofol Cl1 at 225 ng/mL of midazolam',cl1(225),1.61,0.005);
 chk('Vuyk propofol Cl2 with no midazolam',cl2(0),2.86,0.005);
 chk('Vuyk propofol Cl2 at 225 ng/mL',cl2(225),1.52,0.005);
 chk('Vuyk propofol Cl3, no midazolam, MAP 78',cl3(0,78),0.95,0.005);
 chk('Vuyk propofol Cl3, 225 ng/mL, MAP 68',cl3(225,68),0.73,0.01);
 const f=pmxMods(PMX.mdzOnProp,225);
 chk('the page multiplier on propofol Cl1 is that ratio',f.cl,cl1(225)/cl1(0),1e-9);
 chk('the page multiplier on propofol Cl2 is that ratio',f.q2,cl2(225)/cl2(0),1e-9);
 chk('nothing moves with no midazolam present',pmxMods(PMX.mdzOnProp,0).cl,1,1e-12);
 note('Vuyk alpha_MID,Cl3 is -5.23e-4 with a standard error of 5.54e-4, so in the final model the slow '
  +'distribution term is not distinguishable from no effect at all');
 const h=pmxMods(PMX.mapOnProp,50-74.017);
 note('at a mean pressure of 50 mmHg his covariates give propofol V1 x '+f2(h.v1)+', V2 x '+f2(h.v2)
  +' and Cl3 x '+f2(h.q3));}
{const V1=c=>4.28*Math.exp(-4.90e-4*(c-461.697)),
  Cl1=(c,hr)=>0.36*Math.exp(-1.88e-4*(c-461.697))*Math.exp(8.95e-3*(hr-63.421)),
  Cl2=(c,hr)=>2.49*Math.exp(-2.27e-4*(c-461.697))*Math.exp(PMX.hrOnMdz.q2*(hr-63.421)),
  V3=hr=>48.6*Math.exp(-1.54e-2*(hr-63.421));
 chk('Lichtenbelt midazolam V1 with no propofol (L)',V1(0),5.37,0.01);
 chk('Lichtenbelt midazolam V1 at 1.2 ug/mL of propofol',V1(1200),2.98,0.01);
 chk('midazolam Cl1 with no propofol, HR 63 (L/min)',Cl1(0,63),0.39,0.005);
 chk('midazolam Cl1 at 1.2 ug/mL, HR 63',Cl1(1200,63),0.31,0.005);
 chk('midazolam Cl2 with no propofol, HR 63',Cl2(0,63),2.73,0.01);
 chk('midazolam V1 falls by this fraction at 1.2 ug/mL',pmxMods(PMX.propOnMdz,1200).v1,V1(1200)/V1(0),1e-9);
 // the paper's own table 3 is what settles the printed exponent on the heart-rate term
 chk('its table 3: midazolam V3 at 40 beats/min (L)',V3(40),69.7,0.1);
 chk('its table 3: midazolam Cl1 at 40 beats/min',Cl1(0,40),0.32,0.005);
 chk('its table 3: midazolam Cl1 at 90 beats/min',Cl1(0,90),0.50,0.005);
 chk('its table 3: midazolam Cl2 at 40 beats/min',Cl2(0,40),1.34,0.01);
 chk('its table 3: midazolam Cl2 at 90 beats/min',Cl2(0,90),6.30,0.01);
 note('table 2 prints alpha_HR,Cl2 as 3.10e-3. At that size it reproduces none of the three heart '
  +'rates in table 3 of the same paper, and could not carry the significance mark the table gives it '
  +'against a standard error of 6.69e-3. The 3.10e-2 used here reproduces all three.');}

// ---- what the two of them do together ----------------------------------------------------------
{const E=PMD;
 // the BIS ladder of table 3, chapter 6: three ways to reach the same number
 chk('BIS, propofol 1.16 ug/mL alone',pmdSS(E.bis,1.16,0,1),90,0.1);
 chk('BIS, midazolam 88.6 ng/mL alone',pmdSS(E.bis,0,88.6,1),90,0.1);
 chk('BIS, 0.10 ug/mL and 21.2 ng/mL at the strongest interaction',pmdSS(E.bis,0.10,21.2,E.bis.imax),90,0.1);
 chk('BIS, propofol 2.18 alone',pmdSS(E.bis,2.18,0,1),80,0.15);
 chk('BIS, midazolam 165.7 alone',pmdSS(E.bis,0,165.7,1),80,0.15);
 chk('BIS, 0.19 and 39.7 at the strongest interaction',pmdSS(E.bis,0.19,39.7,E.bis.imax),80,0.2);
 chk('BIS, 0.58 and 122.8',pmdSS(E.bis,0.58,122.8,E.bis.imax),50,0.5);
 chk('BIS, 0.82 and 175.4',pmdSS(E.bis,0.82,175.4,E.bis.imax),40,0.5);
 chk('the propofol alone that would reach that BIS of 50 (ug/mL)',pmdSolo(E.bis,50,'p'),6.8,0.1);
 // the haemodynamic endpoints were found additive, so those surfaces are complete everywhere
 chk('mean pressure, propofol 1.16 alone (mmHg)',pmdSS(E.map,1.16,0,1),70.2,0.1);
 chk('mean pressure, midazolam 88.6 alone',pmdSS(E.map,0,88.6,1),78.6,0.1);
 chk('mean pressure, 0.19 with 39.7',pmdSS(E.map,0.19,39.7,1),78.8,0.1);
 chk('mean pressure, 0.82 with 175.4',pmdSS(E.map,0.82,175.4,1),65.6,0.2);
 chk('heart rate, propofol 1.16 alone (beats/min)',pmdSS(E.hr,1.16,0,1),50.8,0.1);
 chk('heart rate, 0.19 with 39.7',pmdSS(E.hr,0.19,39.7,1),63.7,0.1);
 chk('cardiac output, propofol 1.16 alone (L/min)',pmdSS(E.co,1.16,0,1),5.73,0.01);
 chk('cardiac output, 0.19 with 39.7',pmdSS(E.co,0.19,39.7,1),6.84,0.01);
 chk('with nothing given, BIS',pmdSS(E.bis,0,0,1),97.9,0.01);
 chk('with nothing given, mean pressure',pmdSS(E.map,0,0,1),80.6,0.01);
 chk('with nothing given, cardiac output',pmdSS(E.co,0,0,1),7.48,0.01);
 // the potencies the chapter prints
 chk('EC50 propofol for BIS (ug/mL)',pmdEC50(E.bis,'p'),6.98,0.01);
 chk('EC50 midazolam for BIS (ng/mL)',pmdEC50(E.bis,'m'),532,1);
 chk('EC50 propofol for heart rate',pmdEC50(E.hr,'p'),2.76,0.01);
 chk('EC50 midazolam for heart rate',pmdEC50(E.hr,'m'),547,1);
 chk('EC50 propofol for cardiac output',pmdEC50(E.co,'p'),3.81,0.01);
 chk('EC50 midazolam for cardiac output',pmdEC50(E.co,'m'),896,1);
 chk('midazolam is this many times as potent as propofol for BIS',
  pmdEC50(E.bis,'p')*1000/pmdEC50(E.bis,'m'),13.1,0.05);
 chk('and this many times for pressure and output, where the ratio is the same either way',
  pmdEC50(E.co,'p')*1000/pmdEC50(E.co,'m'),4.25,0.05);
 chk('the mixture at the strongest interaction, ng of propofol per ng of midazolam',
  pmdOpt()*1000,4.688,0.001);
 // the one place the chapter contradicts itself
 {const r=2.82/(E.map.koffP/E.map.konP),hh=r/(1+r),gFit=-Math.LN2/Math.log(hh);
  chk('the pressure EC50 the chapter prints implies this shape factor',gFit,1.191,0.005);
  note('it prints 1.91 for that endpoint, and 1.91 is what reproduces its own simulated pressures, so '
   +'the EC50 column for pressure is the slip. The potency ratio between the drugs is unchanged by it.');}
 // the dynamic form has to settle where the steady-state surface says
 {const n=8000,h=0.25,fill=v=>new Array(n+1).fill(v);
  const g1={n,h,cp:fill(1.16),cm:fill(0)},g2={n,h,cp:fill(0.58),cm:fill(122.8)};
  chk('held at 1.16 ug/mL, the receptor model lands on the BIS surface',
   pmdRun(E.bis,g1,1)[n],pmdSS(E.bis,1.16,0,1),0.02);
  chk('and on the pressure surface',pmdRun(E.map,g1,1)[n],pmdSS(E.map,1.16,0,1),0.02);
  chk('and on the cardiac output surface',pmdRun(E.co,g1,1)[n],pmdSS(E.co,1.16,0,1),0.01);
  chk('and the combination at the optimal ratio',
   pmdRun(E.bis,g2,E.bis.imax)[n],pmdSS(E.bis,0.58,122.8,E.bis.imax),0.02);
  chk('dropping the midazolam from that pair leaves the propofol alone',
   pmdRun(E.bis,g2,1,'p')[n],pmdSS(E.bis,0.58,0,1),0.02);
  chk('and dropping the propofol leaves the midazolam alone',
   pmdRun(E.bis,g2,1,'m')[n],pmdSS(E.bis,0,122.8,1),0.02);
  const r=pmdRun(E.bis,g1,1);
  let t5=0;for(let i=1;i<=n;i++)if(r[i]>r[n]+0.05*(97.9-r[n])) t5=i*h;
  note('with propofol held at 1.16 ug/mL the BIS model needs '+f(t5,0)
   +' min to come within 5% of where it ends up, which is the delay kon and koff carry in place of a ke0');}
 note('the interaction function I(Q) is 1 at Q = 0 and Q = 1 and falls to '+f(E.bis.imax,3)+' at Q = '
  +f(E.bis.qmax,3)+'. The chapter never prints its shape in between, so BIS is bracketed rather than drawn.');}

// ---- methadone, Henthorn and Kharasch 2026 -----------------------------------------------------
{const P74={...PT,wt:74,cyp:'1/1'},q=methParams(P74);
 // table 2, at the 74 kg the volunteers averaged
 chk('R(-)-methadone Vc (L)',q.VcR,41.0,0.01);
 chk('S(+)-methadone Vc is 0.60 of it',q.VcS,41.0*0.60,0.01);
 chk('R(-) steady-state volume (L)',41.0+155.3+208.1,404.4,0.01);
 chk('total methadone Vss, both enantiomers (L)',q.Vss,404.4*1.60,0.02);
 // the clearance split the paper states in its results
 const clR=0.026+0.024+0.053,clS=0.026*0.57+0.024*1.30+0.045;
 chk('R(-) total clearance (L/min)',q.clR,clR,1e-9);
 chk('S(+) total clearance (L/min)',q.clS,clS,1e-9);
 chk('R(-): percent of clearance that is renal',100*0.026/clR,25,0.5);
 chk('R(-): percent that is metabolism to EDDP',100*0.024/clR,23,0.5);
 chk('R(-): percent by routes nobody measured',100*0.053/clR,51,0.5);
 chk('S(+): percent renal',100*0.026*0.57/clS,16,0.5);
 chk('S(+): percent to EDDP',100*0.024*1.30/clS,34,0.5);
 chk('S(+): percent unmeasured',100*0.045/clS,50,0.6);
 // table 3
 chk('R(-)-EDDP total volume (L)',MTD.eVc[0]+MTD.eV2[0],72.9,0.05);
 chk('S(+)-EDDP total volume (L)',MTD.eVc[1]+MTD.eV2[1],70.5,0.05);
 // the weight term, which the page normalises because the printed one cannot be read literally
 chk('R(-) V3 at 74 kg is the printed value (L)',q.V3R,208.1,0.01);
 chk('S(+) V3 is 0.60 of it',q.V3S,208.1*0.60,0.01);
 chk('V3 grows with weight to the paper exponent',
  methParams({...P74,wt:100}).V3R/q.V3R,Math.pow(100/74,1.23),1e-9);
 // CYP2B6 acts on the formation of EDDP, and so on part of total clearance
 {const slow=methParams({...P74,cyp:'6/6'}),fast=methParams({...P74,cyp:'4/6'});
  chk('*6/*6 scales EDDP formation by e to the -0.53',Math.exp(-0.53),0.5886,0.001);
  chk('*6/*6 lowers R(-) total clearance to this',slow.clR,0.026+0.024*Math.exp(-0.53)+0.053,1e-9);
  note('*6/*6 cuts R(-) total clearance by '+f(100*(1-slow.clR/q.clR),1)+'% and S(+) by '
   +f(100*(1-methParams({...P74,cyp:'6/6'}).clS/q.clS),1)+'%; *4/*6 raises them by '
   +f(100*(fast.clR/q.clR-1),1)+'% and '+f(100*(fast.clS/q.clS-1),1)+'%');}
 // the hand-built 14-state matrix against a Runge-Kutta reference
 {const d=regimen([{t:0,amt:5.4}],[]);
  chk('the 14-state methadone matrix matches Runge-Kutta at 6 h',
   relerr(stateAt(q,d,360),rk(q,d,360,0.0005)),0,2e-3);}
 // the study itself: 6 mg of the hydrochloride, 5.4 mg of base, as a 10 s bolus
 {const d=regimen([{t:0,amt:5.4}],[]);
  const T=96*60,x=stateAt(q,d,T);
  const cR=t=>{const y=stateAt(q,d,t);return y[q.iR]/q.VcR*1000},cS=t=>{const y=stateAt(q,d,t);return y[q.iS]/q.VcS*1000};
  note('after 5.4 mg of base: at 2 min R(-) is '+f(cR(2),1)+' and S(+) '+f(cS(2),1)
   +' ng/mL; at 12 h '+f(cR(720),1)+' and '+f(cS(720),1)+'; at 96 h '+f(cR(T),2)+' and '+f(cS(T),2));
  chk('S(+) stands above R(-), as every sample in the paper did',cS(120)>cR(120)?1:0,1,0);
  // urinary recovery over the 96 h the volunteers were collected for
  let aR=0,aS=0,eR=0,eS=0;const h=1,n=T/h;
  for(let i=0;i<n;i++){const y=stateAt(q,d,(i+0.5)*h);
   aR+=0.026*y[q.iR]/q.VcR*h;aS+=0.026*0.57*y[q.iS]/q.VcS*h;
   eR+=MTD.eCL[0]*y[q.iRe]/q.eVcR*h;eS+=MTD.eCL[1]*y[q.iSe]/q.eVcS*h}
  // each enantiomer got half the 5.4 mg, and the paper's percentages are of that half
  chk('urine over 96 h: R(-) methadone, percent of the R(-) given',100*aR/2.7,20,2);
  chk('and S(+) methadone',100*aS/2.7,15,2);
  note('the same sums give R(-)-EDDP '+f(100*eR/2.7,0)+'% and S(+)-EDDP '+f(100*eS/2.7,0)
   +'%, against 13 +/- 5 and 23 +/- 8 measured. Both run high, which is what the authors expect of a '
   +'model that sends every molecule of EDDP to the urine, and they report incomplete collections.');
  chk('nothing is created or destroyed: the four urine routes and the rest stay under the dose',
   (aR+aS+eR+eS)<=5.4?1:0,1,0);}
 // Csajka's QT slopes, used side by side and never added
 chk('S(+) adds this many ms per 1000 ng/mL',MQT.sS*1000,19.2,1e-9);
 chk('R(-) adds this many',MQT.sR*1000,9.9,1e-9);
 chk('so S(+) is this many times the more arrhythmogenic',MQT.sS/MQT.sR,1.94,0.01);
 note('a 10 mg racemic bolus in a 74 kg adult peaks S(+) at about '
  +(function(){const d=regimen([{t:0,amt:10}],[]);let m=0;
    for(let t=0;t<=240;t+=1){const y=stateAt(q,d,t);m=Math.max(m,y[q.iS]/q.VcS*1000)}return f(m,0)})()
  +' ng/mL, which on Csajka\u2019s slope is about '
  +(function(){const d=regimen([{t:0,amt:10}],[]);let m=0;
    for(let t=0;t<=240;t+=1){const y=stateAt(q,d,t);m=Math.max(m,y[q.iS]/q.VcS*1000)}return f(MQT.sS*m,1)})()
  +' ms of QTc');}

out.push(fails?('*** '+fails+' checks failed'):'All checks passed.');
document.getElementById('o').textContent=out.join('\n');
"""

page = ("<!DOCTYPE html><html><body><pre id='o'></pre><script>\n"
        + model + "\n" + tests + "\n</script></body></html>")
(sp / "feat-tests.html").write_text(page, encoding="utf-8")
print("wrote feat-tests.html,", len(page), "bytes")
