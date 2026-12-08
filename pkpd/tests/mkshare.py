import pathlib
# Paths are relative to this file so the harness runs from a fresh clone.
HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "index.html"
OUT  = HERE / "build"
OUT.mkdir(exist_ok=True)
sp = OUT
src = PAGE.read_text(encoding="utf-8")

# a copy that redraws on a timer, because an offscreen iframe gets its animation frames throttled
shim = ('<script>window.requestAnimationFrame=cb=>setTimeout(()=>cb(performance.now()),0);</script>')
i = src.index("<body>") + 6
(sp / "share-page.html").write_text(src[:i] + "\n" + shim + src[i:], encoding="utf-8")

html = r"""<!DOCTYPE html><html><body style="margin:0"><pre id="o">running</pre>
<script>
const PAGE='share-page.html';
const L=[];const out=()=>document.getElementById('o').textContent=L.join('\n');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
function load(hash){return new Promise(res=>{
 const f=document.createElement('iframe');
 f.style.cssText='width:1200px;height:900px;border:0;position:absolute;left:-4000px';
 f.src=PAGE+(hash||'');
 f.onload=()=>setTimeout(()=>res(f),1400);
 document.body.appendChild(f)})}
const snap=d=>({
 drugs:[...d.querySelectorAll('#drugs .drug .dh b')].map(e=>e.textContent).join(','),
 main:[...d.querySelectorAll('#drugs .drug')].findIndex(e=>e.classList.contains('main')),
 rows:[...d.querySelectorAll('#drugs .row input')].map(e=>e.value).join('|'),
 syringes:[...d.querySelectorAll('#drugs input[data-f=mix]')].map(e=>e.value).join('|'),
 lines:[...d.querySelectorAll('#drugs .drug .dh .tag')].map(e=>e.textContent).join(','),
 units:[...d.querySelectorAll('#drugs .row select')].map(e=>e.value).join('|'),
 patient:['age','wt','ht','scr','alb','ffm','map','hr'].map(k=>(d.getElementById(k+'-n')||{}).value).join('|'),
 mods:['v1','v2','v3','cl','q'].map(k=>(d.getElementById('m-'+k)||{}).value).join('|'),
 strip:(d.getElementById('strip')||{}).textContent.replace(/\s+/g,' ').slice(0,200),
 verdict:(d.getElementById('verdict')||{}).textContent.replace(/\s+/g,' ').slice(0,140),
 story:(d.getElementById('story')||{}).textContent.replace(/\s+/g,' ').slice(0,200)});
(async()=>{
 const a=await load('');
 const w=a.contentWindow,d=a.contentDocument;
 try{w.localStorage.removeItem('pkpd-1')}catch(e){}
 const set=(s,v)=>{const e=d.querySelector(s);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))};
 d.querySelector('[data-p=switch]').click();await wait(800);
 set('#scr-n',320);set('#alb-n',18);set('#age-n',71);set('#ffm-n',44);
  set('#map-n',58);set('#hr-n',104);d.getElementById('pmx').click();await wait(600);
 d.querySelector('[data-addd=dex]').click();await wait(800);
 // a second propofol line, at a different strength, with its own syringe on one row
 d.querySelector('#drugs .drug [data-dup]').click();await wait(800);
 {const m=[...d.querySelectorAll('#drugs input[data-f=mix]')];
  m[0].value=20;m[0].dispatchEvent(new Event('input',{bubbles:true}));
  m[2].value=5;m[2].dispatchEvent(new Event('input',{bubbles:true}))}await wait(800);
 set('#m-cl',0.6);set('#m-v1',1.4);await wait(800);
 d.querySelector('[data-e=moaa]')&&d.querySelector('[data-e=moaa]').click();await wait(600);
 d.getElementById('copyLink').click();await wait(600);
 const before=snap(d),hash=w.location.hash;
 L.push('link: '+hash.length+' characters');
 L.push('case: '+before.drugs+'  main='+before.main+'  mods='+before.mods);
 const b=await load(hash);
 const after=snap(b.contentDocument);
 let diffs=0;
 for(const k of Object.keys(before)){
  if(before[k]!==after[k]){diffs++;L.push('*** MISMATCH '+k);L.push('   was: '+before[k]);L.push('   got: '+after[k])}}
 L.push(diffs?('*** '+diffs+' field(s) differ'):'ROUND TRIP: all '+Object.keys(before).length+' fields identical');
 // a link is text someone else wrote, so it must not be able to break anything
 const bad=['#c=not-base64!!','#c=eyJiYWQiOnRydWV9',
  '#c='+btoa('{"D":[{"k":"nosuchdrug","rows":[{"k":"b","t":"x"}]}],"age":99999,"wt":-5}').replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),
  '#c='+btoa('{"D":[{"k":"propofol","rows":[{"k":"b","t":0,"v":1e9,"u":"<img src=x onerror=alert(1)>"}]}]}').replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),
  '#c=','#nonsense'];
 for(const h of bad){
  const f=await load(h),dd=f.contentDocument;
  const s=(dd.getElementById('strip')||{}).textContent||'';
  const bad2=/NaN|Infinity|undefined/.test((dd.getElementById('strip')||{}).textContent+(dd.getElementById('verdict')||{}).textContent);
  L.push('hostile '+JSON.stringify(h).slice(0,30)+' -> '+(s.trim()?'renders':'*** BLANK')
   +(bad2?' *** BAD TEXT':'')+'  drugs: '+[...dd.querySelectorAll('#drugs .drug .dh b')].map(e=>e.textContent).join(','));
  f.remove()}
 out();
})();
</script></body></html>"""
(sp / "share-test.html").write_text(html, encoding="utf-8")
print("wrote share-page.html and share-test.html")
