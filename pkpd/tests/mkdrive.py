import pathlib
# Paths are relative to this file so the harness runs from a fresh clone.
HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "index.html"
OUT  = HERE / "build"
OUT.mkdir(exist_ok=True)
sp = OUT
src = PAGE.read_text(encoding="utf-8")

top = """
<pre id="TESTOUT" style="white-space:pre-wrap"></pre>
<script>
window.__errs=[];
window.addEventListener('error',e=>window.__errs.push('error: '+e.message+' @'+(e.lineno||'?')));
window.requestAnimationFrame=cb=>setTimeout(()=>cb(performance.now()),0);
try{localStorage.removeItem('pkpd-1')}catch(e){}
</script>
"""
i = src.index("<body>") + 6
src = src[:i] + "\n" + top + src[i:]

driver = r"""
<script>
(async()=>{
 const L=[];
 const OUT=()=>{document.getElementById('TESTOUT').textContent=
  (window.__errs.length?'*** JS ERRORS: '+window.__errs.join(' | ')+'\n':'')+L.join('\n')};
 const wait=()=>new Promise(r=>setTimeout(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(r,2))),1));
 const settle=async()=>{for(let i=0;i<3;i++)await wait()};
 async function step(tag,fn){try{await fn();await settle()}catch(e){L.push('THREW in '+tag+': '+(e&&e.message||e)+' '+((e&&e.stack||'').split('\n')[1]||''))}OUT()}
 const q=sel=>document.querySelector(sel);
 const click=sel=>{const e=q(sel);if(!e){L.push('MISSING '+sel);return false}e.click();return true};
 const set=(sel,v)=>{const e=q(sel);if(!e){L.push('MISSING input '+sel);return}e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))};
 const pick=(sel,v)=>{const e=q(sel);if(!e){L.push('MISSING select '+sel);return}e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))};
 const T=id=>(document.getElementById(id)||{}).textContent||'';
 function snap(tag){
  const strip=T('strip'),v=T('verdict');
  L.push('--- '+tag+' ---');
  L.push(' drugs: '+[...document.querySelectorAll('#drugs .drug .dh b')].map(e=>e.textContent).join(', ')
   +'  | main: '+([...document.querySelectorAll('#drugs .drug')].findIndex(e=>e.classList.contains('main'))));
  L.push(' strip: '+strip.replace(/\s+/g,' ').slice(0,200));
  L.push(' verdict: '+v.replace(/\s+/g,' ').slice(0,200));
  const blob=[strip,v,T('story'),T('tbl'),T('mtbl'),T('ctxNote'),T('doseNote'),T('effNote'),T('others'),T('metw')].join(' ');
  if(/NaN|Infinity|undefined|\bnull\b/.test(blob))L.push('  *** BAD TEXT in '+tag);
  if(!strip.trim())L.push('  *** EMPTY STRIP in '+tag);
  const svgs=[...document.querySelectorAll('svg')].filter(s=>!s.closest('[hidden]')&&s.closest('.fig'));
  const blank=svgs.filter(s=>!s.innerHTML.trim());
  if(blank.length)L.push('  *** '+blank.length+' BLANK CHART(S) in '+tag);
 }
 const nd=()=>document.querySelectorAll('#drugs .drug').length;
 snap('initial');
 // presets
 for(const p of ['bolus','topups','push','roberts','tci','long','icu','switch','dex','ket','esk','remimaz','old','induct'])
  {await step('preset '+p,()=>click('[data-p='+p+']'));snap('preset '+p)}
 // add every drug we can, one at a time
 await step('preset bolus',()=>click('[data-p=bolus]'));
 for(const k of ['midaz','dex','ketamine','esket','remimaz','remi','fent','morphine','pir','meth','suf','alf']){
  const before=nd();
  await step('add '+k,()=>{const b=q('[data-addd='+k+']');if(b)b.click()});
  if(nd()>before)snap('added '+k);
 }
 L.push('drugs after adding everything: '+nd());
 snap('six drugs at once');
 // follow each one in turn
 // the drug already being followed has no button, by design, so skip it
 for(let i=0;i<nd();i++){if(!q('[data-main="'+i+'"]'))continue;
  await step('follow '+i,()=>click('[data-main="'+i+'"]'));snap('following drug '+i)}
 // two sedatives together, which must warn and must not add their effects
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('add midazolam',()=>click('[data-addd=midaz]'));snap('propofol + midazolam + remifentanil');
 L.push(' warnings: '+document.querySelectorAll('#warn p').length);
 // two opioids together
 await step('add fentanyl',()=>click('[data-addd=fent]'));snap('two opioids running');
 // models and effects, on propofol
 await step('preset induct',()=>click('[data-p=induct]'));
 for(const m of ['schnider','marsh','eleveld'])
  {await step('model '+m,()=>click('#drugs [data-m='+m+']'));snap('model '+m)}
 await step('compare',()=>click('#drugs [data-cmp]'));snap('compare on');
 await step('compare off',()=>click('#drugs [data-cmp]'));
 for(const e of ['resp','tol','bis'])
  {await step('effect '+e,()=>click('[data-e='+e+']'));snap('effect '+e)}
 // row types and units
 await step('add TCI row',()=>click('[data-add="0:t"]'));snap('manual doses plus a TCI block');
 await step('TCI to plasma',()=>{const s=[...document.querySelectorAll('#drugs select[data-f=mo]')].pop();
  if(s){s.value='cp';s.dispatchEvent(new Event('input',{bubbles:true}))}else L.push('MISSING tci mode')});
 snap('TCI aiming at plasma');
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('bolus in mg',()=>pick('#drugs select[data-f=u]','mg'));snap('bolus in mg');
 await step('push over 10 s',()=>set('#drugs input[data-f=dur]',10));snap('bolus over 10 s');
 await step('until a timestamp',()=>pick('#drugs select[data-f=e]','b'));
 await step('until minute 95',()=>set('#drugs input[data-f=b]',95));snap('infusion until minute 95');
 // organ function, with morphine present
 await step('preset switch',()=>click('[data-p=switch]'));snap('midazolam then propofol, with morphine');
 await step('renal failure',()=>set('#scr-n',400));snap('creatinine 400');
 await step('low albumin',()=>set('#alb-n',15));snap('albumin 15');
 await step('normal again',()=>{set('#scr-n',70);set('#alb-n',40)});
 await step('ffm override',()=>set('#ffm-n',45));snap('fat-free mass forced to 45 kg');
 await step('ffm back',()=>set('#ffm-n',0));
 // the what-if multipliers
 await step('leaky, slow',()=>{set('#m-v1',1.8);set('#m-v2',1.6);set('#m-cl',0.5)});snap('volumes up, clearance down');
 await step('reset mods',()=>click('#modsReset'));
 // caps and empties
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('fill rows',()=>{for(let i=0;i<10;i++)click('[data-add="0:b"]')});
 L.push('rows after 10 adds: '+document.querySelectorAll('#drugs .drug:first-child .row').length);snap('row cap');
 await step('remove every drug',async()=>{let g=0;while(q('#drugs [data-rmd]')&&g++<10){q('#drugs [data-rmd]').click();await wait()}});
 snap('no drugs at all');
 await step('add one back',()=>click('[data-addd=propofol]'));snap('one drug again');
 // extremes
 await step('icu',()=>click('[data-p=icu]'));
 await step('top rate',()=>{set('#drugs input[data-f=r]',20);set('#drugs input[data-f=d]',2880)});snap('2 days at the top rate');
 await step('extreme patient',()=>{set('#age-n',95);set('#wt-n',200);set('#ht-n',140)});snap('95 y, 200 kg, 140 cm');
 await step('other extreme',()=>{set('#age-n',18);set('#wt-n',35);set('#ht-n',210)});snap('18 y, 35 kg, 210 cm');
 await step('long TCI',()=>{click('[data-p=tci]');set('#drugs input[data-f=d]',2880)});snap('two-day TCI');
 // the between-patient band, where it is offered
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('band on',()=>click('#band'));snap('variability band, propofol');
 await step('band off',()=>click('#band'));
 await step('preset ket',()=>click('[data-p=ket]'));
 await step('band on',()=>click('#band'));snap('variability band, ketamine');
 await step('band off',()=>click('#band'));
 await step('preset switch',()=>click('[data-p=switch]'));
 L.push('band offered for midazolam: '+!q('#band').hidden);
 // the two bolus opioids, and the compartment chart for a fast-cleared drug
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('add piritramide',()=>click('[data-addd=pir]'));snap('piritramide added');
 await step('add methadone',()=>click('[data-addd=meth]'));snap('methadone added');
 await step('follow piritramide',()=>{const i=[...document.querySelectorAll('#drugs .drug .dh b')].findIndex(e=>/Piritramide/.test(e.textContent));click('[data-main="'+i+'"]')});
 snap('following piritramide');
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('follow remifentanil',()=>click('[data-main="1"]'));snap('following remifentanil');
 L.push('eliminated layer shown for remifentanil: '+/eliminated/.test(T('dKey')));
 // the pump grid
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('pump on',()=>click('#pump'));snap('pump rounding, 0.1 mL/h');
 await step('coarse pump',()=>{const s=q('#pumpStep');s.value='1';s.dispatchEvent(new Event('input',{bubbles:true}))});
 snap('pump rounding, 1 mL/h');
 await step('change syringe',()=>{const s=q('#drugs input[data-f=mix]');
  if(!s){L.push('  *** no syringe input');return}
  s.value=20;s.dispatchEvent(new Event('input',{bubbles:true}))});
 snap('propofol 2% syringe');
 await step('tci with rounding',()=>click('[data-p=tci]'));snap('TCI on a coarse pump');
 await step('pump off',()=>click('#pump'));
 // Every drug that has a published pharmacodynamic model must actually be able to show it, and no
 // drug without one may claim an effect site. Both of these were broken once and nothing noticed.
 {const want=[['Propofol',true],['Midazolam',false],['Remimazolam',true],['Dexmedetomidine',true],
   ['Ketamine (racemic)',true],['Morphine',false],['Methadone',true]];
  await step('clean slate',()=>click('[data-p=induct]'));
  for(const [name,shown] of want){
   const add=[...document.querySelectorAll('#addDrug .chip')]
     .find(e=>e.textContent.indexOf(name)>=0);
   if(add){add.click();await settle()}
   const i=[...document.querySelectorAll('#drugs .drug .dh b')].findIndex(e=>e.textContent===name);
   if(i<0){L.push('  *** could not add '+name);continue}
   const f=q('[data-main="'+i+'"]'); if(f){f.click();await settle()}
   const sec=document.getElementById('eff'),isShown=!sec.hidden;
   if(isShown!==shown)L.push('  *** '+name+' effect section '+(isShown?'shown':'HIDDEN')+', expected the opposite');
   // the heavy dark line is the effect site; it must not be drawn for a drug that has none
   const svg=(document.getElementById('cMain')||{innerHTML:''}).innerHTML;
   const hasCeLine=/stroke="var\(--ink\)" stroke-width="2\.8"/.test(svg);
   const shouldHave=!['Midazolam','Morphine','Methadone','Ketamine (racemic)'].includes(name);
   if(hasCeLine!==shouldHave)
     L.push('  *** '+name+' main chart '+(hasCeLine?'draws':'omits')+' an effect-site line, expected the opposite');
   if(name==='Midazolam'&&!/Ramsay/.test(svg))L.push('  *** midazolam chart has no Ramsay lines');
   const rm=[...document.querySelectorAll('#drugs .drug')][i];
   const x=rm&&rm.querySelector('[data-rmd]'); if(x){x.click();await settle()}}
  snap('every drug checked for its effect panel');}

 // methadone's enantiomers, genotype and QT
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('add methadone',()=>{const b=[...document.querySelectorAll('#addDrug .chip')]
   .find(e=>/Methadone/.test(e.textContent));if(b)b.click()});
 await step('follow methadone',()=>{const i=[...document.querySelectorAll('#drugs .drug .dh b')]
   .findIndex(e=>/Methadone/.test(e.textContent));click('[data-main="'+i+'"]')});
 snap('methadone, wild type');
 if(!/enantiomers/.test([...document.querySelectorAll('#metw h2')].map(e=>e.textContent).join()))
   L.push('  *** no enantiomer panel');
 await step('slow metaboliser',()=>click('[data-cyp="6/6"]'));snap('CYP2B6 *6/*6');
 await step('QT endpoint',()=>click('[data-e=qt]'));snap('QT interval');
 await step('fast metaboliser',()=>click('[data-cyp="4/6"]'));snap('CYP2B6 *4/*6');
 await step('back to wild type',()=>{click('[data-cyp="1/1"]');click('[data-p=induct]')});

 // a drug on two lines, at two strengths
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('second propofol line',()=>click('#drugs .drug [data-dup]'));snap('propofol on two lines');
 await step('strengths differ',()=>{const m=[...document.querySelectorAll('#drugs input[data-f=mix]')];
   if(m.length<3){L.push('  *** too few syringe inputs');return}
   m[0].value=20;m[0].dispatchEvent(new Event('input',{bubbles:true}));
   m[2].value=5;m[2].dispatchEvent(new Event('input',{bubbles:true}))});
 snap('1%, 2% and 0.5%');
 if(document.querySelectorAll('#others h2').length>1)L.push('  *** the two lines drew two panels');
 await step('drop the second line',()=>{const b=[...document.querySelectorAll('#drugs .drug')][1]
   .querySelector('[data-rmd]');if(b)b.click()});
 await step('esketamine in milligrams',()=>{const b=[...document.querySelectorAll('#addDrug .chip')]
   .find(e=>/Esketamine/.test(e.textContent));if(b)b.click()});
 await step('follow it',()=>{const i=[...document.querySelectorAll('#drugs .drug .dh b')]
   .findIndex(e=>/Esketamine/.test(e.textContent));click('[data-main="'+i+'"]')});
 snap('esketamine followed');
 if(/\u00b5mol|umol/.test(T('doseNote')+T('story')))L.push('  *** micromoles still on screen');
 await step('back to induct',()=>click('[data-p=induct]'));

 // propofol with midazolam
 await step('preset induct',()=>click('[data-p=induct]'));
 await step('add midazolam',()=>{const b=[...document.querySelectorAll('#addDrug .chip')]
   .find(e=>/Midazolam/.test(e.textContent));if(b)b.click();else L.push('MISSING midazolam chip')});
 snap('propofol with midazolam');
 if(!document.getElementById('fpm1'))L.push('  *** NO INTERACTION PANEL');
 if(!/averages/.test((document.getElementById('pmxRef')||{}).textContent||''))L.push('  *** NO PMX LINE');
 await step('interaction off',()=>click('#pmx'));snap('interaction off');
 await step('interaction on',()=>click('#pmx'));
 await step('low pressure',()=>set('#map-n',52));
 await step('fast pulse',()=>set('#hr-n',118));snap('MAP 52, HR 118');
 await step('follow the midazolam',()=>{const ds=[...document.querySelectorAll('#drugs .drug')];
   const i=ds.findIndex(e=>/Midazolam/.test(e.querySelector('.dh b').textContent));
   const b=ds[i].querySelector('.dh button[data-main]')||ds[i].querySelector('.dh button');if(b)b.click()});
 snap('midazolam in front');
 await step('add remimazolam too',()=>{const b=[...document.querySelectorAll('#addDrug .chip')]
   .find(e=>/Remimazolam/.test(e.textContent));if(b)b.click()});
 snap('three sedatives');
 await step('back to normal',()=>{set('#map-n',74);set('#hr-n',63);click('[data-p=induct]')});

 L.push('DONE. errors: '+(window.__errs.length?window.__errs.join(' | '):'none'));OUT();
})();
</script>"""
src = src.replace("</body>", driver + "\n</body>", 1)
(sp / "page-drive.html").write_text(src, encoding="utf-8")
print("wrote page-drive.html,", len(src), "bytes")
