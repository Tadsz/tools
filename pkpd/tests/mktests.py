import re, pathlib, sys
import pathlib
# Paths are relative to this file so the harness runs from a fresh clone.
HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "index.html"
OUT  = HERE / "build"
OUT.mkdir(exist_ok=True)
sp = OUT
src = PAGE.read_text(encoding="utf-8")
m = re.search(r"// MODEL START\n(.*?)// MODEL END", src, re.S)
if not m:
    sys.exit("no model block")
model = m.group(1)

tests = r"""
const out=[];let fails=0;
const f=(x,d=3)=>Number.isFinite(x)?x.toFixed(d):String(x);
function chk(name,got,want,tol){const ok=Math.abs(got-want)<=tol;if(!ok)fails++;
 out.push((ok?'PASS  ':'FAIL  ')+name+': got '+f(got)+' want '+f(want)+' +/- '+tol)}
function note(s){out.push('      '+s)}

// ---- 1. Eleveld reference patient (Table 2, and corrigendum Q2) ----
const ref={age:35,wt:70,ht:170,male:true,opioid:false,ke0m:1.21};
let p=pkParams('eleveld',ref);
chk('Eleveld ref V1',p.V1,6.28,0.01);chk('Eleveld ref V2',p.V2,25.5,0.05);chk('Eleveld ref V3',p.V3,273,0.5);
chk('Eleveld ref CL',p.CL,1.79,0.01);chk('Eleveld ref Q2',p.Q2,1.83,0.01);chk('Eleveld ref Q3',p.Q3,1.11,0.01);
let po=pkParams('eleveld',{...ref,opioid:true});
chk('Eleveld ref V3 with opioid',po.V3,168,1.5);chk('Eleveld ref CL with opioid',po.CL,1.62,0.01);

// ---- 2. Times to peak after an instant bolus ----
chk('Eleveld Ce peak after bolus, reference patient (no opioid)',tPeakBolus(pkParams('eleveld',ref)),2.91,0.05);
note('Eleveld peak with the opioid switch on: '+f(tPeakBolus(pkParams('eleveld',{...ref,opioid:true})),2)+' min');
chk('Marsh peak, ke0 1.21',tPeakBolus(pkParams('marsh',{...ref,ke0m:1.21})),1.61,0.03);
chk('Marsh peak, ke0 0.20',tPeakBolus(pkParams('marsh',{...ref,ke0m:0.20})),4.50,0.05);
chk('Marsh peak, ke0 0.26',tPeakBolus(pkParams('marsh',{...ref,ke0m:0.26})),3.92,0.05);
const sch=pkParams('schnider',{age:53,wt:77,ht:177,male:true,opioid:false,ke0m:1.21});
chk('Schnider peak, instant bolus',tPeakBolus(sch),1.53,0.03);
// 18 s injection: a short infusion instead of an instant bolus
{const d={bol:[],segs:[{a:0,b:18/60,r:100/(18/60)}]},c=curve(sch,d,0,6,3600);
 let bt=0,bv=0;for(const q of c)if(q[2]>bv){bv=q[2];bt=q[0]}
 chk('Schnider peak, 18 s injection',bt,1.68,0.03)}

// ---- 3. stanpumpR comparison patient: 40 y man, 70 kg, 170 cm, 2 mg/kg then 100 ug/kg/min ----
for(const [m,cpWant,ceWant] of [['eleveld',22.3,3.0],['schnider',32.8,2.8]]){
 const pp=pkParams(m,{age:40,wt:70,ht:170,male:true,opioid:true,ke0m:1.21});
 const d={bol:[{t:0,amt:140}],segs:[{a:0,b:600,r:0.1*70}]};
 const x0=stateAt(pp,d,0);chk(m+' plasma just after the bolus',cp(pp,x0),cpWant,0.1);
 chk(m+' Ce at 30 min',stateAt(pp,d,30)[3],ceWant,0.06)}

// ---- 4. Exact solution against a Runge-Kutta integration, with several boluses and overlapping infusions ----
{const pp=pkParams('eleveld',{age:52,wt:84,ht:181,male:true,opioid:true,ke0m:1.21});
 const d={bol:[{t:0,amt:150},{t:12,amt:40},{t:33.5,amt:40}],
  segs:[{a:0,b:40,r:7},{a:20,b:65,r:3},{a:70,b:120,r:5}]};
 const deriv=(x,u)=>[u-(pp.k10+pp.k12+pp.k13)*x[0]+pp.k21*x[1]+pp.k31*x[2],pp.k12*x[0]-pp.k21*x[1],pp.k13*x[0]-pp.k31*x[2],pp.ke0*(x[0]/pp.V1-x[3])];
 let x=[0,0,0,0];const h=1e-4;const bol=[...d.bol];
 for(const b of bol)if(b.t<=0)x[0]+=b.amt;
 let t=0;const T=150;
 while(t<T-1e-12){
  const u=rateAt(d,t+h/2);
  const k1=deriv(x,u),k2=deriv(x.map((v,i)=>v+h/2*k1[i]),u),k3=deriv(x.map((v,i)=>v+h/2*k2[i]),u),k4=deriv(x.map((v,i)=>v+h*k3[i]),u);
  x=x.map((v,i)=>v+h/6*(k1[i]+2*k2[i]+2*k3[i]+k4[i]));t+=h;
  for(const b of bol)if(b.t>0&&Math.abs(b.t-t)<h/2)x[0]+=b.amt}
 const y=stateAt(pp,d,T);
 const rel=Math.max(...[0,1,2,3].map(i=>Math.abs(y[i]-x[i])/Math.max(1e-9,Math.abs(x[i]))));
 chk('exact vs Runge-Kutta, relative error (3 boluses, 3 overlapping infusions)',rel,0,2e-6);
 note('RK A1='+f(x[0],4)+' A2='+f(x[1],4)+' A3='+f(x[2],4)+' Ce='+f(x[3],5));
 note('exact A1='+f(y[0],4)+' A2='+f(y[1],4)+' A3='+f(y[2],4)+' Ce='+f(y[3],5));
 chk('given() totals the schedule',given(d,1e9),150+40+40+7*40+3*45+5*50,1e-9);
 chk('lastInput is the end of the last infusion',lastInput(d),120,1e-9)}

// ---- 5. Boluses split at a grid point are counted once ----
{const pp=pkParams('marsh',ref),d={bol:[{t:0,amt:100},{t:10,amt:100},{t:25,amt:100}],segs:[]};
 const direct=stateAt(pp,d,40);
 let x=stateAt(pp,d,10);x=span(pp,d,x,10,25);x=span(pp,d,x,25,40);
 chk('stepping through bolus times matches one jump',Math.abs(direct[0]-x[0]),0,1e-9);
 chk('three 100 mg boluses are all in the body early',given(d,25),300,1e-9);
 const half=stateAt(pp,{bol:[{t:0,amt:100}],segs:[]},0)[0];chk('a 100 mg bolus puts 100 mg centrally',half,100,1e-9)}

// ---- 6. Roberts 10-8-6 on Marsh: blood level over the first 2 hours (measured 3.67 ug/mL) ----
{const pp=pkParams('marsh',{age:40,wt:70,ht:170,male:true,opioid:true,ke0m:1.21});
 const d={bol:[{t:0,amt:70}],segs:[{a:0,b:10,r:10*70/60},{a:10,b:20,r:8*70/60},{a:20,b:120,r:6*70/60}]};
 let lo=1e9,hi=0;for(let t=1;t<=120;t+=1){const c=cp(pp,stateAt(pp,d,t));lo=Math.min(lo,c);hi=Math.max(hi,c)}
 note('Roberts 10-8-6 on Marsh: plasma '+f(lo,2)+' to '+f(hi,2)+' ug/mL over 2 h (designed for 3, measured 3.67)');
 chk('Roberts plasma stays in 2.5-4 ug/mL',(lo>2.5&&hi<4)?1:0,1,0)}

// ---- 7. Opioid models ----
{const pt={age:40,wt:70,ht:170,male:true};
 const lbm=lbmJames(true,70,170);note('James LBM, 70 kg 170 cm man: '+f(lbm,1)+' kg');
 const r=opioidParams('remi',pt);
 chk('Minto V1 at 40 y',r.V1,5.1+0.072*(lbm-55),1e-9);chk('Minto V3',r.V3,5.42,1e-9);
 chk('Minto CL',r.CL,2.6+0.0191*(lbm-55),1e-9);chk('Minto ke0 at 40 y',r.ke0,0.595,1e-9);
 chk('Minto ke0 at 70 y',opioidParams('remi',{...pt,age:70}).ke0,0.595-0.007*30,1e-9);
 note('remifentanil peak after a bolus: '+f(tPeakBolus(r),2)+' min (published tpeak about 1.6)');
 const fe=opioidParams('fent',pt);chk('Bae V1 at 70 kg',fe.V1,10.1,1e-9);chk('Bae CL at 70 kg',fe.CL,0.704,1e-9);
 chk('Bae V1 at 100 kg',opioidParams('fent',{...pt,wt:100}).V1,10.1*(100/70)**1.23,1e-9);
 const su=opioidParams('suf',pt);chk('Gepts V1',su.V1,14.3,1e-9);chk('Gepts Vss',su.V1+su.V2+su.V3,339,0.2);
 chk('Gepts ke0',su.ke0,Math.LN2/6.2,1e-9);
 const al=opioidParams('alf',pt);chk('Maitre V1, 70 kg man under 40',al.V1,7.77,0.01);chk('Maitre CL under 40',al.CL,0.356,1e-9);
 chk('Maitre V1, woman',opioidParams('alf',{...pt,male:false}).V1,0.128*70,1e-9);
 chk('Maitre CL at 70 y',opioidParams('alf',{...pt,age:70}).CL,0.356-0.00269*30,1e-9);
 // remifentanil offset: context-sensitive half-time about 3-4 min however long it ran (Kapila 1995: 3.2 min at 3 h)
 for(const D of [60,180,480]){const d={bol:[],segs:[{a:0,b:D,r:0.25*70}]},x=stateAt(r,d,D);
  note('remifentanil after '+D+' min: plasma halves in '+f(cpFallTo(r,x,cp(r,x)/2,600),1)+' min, Ce in '+f(fallTo(r,x,x[3]/2,D,600),1))}
 {const d={bol:[],segs:[{a:0,b:180,r:0.25*70}]},x=stateAt(r,d,180);
  chk('remifentanil plasma half-time after 3 h is 2-5 min',cpFallTo(r,x,cp(r,x)/2,600),3.5,1.5)}
 // sufentanil and alfentanil offsets after 3 h, for the record
 for(const [k,pp] of [['sufentanil',su],['alfentanil',al]]){const d={bol:[],segs:[{a:0,b:180,r:1}]},x=stateAt(pp,d,180);
  note(k+' after 3 h: plasma halves in '+f(cpFallTo(pp,x,cp(pp,x)/2,1440),0)+' min')}
 // potency bridge
 chk('remifentanil equivalent of itself',remiEq('remi',2),2,1e-9);
 chk('1.67 ng/mL fentanyl = 1.37 remifentanil',remiEq('fent',1.67),1.37,1e-9);
 chk('0.145 ng/mL sufentanil = 1.37 remifentanil',remiEq('suf',0.145),1.37,1e-9);
 chk('28.8 ng/mL alfentanil = 1.37 remifentanil',remiEq('alf',28.8),1.37,1e-9)}

// ---- 8. Interaction models ----
chk('propofol Ce50 for laryngoscopy, no opioid',tolC50(0),8.04*1.05,1e-9);
chk('remifentanil 1.12 ng/mL halves that Ce50',tolC50(TOL.c50r*TOL.pre)/tolC50(0),0.5,1e-6);
chk('pTol at its Ce50 is 50%',pTol(tolC50(0),0),0.5,1e-9);
chk('pTol at the Ce50 with opioid is 50%',pTol(tolC50(2),2),0.5,1e-9);
note('Ce50 for laryngoscopy: '+f(tolC50(0),2)+' alone, '+f(tolC50(1),2)+' at 1 ng/mL, '+f(tolC50(2),2)+' at 2, '+f(tolC50(4),2)+' at 4 (Hannivoort: 7.58 alone)');
note('pTol on propofol 4 ug/mL: '+f(100*pTol(4,0),0)+'% alone, '+f(100*pTol(4,1),0)+'% at 1 ng/mL, '+f(100*pTol(4,2),0)+'% at 2, '+f(100*pTol(4,4),0)+'% at 4');
chk('Mertens: wake level with no opioid',wakeWith(3.5,0),3.5,1e-9);
chk('Mertens: wake level at 7 ng/mL remifentanil',wakeWith(3.5,7),0.6,1e-6);
note('wake-up level from 2.02: '+f(wakeWith(2.02,1),2)+' at 1 ng/mL, '+f(wakeWith(2.02,2),2)+' at 2, '+f(wakeWith(2.02,4),2)+' at 4');
chk('Schnider C50 for no response to voice at 50 y',c50loc(50),1.8,1e-9);
chk('pAsleep at C50 is 50%',pAsleep(c50loc(40),40),0.5,1e-9);
chk('BIS at Ce50 is 46.5',bis(ce50bis(40),40),46.5,0.01);
chk('BIS at zero is 93',bis(0,40),93,1e-9);

// ---- 9. A dynamic (opioid-falling) wake-up level is crossed once, and later than a static one ----
{const pp=pkParams('eleveld',{age:40,wt:70,ht:170,male:true,opioid:true,ke0m:1.21});
 const r=opioidParams('remi',{age:40,wt:70,ht:170,male:true});
 const dP={bol:[{t:0,amt:140}],segs:[{a:0,b:120,r:6*70/60}]};
 const dR={bol:[],segs:[{a:0,b:120,r:0.2*70}]};
 const T=120,xs=stateAt(pp,dP,T);
 const crAt=t=>remiEq('remi',stateAt(r,dR,t)[3]);
 const tStatic=fallTo(pp,xs,2.02,T,4320),tDyn=fallTo(pp,xs,t=>wakeWith(2.02,crAt(t)),T,4320);
 note('wake after a 2 h propofol + remifentanil run: '+f(tStatic,1)+' min on the opioid-free level, '+f(tDyn,1)+' min allowing for the opioid');
 chk('allowing for the opioid delays waking',(tDyn>tStatic)?1:0,1,0);
 chk('the dynamic level is below the static one at the stop',wakeWith(2.02,crAt(T))<2.02?1:0,1,0);
 // and with a fast-offset opioid the two converge within a few minutes
 note('remifentanil equivalent: '+f(crAt(T),2)+' ng/mL at the stop, '+f(crAt(T+5),2)+' at +5 min, '+f(crAt(T+15),3)+' at +15')}

// ---- 10. Context curve: longer infusions take longer to wake from, and the panel agrees with the summary ----
{const pp=pkParams('eleveld',{age:40,wt:70,ht:170,male:true,opioid:true,ke0m:1.21});
 const inf={a:0,b:120,r:6*70/60},d={bol:[{t:0,amt:140}],segs:[inf]};
 const cc=contextCurve(pp,d,inf,()=>2.02,240,24,1440);
 const at=D=>{for(let i=1;i<cc.length;i++)if(cc[i][0]>=D-1e-9){const [a,b]=[cc[i-1],cc[i]];return a[1]+(b[1]-a[1])*(D-a[0])/Math.max(1e-9,b[0]-a[0])}return cc[cc.length-1][1]};
 note('time to the wake-up level by infusion length: 10 min '+f(at(10),1)+', 30 min '+f(at(30),1)+', 60 min '+f(at(60),1)+', 120 min '+f(at(120),1)+', 240 min '+f(at(240),1));
 chk('context curve rises with length',(at(30)<at(120)&&at(120)<at(240))?1:0,1,0);
 const xs=stateAt(pp,d,120),direct=fallTo(pp,xs,2.02,120,4320);
 chk('context curve at this length matches the direct answer',at(120),direct,0.3)}

// ---- 11. Overlapping infusions add, and a zero-rate step changes nothing ----
{const pp=pkParams('marsh',ref);
 const one={bol:[],segs:[{a:0,b:60,r:10}]},two={bol:[],segs:[{a:0,b:60,r:4},{a:0,b:60,r:6}]};
 chk('two overlapping steps equal one of their sum',stateAt(pp,one,60)[0]-stateAt(pp,two,60)[0],0,1e-9);
 const zero={bol:[],segs:[{a:0,b:60,r:10},{a:5,b:50,r:0}]};
 chk('a zero-rate step changes nothing',stateAt(pp,one,60)[0]-stateAt(pp,zero,60)[0],0,1e-9);
 chk('rateAt sums overlapping steps',rateAt(two,30),10,1e-9);
 chk('rateAt is zero after the end',rateAt(two,60),0,1e-9)}

// ---- 12. Empty schedule is quiet ----
{const pp=pkParams('eleveld',ref),d={bol:[],segs:[]};
 chk('no drug, no concentration',stateAt(pp,d,100)[3],0,1e-12);
 chk('no drug, lastInput 0',lastInput(d),0,1e-12);
 chk('no drug, nothing given',given(d,1e9),0,1e-12)}

out.unshift(fails?('*** '+fails+' CHECK(S) FAILED ***'):'All checks passed.');
document.getElementById('o').textContent=out.join('\n');
"""

page = ("<!DOCTYPE html><html><body><pre id='o'></pre><script>\n"
        + model + "\n" + tests + "\n</script></body></html>")
(sp / "model-tests.html").write_text(page, encoding="utf-8")
print("wrote model-tests.html,", len(page), "bytes")

# --- integration page: the real page with an error collector and a UI driver ---
page2 = src
inject_top = """<script>
/* headless: rAF stops firing once the page is idle, which would stall the page's own update scheduler.
   Only in this test copy, put frames on timers instead. */
window.requestAnimationFrame=cb=>setTimeout(()=>cb(performance.now()),0);
window.__errs=[];
window.addEventListener('error',e=>window.__errs.push('error: '+e.message+' @'+(e.lineno||'?')));
window.addEventListener('unhandledrejection',e=>window.__errs.push('rejection: '+e.reason));
</script>"""
page2 = page2.replace("<body>", "<body>\n" + inject_top, 1)

driver = r"""
<pre id="TESTOUT">running</pre>
<script>
const L=[];
const OUT=()=>{document.getElementById('TESTOUT').textContent=(window.__errs.length?'*** JS ERRORS: '+window.__errs.join(' | ')+'\n':'')+L.join('\n')};
const wait=()=>new Promise(r=>setTimeout(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(r,2))),1));
 const settle=async()=>{for(let i=0;i<3;i++)await wait()};
async function step(tag,fn){try{await fn();await settle()}catch(e){L.push('THREW in '+tag+': '+(e&&e.message||e)+' '+((e&&e.stack||'').split('\n')[1]||''))}OUT()}
const T=id=>{const e=document.getElementById(id);return e?(e.textContent||'').replace(/\s+/g,' ').trim():'(missing '+id+')'};
const click=sel=>{const e=document.querySelector(sel);if(!e){L.push('MISSING '+sel);return false}e.click();return true};
function snap(tag){
 const strip=T('strip'),v=T('verdict');
 if(!strip||strip.length<10)L.push('EMPTY STRIP after '+tag);
 if(!v||v.length<10)L.push('EMPTY VERDICT after '+tag);
 const svgs=['cMain','cZ1','cZ2','cOp','cEff','cDose','cCtx'];
 const empty=svgs.filter(id=>{const e=document.getElementById(id);const vis=e&&e.closest('div,section')&&e.getBoundingClientRect().width>0;
  return vis&&!(e.innerHTML||'').length});
 if(empty.length)L.push('EMPTY VISIBLE SVG after '+tag+': '+empty.join(','));
 const rows=document.querySelectorAll('#tbl tbody tr').length;
 if(rows<5)L.push('SHORT TABLE after '+tag+': '+rows+' rows');
 if(/NaN|Infinity|undefined|null/.test(strip+' '+v+' '+T('story')+' '+T('tbl')+' '+T('mtbl')+' '+T('oNote')+' '+T('ctxNote')+' '+T('doseNote')+' '+T('effNote')))
  L.push('BAD NUMBER after '+tag);
 L.push('--- '+tag+' ---');L.push('strip: '+strip);L.push('verdict: '+v);
}
const set=(sel,v)=>{const e=document.querySelector(sel);if(!e){L.push('MISSING input '+sel);return}e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))};
(async()=>{
 await step('init',()=>{});snap('initial (induction preset)');OUT();
 for(const k of ['bolus','topups','roberts','long','icu','old','induct'])
  {await step('preset '+k,()=>click('[data-p='+k+']'));snap('preset '+k)}
 for(const o of ['none','fent','suf','alf','remi'])
  {await step('opioid '+o,()=>click('[data-op='+o+']'));snap('opioid '+o)}
 for(const m of ['schnider','marsh','eleveld'])
  {await step('model '+m,()=>click('[data-m='+m+']'));snap('model '+m)}
 await step('compare',()=>click('#cmp'));snap('compare models on');
 for(const e of ['resp','tol','bis'])
  {await step('effect '+e,()=>click('[data-e='+e+']'));snap('effect '+e)}
 await step('opAdj off',()=>click('#opAdj'));snap('opioid allowance off');
 await step('opAdj on',()=>click('#opAdj'));
 await step('add 10 propofol boluses',()=>{for(let i=0;i<10;i++)click('[data-add="P:b"]')});
 L.push('propofol rows after 10 adds: '+document.querySelectorAll('#pRows .row').length);snap('many propofol boluses');
 await step('add 10 opioid infusions',()=>{for(let i=0;i<10;i++)click('[data-add="O:i"]')});
 L.push('opioid rows after 10 adds: '+document.querySelectorAll('#oRows .row').length);snap('many opioid infusions');
 await step('empty propofol',async()=>{let g=0;while(document.querySelector('#pRows .del')&&g++<30){document.querySelector('#pRows .del').click();await wait()}});
 snap('no propofol');
 await step('empty opioid',async()=>{let g=0;while(document.querySelector('#oRows .del')&&g++<30){document.querySelector('#oRows .del').click();await wait()}});
 snap('no doses at all');
 await step('icu preset',()=>click('[data-p=icu]'));
 await step('top rate for 2 days',()=>{set('#pRows input[data-f=r]',20);set('#pRows input[data-f=d]',2880)});snap('2 days at the top rate');
 await step('extreme patient',()=>{set('#age-n',95);set('#wt-n',200);set('#ht-n',140)});snap('extreme patient');
 await step('other extreme',()=>{set('#age-n',18);set('#wt-n',35);set('#ht-n',210)});snap('other extreme');
 await step('back to induction',()=>click('[data-p=induct]'));
 await step('bolus at minute 600',()=>set('#pRows input[data-f=t]',600));snap('bolus at minute 600');
 await step('5 minute injections',()=>set('#inj-n',300));snap('5 minute injections');
 await step('alfentanil in a young patient',()=>{click('[data-p=long]');click('[data-op=alf]')});snap('alfentanil, 55 y');
 L.push('DONE. errors: '+(window.__errs.length?window.__errs.join(' | '):'none'));OUT();
})();
</script>"""
page2 = page2.replace("</body>", driver + "\n</body>", 1)
(sp / "page-test.html").write_text(page2, encoding="utf-8")
print("wrote page-test.html,", len(page2), "bytes")

