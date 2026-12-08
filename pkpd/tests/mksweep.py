import pathlib, re, json
# Paths are relative to this file so the harness runs from a fresh clone.
HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "index.html"
OUT  = HERE / "build"
OUT.mkdir(exist_ok=True)

# Every drug's model says what it can show: an entry in HP lists its effect endpoints, and metDefs
# says whether it has metabolites worth drawing. The page is then supposed to show exactly those
# panels and no others. Nothing used to check that, and Colin's three dexmedetomidine endpoints sat
# implemented, model-tested and unreachable because one array was empty. This reads the expectations
# out of the source rather than from a list someone has to remember to update, then drives the page
# and compares.
src = PAGE.read_text(encoding="utf-8")

def region(start):
    i = src.index(start)
    return src[i:src.index("\nconst ", i + len(start))]

dreg, hreg = region("const DRUG={"), region("const HP={")
names = dict(re.findall(r"\n (\w+):\{n:'([^']+)'", dreg))
hp = {}
for k, e in re.findall(r"\n (\w+):\{wake:\{[^}]*\},effs:\[([^\]]*)\]", hreg):
    hp[k] = [x.strip("'") for x in e.split(",") if x.strip()]
md = re.search(r"const metDefs=p=>(.*?)\n(?:const|function) ", src, re.S).group(1)
met = set(re.findall(r"p\.drug==='(\w+)'", md))

if not names or not hp:
    raise SystemExit("could not read DRUG or HP out of the page; the sweep would pass vacuously")

want = {k: {"n": n, "effs": hp.get(k, []), "met": k in met} for k, n in names.items()}

top = """
<pre id="TESTOUT" style="white-space:pre-wrap"></pre>
<script>window.requestAnimationFrame=cb=>setTimeout(()=>cb(performance.now()),0);
try{localStorage.removeItem('pkpd-1')}catch(e){}</script>
"""
i = src.index("<body>") + 6
page = src[:i] + top + src[i:]

drv = """
<script>
const WANT=""" + json.dumps(want) + """;
(async()=>{
 const L=[],OUT=()=>{document.getElementById('TESTOUT').textContent=L.join('\\n')};
 try{
  const wait=()=>new Promise(r=>setTimeout(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(r,2))),1));
  const settle=async()=>{for(let i=0;i<5;i++)await wait()};
  const qa=s=>[...document.querySelectorAll(s)];
  const vis=id=>{const e=document.getElementById(id);return !!e&&!e.hidden&&e.innerHTML.trim().length>0};
  let bad=0,seen=0;
  L.push('drug'.padEnd(24)+'effect panel  metabolite panel');
  for(const k of Object.keys(WANT)){
   const w=WANT[k];
   const add=qa('#addDrug .chip').find(e=>e.textContent.indexOf(w.n)>=0);
   if(add){add.click();await settle()}
   const i2=qa('#drugs .drug .dh b').findIndex(e=>e.textContent===w.n);
   if(i2<0){L.push(w.n.padEnd(24)+'*** could not add it');bad++;OUT();continue}
   seen++;
   const f=document.querySelector('[data-main="'+i2+'"]'); if(f){f.click();await settle()}
   const effPanel=!document.getElementById('eff').hidden, metPanel=vis('metw');
   L.push(w.n.padEnd(24)+String(effPanel).padEnd(14)+String(metPanel));
   if(!!w.effs.length!==effPanel){bad++;
    L.push('   *** its model lists '+JSON.stringify(w.effs)+' but the panel is '+(effPanel?'shown':'HIDDEN'))}
   if(w.met!==metPanel){bad++;
    L.push('   *** metDefs says '+w.met+' but the metabolite panel is '+(metPanel?'shown':'HIDDEN'))}
   OUT();
   const rm=qa('#drugs .drug')[i2].querySelector('[data-rmd]'); if(rm){rm.click();await settle()}
  }
  L.push('');
  L.push(bad?('*** '+bad+' mismatches over '+seen+' drugs')
             :('every one of '+seen+' drugs reaches exactly the panels its model supports'));
 }catch(e){L.push('THREW: '+(e&&e.message||e))}
 OUT();
})();
</script>
"""
(OUT / "panel-sweep.html").write_text(page.replace("</body>", drv + "</body>"), encoding="utf-8")
print("wrote panel-sweep.html for", len(want), "drugs")
