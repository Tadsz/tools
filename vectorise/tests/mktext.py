"""Builds build/text-test.html: drawings with known text, font, size and angle are saved as JPG,
run through the real page, and scored word by word and pixel by pixel."""
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "build"
OUT.mkdir(exist_ok=True)
(OUT / "page.html").write_text((HERE.parent / "index.html").read_text(encoding="utf-8"), encoding="utf-8")

html = r"""<!DOCTYPE html><html><meta charset="utf-8"><body style="margin:0;font:13px monospace"><pre id="o">running</pre>
<div id="fs"></div>
<script>
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const frame=()=>new Promise(r=>{const f=document.createElement('iframe');f.src='page.html?'+Date.now();f.style='width:1300px;height:900px;border:0';f.onload=()=>r(f);document.getElementById('fs').append(f)});
// ---- drawings. text() draws a string and remembers what it wrote, where and in which font.
function sheet(w,h,k,paint){const c=document.createElement('canvas');c.width=w*k;c.height=h*k;const x=c.getContext('2d');x.scale(k,k);x.fillStyle='#fff';x.fillRect(0,0,w,h);const truth=[];
 const text=(s,X,Y,font,o={})=>{x.save();x.translate(X,Y);x.rotate((o.deg||0)*Math.PI/180);x.font=font;x.fillStyle=o.col||'#000';x.fillText(s,0,0);
  let at=0;const a=(o.deg||0)*Math.PI/180;s.split(' ').forEach(q=>{const u0=x.measureText(s.slice(0,at)).width,u1=u0+x.measureText(q).width,size=parseFloat(font.match(/([\d.]+)px/)[1]),u=(u0+u1)/2,v=-size*.3;if(q)truth.push({t:q,x:k*(X+u*Math.cos(a)-v*Math.sin(a)),y:k*(Y+u*Math.sin(a)+v*Math.cos(a)),r:k*Math.max(size*.45,(u1-u0)*.3),size:size*k,font});at+=q.length+1});x.restore()};
 paint(x,text);return{canvas:c,truth}}
const D={
 circuit:k=>sheet(900,560,k,(x,t)=>{x.lineWidth=2;const A='16px Arial';
  const b=(X,Y,w,h,f,r)=>{x.beginPath();x.roundRect(X,Y,w,h,r);x.fillStyle=f;x.fill();x.strokeStyle='#000';x.stroke()};
  t('Breathing circuit',40,48,'600 24px Arial');b(60,200,150,120,'#cfe0ff',0);t('Ventilator',100,266,A);b(330,110,130,60,'#ffe3b8',14);t('Humidifier',358,146,A);b(330,350,130,60,'#e3e6ea',14);t('Filter',375,386,A);
  x.strokeStyle='#1d5fd1';x.lineWidth=3;x.beginPath();x.moveTo(210,230);x.lineTo(270,230);x.lineTo(270,140);x.lineTo(330,140);x.moveTo(460,140);x.lineTo(600,140);x.lineTo(600,240);x.stroke();
  x.strokeStyle='#c8281e';x.beginPath();x.moveTo(600,300);x.lineTo(600,380);x.lineTo(460,380);x.moveTo(330,380);x.lineTo(270,380);x.lineTo(270,290);x.lineTo(210,290);x.stroke();
  x.strokeStyle='#000';x.lineWidth=2;x.beginPath();x.arc(600,270,30,0,7);x.stroke();t('Y',595,276,A);x.beginPath();x.moveTo(630,270);x.lineTo(690,270);x.stroke();
  x.beginPath();x.ellipse(760,270,70,95,0,0,7);x.fillStyle='#f9d5d0';x.fill();x.stroke();t('Lungs',738,276,A);
  t('Inspiratory limb',480,128,'13px Arial');t('Expiratory limb',480,400,'13px Arial');t('PEEP 5–10 cmH',62,344,'13px Arial');t('2',152.5,348,'9px Arial');t('O',158,344,'13px Arial');
  x.lineWidth=1.5;x.beginPath();x.moveTo(60,500);for(let i=0;i<=340;i++){const q=i%110;x.lineTo(60+i,500-(q<45?50*(1-Math.exp(-q/14)):50*Math.exp(-(q-45)/14)))}x.stroke();t('Flow (L/min) over time',420,495,'13px Arial')}),
 chart:k=>sheet(800,600,k,(x,t)=>{x.fillStyle='#1b2a41';x.fillRect(0,0,800,60);t('Figure 2. Oxygen delivery',20,38,'bold 24px Georgia',{col:'#fff'});
  x.fillStyle='#ddd';for(let i=0;i<=8;i++){x.fillRect(80,120+i*40,400,1);x.fillRect(80+i*50,120,1,321)}x.strokeStyle='#000';x.lineWidth=1;x.beginPath();x.moveTo(80.5,120);x.lineTo(80.5,440.5);x.lineTo(480,440.5);x.stroke();
  for(let i=0;i<=8;i++){t(String(i*10),58,444-i*40,'12px Arial',{col:'#333'});t(String(i*5),76+i*50,458,'12px Arial',{col:'#333'})}
  t('Saturation (%)',40,320,'14px Times New Roman',{deg:-90});t('Partial pressure (kPa)',215,485,'14px Times New Roman');
  for(const[c,a]of[['#e07b00',60],['#00857c',120],['#8a2be2',200]]){x.strokeStyle=c;x.lineWidth=2;x.beginPath();for(let i=0;i<=400;i++)x.lineTo(80+i,440-300*i**2.7/(i**2.7+a**2.7));x.stroke()}
  x.fillStyle='#f2f7ee';x.strokeStyle='#5b8c3a';x.lineWidth=1.5;x.beginPath();x.roundRect(520,120,260,130,10);x.fill();x.stroke();
  t('DO',540,160,'15px Arial');t('2',562.5,164,'10px Arial');t('= CO × CaO',573,160,'15px Arial');t('2',655,164,'10px Arial');t('× 10',665,160,'15px Arial');t('Normal: 950 to 1150 mL/min',540,195,'italic 15px Times New Roman');t('Critical below 330',540,225,'bold 15px Arial',{col:'#a01818'})}),
 fonts:k=>sheet(900,640,k,(x,t)=>{const F=['Arial','Helvetica','Times New Roman','Georgia','Verdana','Courier New','Trebuchet MS','Tahoma','Arial Narrow','Comic Sans MS'];
  F.forEach((f,i)=>{t('Mean arterial pressure 65 mmHg',30,50+i*56,'20px '+f);t('Cardiac output, 5.2 L/min',480,40+i*56,'bold 16px '+f);t('Lactate below 2.0 mmol/L',480,62+i*56,'italic 14px '+f)})}),
 angles:k=>sheet(900,700,k,(x,t)=>{const f='17px Arial';t('Vertical upward label',60,330,f,{deg:-90});t('Vertical downward label',100,80,f,{deg:90});t('Upside down caption',420,60,f,{deg:180});
  t('Rising thirty degrees',180,330,f,{deg:-30});t('Falling forty-five',480,120,f,{deg:45});t('Steep sixty line',250,600,'17px Times New Roman',{deg:-60});t('Slightly tilted sentence here',420,500,f,{deg:-8});
  t('Horizontal reference text',420,640,f);t('Blood flow',700,300,'bold 18px Georgia',{deg:-90,col:'#b01020'});t('Pressure',760,120,'18px Verdana',{deg:90,col:'#1040a0'});x.lineWidth=2;x.strokeStyle='#000';x.strokeRect(20,20,860,660)}),
 flow:k=>sheet(1000,560,k,(x,t)=>{const b=(X,Y,w,h,c)=>{x.fillStyle=c;x.fillRect(X,Y,w,h);x.strokeStyle='#333';x.lineWidth=1.5;x.strokeRect(X,Y,w,h)};const f='14px Helvetica';
  b(380,30,240,54,'#fff');t('Assessed for eligibility',430,54,f);t('(n = 1250)',465,72,f);b(640,120,300,90,'#fff');t('Excluded (n = 310)',655,142,f);t('Declined to participate (n = 84)',670,164,f);t('Not meeting criteria (n = 226)',670,186,f);
  b(380,240,240,40,'#dfe9f7');t('Randomised (n = 940)',430,265,'bold 14px Helvetica');b(100,330,280,60,'#fff');t('Allocated to intervention (n = 471)',118,354,f);t('Received allocated treatment',118,374,f);b(620,330,280,60,'#fff');t('Allocated to control (n = 469)',638,354,f);t('Lost to follow-up (n = 12)',638,374,f);
  b(100,450,280,50,'#1d4f8c');t('Analysed (n = 465)',178,480,'bold 15px Helvetica',{col:'#fff'});b(620,450,280,50,'#1d4f8c');t('Analysed (n = 457)',698,480,'bold 15px Helvetica',{col:'#fff'});
  x.strokeStyle='#333';x.beginPath();x.moveTo(500,84);x.lineTo(500,240);x.moveTo(500,165);x.lineTo(640,165);x.moveTo(500,280);x.lineTo(500,305);x.moveTo(240,330);x.lineTo(240,305);x.lineTo(760,305);x.lineTo(760,330);x.moveTo(240,390);x.lineTo(240,450);x.moveTo(760,390);x.lineTo(760,450);x.stroke()}),
 // The next three were added after the settings had been chosen on the first five. Their first score is in README.md; the
 // faults they showed were then fixed, so they are no longer unseen.
 pump:k=>sheet(960,620,k,(x,t)=>{const H='15px Helvetica',box=(X,Y,w,h,f,s)=>{x.beginPath();x.roundRect(X,Y,w,h,8);x.fillStyle=f;x.fill();x.lineWidth=1.5;x.strokeStyle=s;x.stroke()};
  t('ECMO circuit: venovenous configuration',30,42,'bold 22px Helvetica',{col:'#17324d'});t('Not to scale',30,64,'italic 13px Helvetica',{col:'#666'});
  box(60,120,170,80,'#fde8e6','#b3261e');t('Drainage cannula',84,155,H);t('23–29 Fr',114,178,'13px Helvetica',{col:'#555'});box(400,120,170,80,'#e6f0fd','#1e56b3');t('Centrifugal pump',428,155,H);t('3000–4000 rpm',441,178,'13px Helvetica',{col:'#555'});
  box(720,120,180,80,'#e9f7ec','#2c7a3f');t('Membrane oxygenator',736,155,H);t('Sweep gas 2–6 L/min',748,178,'13px Helvetica',{col:'#555'});box(400,400,170,80,'#fff7dc','#9a7400');t('Return cannula',436,435,H);t('17–21 Fr',460,458,'13px Helvetica',{col:'#555'});
  x.lineWidth=3;x.strokeStyle='#7b1fa2';x.beginPath();x.moveTo(230,160);x.lineTo(400,160);x.moveTo(570,160);x.lineTo(720,160);x.stroke();x.strokeStyle='#d32f2f';x.beginPath();x.moveTo(810,200);x.lineTo(810,440);x.lineTo(570,440);x.stroke();
  t('Pven',300,148,H);t('Pint',632,148,H);t('Part',824,300,H,{deg:90});t('Blood flow 4.5 L/min',640,428,'14px Helvetica');t('Alarm if Pven < –100 mmHg',60,300,'bold 14px Helvetica',{col:'#b3261e'});t('Target SpO2 88–92%',60,330,H);t('Heparin 10 IU/kg/h, aPTT 50–70 s',60,356,H);t('Temperature 37.0 °C',60,382,H)}),
 tabel:k=>sheet(900,520,k,(x,t)=>{const T='16px Times New Roman',B='bold 16px Times New Roman';t('Tabel 1. Uitgangswaarden bij opname',40,46,'bold 20px Times New Roman');x.fillStyle='#e9edf2';x.fillRect(40,70,820,36);
  t('Kenmerk',56,94,B);t('Interventie (n = 128)',360,94,B);t('Controle (n = 131)',620,94,B);const R=[['Leeftijd, jaren','64 (55–73)','66 (57–74)'],['Man, aantal (%)','79 (62)','83 (63)'],['Gewicht, kg','81 ± 14','79 ± 15'],['APACHE IV-score','72 (58–91)','75 (60–94)'],['Lactaat, mmol/l','2,4 (1,6–4,1)','2,6 (1,7–4,3)'],['Noradrenaline, µg/kg/min','0,18','0,21'],['Beademing bij opname','96 (75)','101 (77)'],['Overleden binnen 90 dagen','31 (24)','38 (29)']];
  R.forEach((r,i)=>{const y=134+i*40;t(r[0],56,y,T);t(r[1],360,y,T);t(r[2],620,y,T);x.fillStyle='#c9d0d8';x.fillRect(40,y+14,820,1)});t('Mediaan (interkwartielafstand) of gemiddelde ± standaarddeviatie',40,486,'italic 14px Times New Roman')}),
 lung:k=>sheet(800,560,k,(x,t)=>{const V='14px Verdana';t('Pressure–volume loop',30,40,'bold 20px Verdana');x.lineWidth=2;x.strokeStyle='#222';x.beginPath();x.moveTo(100,90);x.lineTo(100,470);x.lineTo(700,470);x.stroke();
  for(let i=0;i<=6;i++){x.fillStyle='#222';x.fillRect(100+i*95,470,1.5,7);t(String(i*5),94+i*95,494,'13px Verdana');x.fillRect(93,470-i*60,7,1.5);t(String(i*100),i?62:80,475-i*60,'13px Verdana')}
  x.strokeStyle='#0b6e99';x.lineWidth=2.5;x.beginPath();for(let i=0;i<=100;i++)x.lineTo(100+5.7*i,470-340/(1+Math.exp(-(i-55)/9)));for(let i=100;i>=0;i--)x.lineTo(100+5.7*i,470-340/(1+Math.exp(-(i-34)/11))*(1-.00*i));x.stroke();
  t('Airway pressure (cmH',300,530,V);t('Volume (mL)',34,320,V,{deg:-90});t('Lower inflection point',330,452,V,{col:'#0b6e99'});t('Upper inflection point',470,112,V,{col:'#0b6e99'});t('Expiration',210,250,V,{deg:-62});t('Inspiration',520,330,V,{deg:-58});
  x.setLineDash([5,4]);x.lineWidth=1;x.strokeStyle='#888';x.beginPath();x.moveTo(340,470);x.lineTo(340,130);x.stroke();x.setLineDash([]);t('PEEP',318,122,'bold 13px Verdana')}),
 // And these two after that: scored once, before anything was changed for them.
 shock:k=>sheet(1000,640,k,(x,t)=>{const A='15px Avenir Next',B='600 16px Avenir Next',W={col:'#fff'},box=(X,Y,w,h,f)=>{x.beginPath();x.roundRect(X,Y,w,h,10);x.fillStyle=f;x.fill()},ln=(...p)=>{x.strokeStyle='#5b6770';x.lineWidth=2;x.beginPath();p.forEach(([a,b])=>x.lineTo(a,b));x.stroke()};
  t('Management of septic shock',40,48,'600 26px Avenir Next',{col:'#1b2a38'});box(360,80,280,64,'#1f4e79');t('Lactate > 2 mmol/L',428,108,B,W);t('and MAP < 65 mmHg',430,130,A,W);ln([500,144],[500,190]);ln([200,190],[800,190]);ln([200,190],[200,220]);ln([500,190],[500,220]);ln([800,190],[800,220]);
  box(70,220,260,96,'#e2f0d9');t('Fluids',90,248,B);t('Ringer 30 mL/kg in 3 h',90,274,A);t('Reassess after each 500 mL',90,298,A);box(370,220,260,96,'#fce4d6');t('Vasopressors',390,248,B);t('Noradrenaline 0.05–0.5 µg/kg/min',390,274,'14px Avenir Next');t('Vasopressin 0.03 U/min',390,298,A);box(670,220,260,96,'#ddebf7');t('Antibiotics',690,248,B);t('Within 1 hour of recognition',690,274,A);t('Cultures first, ×2',690,298,A);
  ln([500,316],[500,370]);box(340,370,320,70,'#7f1d1d');t('Still hypotensive?',424,400,B,W);t('Hydrocortisone 200 mg per day',384,424,A,W);t('yes',512,350,'italic 14px Avenir Next');t('no',700,398,'italic 14px Avenir Next');ln([660,405],[790,405],[790,470]);box(680,470,220,56,'#efefef');t('Continue and de-escalate',698,503,A);
  t('Source: local protocol, version 4.2 (March 2024)',40,610,'12px Avenir Next',{col:'#66717c'});t('Time from onset (h)',36,430,'13px Avenir Next',{deg:-90})}),
 monitor:k=>sheet(900,600,k,(x,t)=>{const M='14px Menlo',G='17px Gill Sans';t('Arterial pressure waveform',40,44,'bold 24px Gill Sans',{col:'#222'});x.strokeStyle='#999';x.lineWidth=1;for(let i=0;i<6;i++){x.beginPath();x.moveTo(90,100+i*60);x.lineTo(840,100+i*60);x.stroke();t(String(140-20*i),54,105+i*60,M)}
  x.strokeStyle='#b00020';x.lineWidth=2.5;x.beginPath();for(let i=0;i<=750;i++){const p=(i%150)/150,y=p<.12?p/.12:p<.36?1-.45*(p-.12)/.24:p<.4?.5:p<.46?.56:.56*(1-(p-.46)/.54);x.lineTo(90+i,380-250*y)}x.stroke();
  t('Systolic peak',160,92,G);t('Dicrotic notch',345,232,G);t('Diastole',470,352,G);t('mmHg',22,260,G,{deg:-90});t('time (s)',440,440,G);for(let i=0;i<=5;i++)t((i*.8).toFixed(1),80+i*150,420,M);
  t('SV = 72 mL',60,500,M);t('CO = 5.4 L/min',60,526,M);t('SVR = 1185 dyn·s/cm5',60,552,M);t('Pulse pressure variation 13%: likely fluid responsive',330,500,G);t('Damping: optimal (1–2 oscillations after flush)',330,530,G);t('Zero at the level of the right atrium',330,560,'italic 17px Gill Sans',{col:'#0b5e8a'})})};
const pix=c=>c.getContext('2d',{willReadFrequently:true}).getImageData(0,0,c.width,c.height).data;
async function run(name,k,q,opt={}){
 const w=(opt.frame||await frame()).contentWindow,E=c=>w.eval(c),{canvas,truth}=D[name](k),jpg=await new Promise(r=>canvas.toBlob(r,'image/jpeg',q)),t0=performance.now();
 w.__b=jpg;await E("load(__b,'t.jpg')");let old=null,t1=0;
 for(;;){await wait(60);if(!old&&E('!!res')){old=E('makeSVG()')}if(E("!!res&&!!txt&&txt.key===res.key&&!worker&&$('busy').hidden&&res.masked"))break;if(/failed|could not/.test(E("$('ocrnote').textContent")))return{name,k,q,fail:E("$('ocrnote').textContent")};if(performance.now()-t0>40000)return{name,k,q,fail:'timeout '+E("$('ocrnote').textContent")}}
 t1=performance.now()-t0;const T=E('txt.texts'),runs=T.flatMap(t=>t.runs.map(r=>({...r,th:t.th,face:t.face})).reduce((a,r)=>{const p=a[a.length-1];if(p&&p.t==='°'&&p.ok===r.ok)a[a.length-1]={...r,t:'°'+r.t,d:p.d+r.d};else a.push(r);return a},[])); // the page sets ° apart from C
 let right=0,wrong=[],traced=[];
 const mid=r=>{const n=(r.d.match(/-?[\d.]+ -?[\d.]+/g)||[]).map(p=>p.split(' ').map(Number));let a=1e9,b=-1e9,c=1e9,d=-1e9;for(const[x,y]of n){a=Math.min(a,x);b=Math.max(b,x);c=Math.min(c,y);d=Math.max(d,y)}return[(a+b)/2,(c+d)/2]};
 const M=runs.map(r=>({r,m:mid(r)})),fonts={},hit=new Set();
 for(const g of truth){const c=M.filter(o=>Math.hypot(o.m[0]-g.x,o.m[1]-g.y)<g.r+g.size*.3).sort((a,b)=>(b.r.t===g.t)-(a.r.t===g.t)||Math.hypot(a.m[0]-g.x,a.m[1]-g.y)-Math.hypot(b.m[0]-g.x,b.m[1]-g.y))[0];
  if(!c){traced.push(g.t+' (unread)');continue}hit.add(c.r);if(!c.r.ok){traced.push(g.t+(c.r.t===g.t?'':'→'+c.r.t)+' '+c.r.E.toFixed(2)+'/'+Math.round(c.r.conf));continue}
  if(c.r.t===g.t){right++;const n=g.font.replace(/[\d.]+px /,'')+' → '+c.r.face.id+(c.r.face.w>400?' bold':'')+(c.r.face.it?' italic':'');fonts[n]=(fonts[n]||0)+1}else wrong.push(g.t+'→'+c.r.t+' '+c.r.E.toFixed(2)+'/'+Math.round(c.r.conf)+(c.r.was?' was '+c.r.was:''))}
 const extra=runs.filter(r=>r.ok&&!hit.has(r)).map(r=>r.t+' '+r.E.toFixed(2)+'/'+Math.round(r.conf));
 let err={};if(!opt.quick){const z=4/k>=2?3:2,big=pix(D[name](k*z).canvas),im=await createImageBitmap(jpg),c=document.createElement('canvas');c.width=canvas.width*z;c.height=canvas.height*z;const x=c.getContext('2d',{willReadFrequently:true});
  const cmp=()=>{const a=pix(c);let e=0;for(let i=0;i<a.length;i+=4)e+=Math.abs(a[i]-big[i])+Math.abs(a[i+1]-big[i+1])+Math.abs(a[i+2]-big[i+2]);return +(e/a.length*4/3).toFixed(2)};
  const svg=async s=>{const u=URL.createObjectURL(new Blob([s.replace(/width="\d+" height="\d+"/,`width="${c.width}" height="${c.height}"`)],{type:'image/svg+xml'})),i=new Image();i.src=u;await i.decode();x.drawImage(i,0,0,c.width,c.height)};
  x.imageSmoothingQuality='high';x.drawImage(im,0,0,c.width,c.height);err.jpg=cmp();await svg(old);err.traced=cmp();await svg(E('makeSVG()'));err.text=cmp()}
 return{name,k,q,words:truth.length,right,wrong,traced,extra,err,fonts,near:runs.filter(r=>r.ok&&r.near).length,ms:Math.round(t1)}}
const show=r=>r.fail?`${r.name} ×${r.k} q${r.q}: FAIL ${r.fail}`:`${r.name} ×${r.k} q${r.q}: ${r.right}/${r.words} right, ${r.wrong.length} wrong, ${r.traced.length} traced, ${r.near} in a closest font | error jpg ${r.err.jpg} traced ${r.err.traced} text ${r.err.text} | ${r.ms} ms` +(r.t?` (${r.t})`:'')+(r.wrong.length?`\n   wrong: ${r.wrong.join(' ; ')}`:'')+(r.traced.length?`\n   traced: ${r.traced.join(' ; ')}`:'')+(r.extra.length?`\n   extra: ${r.extra.join(' ; ')}`:'');
const ALL=[['circuit',1,.6],['circuit',2,.6],['chart',1,.6],['chart',2,.6],['fonts',1,.7],['fonts',2,.7],['angles',1,.7],['angles',2,.7],['flow',1,.6],['flow',2,.6]],
 FRESH=[['pump',1,.6],['pump',2,.6],['tabel',1,.6],['tabel',2,.6],['lung',1,.6],['lung',2,.6]],
 LAST=[['shock',1,.6],['shock',2,.6],['monitor',1,.6],['monitor',2,.6]];
// Two pages side by side, each with its own OCR workers. #circuit,chart limits the run; #manual only loads the functions.
async function suite(list,opt={}){const R=[],o=document.getElementById('o');let n=0;window.done=false;const t0=performance.now();
 await Promise.all([0,1].map(async()=>{const f=await frame();while(n<list.length){const i=n++;try{R[i]=await run(...list[i],{...opt,frame:f})}catch(e){R[i]={name:list[i][0],k:list[i][1],q:list[i][2],fail:e.message}}o.textContent=R.filter(Boolean).map(show).join('\n')}f.remove()}));
 const ok=R.filter(r=>!r.fail),sum=k=>ok.reduce((a,r)=>a+(r[k].length??r[k]),0);o.textContent+=`\n\nTOTAL ${sum('right')}/${sum('words')} right, ${sum('wrong')} wrong, ${sum('traced')} traced, ${sum('extra')} extra, ${R.length-ok.length} failed, ${Math.round((performance.now()-t0)/1000)} s\ndone`;window.R=R;window.done=true}
if(location.hash!=='#manual')suite(location.hash==='#last'?LAST:location.hash==='#fresh'?FRESH:[...ALL,...FRESH,...LAST].filter(a=>!location.hash||location.hash.includes(a[0])));
</script></body></html>"""
(OUT / "text-test.html").write_text(html, encoding="utf-8")
print(OUT / "text-test.html")
