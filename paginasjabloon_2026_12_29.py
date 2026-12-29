# [2026-12-29] The page's HTML. Kept apart from the grid builder so the layout
# can be changed without recomputing, and generated so it cannot drift.
HTML = r"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hittebelasting bij een 16 km-loop</title>
<meta name="claude:search" content="Interactief instrument dat laat zien hoe de hittebelasting van een hardloopveld verandert met de WBGT, bij een generiek evenement van 16 kilometer. Je verschuift de WBGT en ziet hoeveel van het veld binnen de gevalideerde band van het model blijft, welke lopers je als hulpverlener in de gaten houdt, en hoe het profiel van de zwaarst belaste lopers eruitziet. Gemaakt met de Thermopoulos- en HESTIA-suite voor hittestress bij hardloopevenementen; te gebruiken als voorbereiding voor organisatoren, GHOR en medische posten.">
<style>
 :root{--ink:#1a1a1a;--grijs:#6b6b6b;--lijn:#d8d8d8;--vlak:#f6f6f4;
       --rood:#b2182b;--donker:#4d4d4d;--blauw:#2166ac;--groen:#4a7c59;
       --amber:#c89b3c;--alarm:#9a3324;}
 *{box-sizing:border-box}
 body{margin:0;font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
      color:var(--ink);background:#fff}
 .wrap{max-width:980px;margin:0 auto;padding:22px 18px 60px}
 h1{font-size:25px;line-height:1.25;margin:0 0 6px;font-weight:650}
 .sub{color:var(--grijs);margin:0 0 22px;font-size:15px}
 .kaart{border:1px solid var(--lijn);border-radius:10px;padding:16px 18px;margin:0 0 16px;background:#fff}
 .kaart h2{font-size:13px;letter-spacing:.07em;text-transform:uppercase;color:var(--grijs);
           margin:0 0 12px;font-weight:650}
 .schuif{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--lijn);
         padding:14px 0 12px;margin-bottom:18px}
 .schuifrij{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}
 .wbgtnum{font-size:34px;font-weight:650;font-variant-numeric:tabular-nums;min-width:112px}
 .wbgtnum small{font-size:15px;font-weight:400;color:var(--grijs)}
 input[type=range]{width:100%;margin:12px 0 4px;accent-color:var(--rood)}
 .ticks{display:flex;justify-content:space-between;color:var(--grijs);font-size:12px;
        font-variant-numeric:tabular-nums}
 .cond{color:var(--grijs);font-size:14px}
 .balk{display:flex;height:34px;border-radius:6px;overflow:hidden;border:1px solid var(--lijn)}
 .balk div{display:flex;align-items:center;justify-content:center;color:#fff;font-size:13px;
           font-weight:600;transition:width .18s ease;white-space:nowrap;overflow:hidden}
 .b1{background:var(--groen)}.b2{background:var(--amber)}.b3{background:var(--alarm)}
 .legvak{display:flex;gap:18px;flex-wrap:wrap;margin-top:10px;color:var(--grijs);font-size:13px}
 .legvak span b{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:6px}
 .groot{font-size:19px;font-weight:600;margin:2px 0 8px;line-height:1.4}
 .nuance{color:var(--grijs);font-size:14px;margin:6px 0 0}
 table{border-collapse:collapse;width:100%;font-size:14.5px}
 th,td{text-align:right;padding:7px 9px;border-bottom:1px solid var(--lijn);
       font-variant-numeric:tabular-nums}
 th:first-child,td:first-child{text-align:left}
 thead th{color:var(--grijs);font-weight:600;font-size:13px}
 tr.flauw td{color:var(--grijs)}
 .wrn{background:var(--vlak);border-left:3px solid var(--grijs);padding:11px 14px;
      color:var(--grijs);font-size:14px;border-radius:0 6px 6px 0;margin-top:12px}
 .grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}
 .pnl{font-size:12px;color:var(--grijs);text-align:center;margin:0 0 2px}
 svg{display:block;width:100%;height:auto}
 footer{color:var(--grijs);font-size:12.5px;border-top:1px solid var(--lijn);
        padding-top:14px;margin-top:26px;line-height:1.6}
 code{font:12.5px/1.4 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--vlak);
      padding:1px 5px;border-radius:4px}
 @media(max-width:720px){.grid3{grid-template-columns:1fr}.wbgtnum{font-size:29px}}
</style></head><body><div class="wrap">

<h1>Hittebelasting bij een 16 km-loop</h1>
<p class="sub">Een generiek evenement van 16 km met een start om 14:00, doorgerekend met
HESTIA. Verschuif de WBGT en kijk wat er met het veld gebeurt — en met de geldigheid van
het model zelf.</p>

<div class="schuif">
 <div class="schuifrij">
  <div class="wbgtnum"><span id="wv">24,0</span> <small>WBGT °C</small></div>
  <div class="cond" id="cond"></div>
 </div>
 <input type="range" id="sl" min="0" max="1000" value="375">
 <div class="ticks" id="tk"></div>
</div>

<div class="kaart">
 <h2>1 &nbsp;Staat van het veld</h2>
 <div class="balk">
  <div class="b1" id="g1"></div><div class="b2" id="g2"></div><div class="b3" id="g3"></div>
 </div>
 <div class="legvak">
  <span><b style="background:var(--groen)"></b>binnen de gevalideerde band (tot 40,5 °C)</span>
  <span><b style="background:var(--amber)"></b>verhoogde onzekerheid (40,5–42)</span>
  <span><b style="background:var(--alarm)"></b>geen betrouwbare fysiologie (boven 42)</span>
 </div>
 <p class="groot" id="staat"></p>
 <p class="nuance" id="staatnu"></p>
 <div class="wrn" id="omk" style="display:none"></div>
</div>

<div class="kaart">
 <h2>2 &nbsp;Wie houdt u in de gaten</h2>
 <p class="groot" id="regel"></p>
 <p class="nuance" id="regelnu"></p>
</div>

<div class="kaart">
 <h2>3 &nbsp;Het profiel van de zwaarst belaste lopers</h2>
 <table><thead><tr><th>kenmerk</th><th>belast</th><th>de rest</th><th>verschil</th></tr></thead>
 <tbody id="prof"></tbody></table>
 <p class="nuance">Belast = de berekende cardiovasculaire reserve raakt op.
 Leeftijd en geslacht staan er bewust in: ze scheiden niet, en daarop selecteren
 kost aandacht die elders nodig is.</p>
</div>

<div class="kaart">
 <h2>4 &nbsp;De curven, als achtergrond</h2>
 <div class="grid3" id="curven"></div>
 <div class="legvak" style="margin-top:12px">
  <span><b style="background:var(--rood)"></b>sneller dan <span id="t1"></span> min/km</span>
  <span><b style="background:var(--donker)"></b>midden</span>
  <span><b style="background:var(--blauw)"></b>langzamer dan <span id="t2"></span> min/km</span>
 </div>
 <div class="wrn">De banden zijn 95 %-bootstrapintervallen over de gesimuleerde lopers —
 <b>alleen steekproefspreiding</b>. De onzekerheid in de kalibratie zelf is veel groter en
 staat hier niet in. Het grijze deel van elk paneel is waar minder dan de helft van het veld
 nog binnen de gevalideerde band valt; daarboven zijn de curven extrapolatie.</div>
</div>

<footer id="voet"></footer>
</div>
<script>const D = __DATA__;</script>
<script>
const $=i=>document.getElementById(i);
const nl=(x,n=1)=>x.toLocaleString('nl-NL',{minimumFractionDigits:n,maximumFractionDigits:n});
const R=D.data, M=D.meta, W=R.map(r=>r.wbgt), W0=W[0], W1=W[W.length-1];
function ip(w){ // interpolate between grid levels
 if(w<=W0)return{i:0,j:0,f:0}; if(w>=W1)return{i:R.length-1,j:R.length-1,f:0};
 for(let k=0;k<R.length-1;k++) if(w>=W[k]&&w<=W[k+1])
   return{i:k,j:k+1,f:(w-W[k])/(W[k+1]-W[k])};
 return{i:R.length-1,j:R.length-1,f:0};}
const lin=(a,b,f)=>a+(b-a)*f;
const lg=(a,b,f)=>Math.exp(lin(Math.log(Math.max(a,1e-6)),Math.log(Math.max(b,1e-6)),f));
const dichtst=w=>R[W.reduce((b,v,k)=>Math.abs(v-w)<Math.abs(W[b]-w)?k:b,0)];

// WBGT where half the field leaves the validated band
let GRENS=null;
for(let k=0;k<R.length-1;k++){const a=R[k].band[0],b=R[k+1].band[0];
 if(a>=50&&b<50){GRENS=W[k]+(a-50)/(a-b)*(W[k+1]-W[k]);break;}}

function curve(ep,li,ti){return R.map(r=>r.curven[ep].find(c=>c.l===li&&c.t===ti));}
const KL=['var(--rood)','var(--donker)','var(--blauw)'];
const KLH=['#b2182b','#4d4d4d','#2166ac'];

function tekenCurven(w){
 const host=$('curven'); host.innerHTML='';
 const yy=[]; for(const ep of['ehs','ehe'])for(let l=0;l<3;l++)for(let t=0;t<3;t++)
   curve(ep,l,t).forEach(c=>{yy.push(c.lo,c.hi)});
 const ymin=Math.max(0.05,Math.min(...yy)*0.8), ymax=Math.max(...yy)*1.2;
 const X=w=>(w-W0)/(W1-W0), Y=v=>1-(Math.log(v)-Math.log(ymin))/(Math.log(ymax)-Math.log(ymin));
 const nm={ehs:'Hitteberoerte',ehe:'Hitte-uitputting'};
 const lf=['tot '+M.leef_grens[0]+' jaar',M.leef_grens[0]+'–'+M.leef_grens[1]+' jaar',
           M.leef_grens[1]+' jaar en ouder'];
 for(const ep of['ehs','ehe'])for(let l=0;l<3;l++){
  const wd=300,ht=190,pl=44,pr=8,pt=22,pb=28;
  const px=v=>pl+X(v)*(wd-pl-pr), py=v=>pt+Y(v)*(ht-pt-pb);
  let s=`<div><p class="pnl">${nm[ep]} — ${lf[l]}</p><svg viewBox="0 0 ${wd} ${ht}" role="img">`;
  if(GRENS!==null) s+=`<rect x="${px(GRENS).toFixed(1)}" y="${pt}" width="${(wd-pr-px(GRENS)).toFixed(1)}" height="${ht-pt-pb}" fill="#c8c8c8" opacity=".3"/>`;
  [0.5,1,2,5,10,20,50].filter(v=>v>=ymin&&v<=ymax).forEach(v=>{
    s+=`<line x1="${pl}" x2="${wd-pr}" y1="${py(v).toFixed(1)}" y2="${py(v).toFixed(1)}" stroke="#eee"/>`;
    s+=`<text x="${pl-6}" y="${(py(v)+3.5).toFixed(1)}" font-size="10" fill="#6b6b6b" text-anchor="end">${nl(v,v<1?1:0)}</text>`;});
  for(let t=0;t<3;t++){const c=curve(ep,l,t);
   s+=`<path d="${c.map((p,k)=>`${k?'L':'M'}${px(W[k]).toFixed(1)},${py(p.hi).toFixed(1)}`).join('')}${c.slice().reverse().map((p,k)=>`L${px(W[c.length-1-k]).toFixed(1)},${py(p.lo).toFixed(1)}`).join('')}Z" fill="${KLH[t]}" opacity=".16"/>`;
   s+=`<path d="${c.map((p,k)=>`${k?'L':'M'}${px(W[k]).toFixed(1)},${py(p.y).toFixed(1)}`).join('')}" fill="none" stroke="${KLH[t]}" stroke-width="2" stroke-dasharray="${t===1?'6 3':t===2?'2 3':'none'}"/>`;}
  s+=`<line x1="${px(w).toFixed(1)}" x2="${px(w).toFixed(1)}" y1="${pt}" y2="${ht-pb}" stroke="#1a1a1a" stroke-width="1.4"/>`;
  [W0,(W0+W1)/2,W1].forEach(v=>s+=`<text x="${px(v).toFixed(1)}" y="${ht-9}" font-size="10" fill="#6b6b6b" text-anchor="middle">${nl(v,0)}</text>`);
  s+=`<text x="${pl}" y="${ht-9}" font-size="10" fill="#6b6b6b" opacity="0"></text>`;
  s+=`</svg></div>`; host.insertAdjacentHTML('beforeend',s);}
}

function toon(w){
 const {i,j,f}=ip(w), A=R[i], B=R[j];
 $('wv').textContent=nl(w,1);
 $('cond').textContent='≈ '+nl(lin(A.lucht,B.lucht,f),1)+' °C lucht · RV '+nl(M.rv,0)
   +' % · wind '+nl(M.wind,0)+' m/s · kleding '+nl(lin(A.clo,B.clo,f),2)+' clo';
 const bd=[0,1,2].map(k=>lin(A.band[k],B.band[k],f));
 ['g1','g2','g3'].forEach((id,k)=>{const e=$(id);e.style.width=bd[k]+'%';
   e.textContent=bd[k]>=9?nl(bd[k],0)+' %':'';});
 const piek=lin(A.piek,B.piek,f), kand=lin(A.kand,B.kand,f), kern=lin(A.kern,B.kern,f);
 $('staat').textContent=nl(bd[0],0)+' % van het veld blijft binnen de gevalideerde band. '
   +'Mediane piekkerntemperatuur '+nl(piek,2)+' °C.';
 $('staatnu').textContent = bd[0]>=50
   ? 'Het model staat hier op zijn stevigste grond. '+nl(kand,0)
     +' % van het veld raakt zijn cardiovasculaire reserve kwijt, '+nl(kern,0)+' % passeert 40,5 °C.'
   : 'Meer dan de helft van het veld ligt buiten de band waarin dit model gevalideerd is. '
     +'Gebruik de getallen hieronder om te rangschikken, niet om te tellen: bij deze WBGT '
     +'zijn de absolute hoogten extrapolatie.';
 // The cool end is not monotone: say so where it applies instead of leaving a
 // reader to think the model has a bug.
 const O=M.omkering, ob=$('omk');
 if(O && w<=O[1]){ ob.style.display='';
  ob.innerHTML='<b>Let op: hier daalt de belasting als het wármer wordt.</b> Tussen WBGT '
   +nl(O[0],0)+' en '+nl(O[1],1)+' geeft de kledingtabel bij koeler weer méér isolatie '
   +'('+nl(M.clo_bij[0][1],2)+' clo bij '+nl(M.clo_bij[0][0],0)+' tegen '
   +nl(M.clo_bij[1][1],2)+' bij '+nl(M.clo_bij[1][0],0)+'), en dat weegt zwaarder dan de '
   +'koelere lucht. Het is een bekende eigenschap van het model aan de koude kant, geen '
   +'storing — maar het betekent wel dat je in dit bereik de hoogten niet moet vergelijken.';
 } else ob.style.display='none';
 // rule: snap to the nearest computed level, never interpolated
 const N=dichtst(w), r=N.regel.stopkandidaat;
 const nm={leeftijd:'leeftijd',BMI:'BMI',tempo_min_per_km:'tempo'};
 if(!r){$('regel').textContent='Bij deze omstandigheden is er geen zinnige scheiding te maken.';
  $('regelnu').textContent='Of niemand of vrijwel iedereen raakt belast.';}
 else{
  const winst=r.raak-r.basis;
  const tekst=r.regel.map(x=>nm[x[0]]+(x[1]==='boven'?' vanaf ':' tot ')
    +nl(x[2],x[0]==='leeftijd'?0:2)+(x[0]==='tempo_min_per_km'?' min/km':x[0]==='leeftijd'?' jaar':'')).join(' én ');
  if(winst<0.08){
   $('regel').textContent='Geen bruikbare selectie meer — '+nl(100*r.basis,0)
     +' % van het veld is belast.';
   $('regelnu').textContent='De beste regel die het model vindt ('+tekst+') markeert lopers '
     +'die voor '+nl(100*r.raak,0)+' % belast zijn, tegen '+nl(100*r.basis,0)
     +' % voor een willekeurige loper. Dat is geen selectie meer. Bij deze WBGT heeft u '
     +'capaciteit nodig, geen doelgroep.';
  } else {
   $('regel').textContent=tekst.charAt(0).toUpperCase()+tekst.slice(1)+'.';
   $('regelnu').textContent='Dat markeert '+nl(100*r.gemarkeerd/r.n_toets,0)+' % van het veld; '
     +'daarvan is '+nl(100*r.raak,0)+' % belast, tegen '+nl(100*r.basis,0)
     +' % voor een willekeurige loper, en het vangt '+nl(100*r.gevangen,0)
     +' % van alle belaste lopers. Gezocht op de ene helft van het veld en gemeten op de andere. '
     +'Berekend bij WBGT '+nl(N.wbgt,0)+'; de regel wordt niet tussen niveaus geïnterpoleerd.';
  }}
 const p=N.profiel.stopkandidaat, tb=$('prof'); tb.innerHTML='';
 const rijen=[['leeftijd','leeftijd (jaar)',0,true],['BMI','BMI',1,false],
              ['tempo','tempo (min/km)',2,false],['man','aandeel mannen (%)',0,true]];
 for(const [k,lab,dec,flauw] of rijen){ if(!p[k])continue;
  const [a,b]=p[k], v=a-b;
  tb.insertAdjacentHTML('beforeend',`<tr class="${flauw?'flauw':''}"><td>${lab}</td>`
   +`<td>${nl(a,dec)}</td><td>${nl(b,dec)}</td>`
   +`<td>${v>0?'+':''}${nl(v,dec)}</td></tr>`);}
 tekenCurven(w);
}
$('t1').textContent=nl(M.tempo_grens[0],2); $('t2').textContent=nl(M.tempo_grens[1],2);
$('tk').innerHTML=[W0,(W0+W1)/2,W1].map(v=>`<span>${nl(v,0)}</span>`).join('');
$('sl').addEventListener('input',e=>toon(W0+(W1-W0)*e.target.value/1000));
$('voet').innerHTML='Gegenereerd uit de Thermopoulos-suite, commit <code>'+M.commit
 +'</code>, op '+M.gemaakt+'. Raster: '+R.length+' doorgerekende WBGT-niveaus, N='+M.n
 +' lopers per niveau, 16,0 km, start 14:00, eigen tempo. '
 +'Kalibratie: EHS intercept '+M.kal.ehs.intercept+' en versterking '+M.kal.ehs.gain
 +', EHE '+M.kal.ehe.intercept+' en '+M.kal.ehe.gain
 +' — gefit op acht Falmouth-edities. <b>De absolute hoogten dragen Falmouths incidentie '
 +'mee en zijn op geen ander evenement bevestigd</b> (README 36, 37, 39). Waar deze pagina '
 +'voor bedoeld is: rangschikken binnen een veld, niet tellen. Buiten het raster van WBGT '
 +nl(W0,0)+' tot '+nl(W1,0)+' rekent de pagina niet door. Na elke herkalibratie opnieuw te '
 +'maken met <code>generiek_raster_2026-12-29.py</code> en <code>bouw_interactief_2026-12-29.py</code>.';
toon(24);
</script></body></html>
"""
