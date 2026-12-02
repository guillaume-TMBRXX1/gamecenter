// Saison de 28 jours sur le site (S-4, S-5c ; README sections 139, 141) — test navigateur (Playwright + serveur réel).
//   node outils/site/test_saison28.js          (depuis « gamecenter_serveur (1) » ; Python + fastapi/uvicorn, Playwright)
// Une semaine de saison d'essai faite à partir de la dernière semaine du dépôt (ses 3 premiers créneaux = journées 1 à 3,
// un match en vedette), horloge au milieu de la journée 2. Vérifie : le calendrier rangé par journée (« Matchday 1… »),
// l'étiquette « ★ Featured » ; le bandeau de Live avec la prochaine vedette ; Standings : « Playoff picture » (8 têtes
// de série, tableau à 8 : 4 quarts, 2 demi-finales, la finale) et « Season futures » (cotes du serveur, un prix va au
// bulletin) ; S-6 : le bandeau du nouveau format (frise, article « New season », fermeture) ; téléphone 390 px sans
// défilement horizontal ; aucune erreur JS.
// Lancé par outils/site/tests_navigateur.sh (groupe site-2).
let chromium; try{ ({chromium}=require('playwright')); }catch(e){ ({chromium}=require('/opt/node-tools/node_modules/playwright')); }
const fs=require('fs'), path=require('path'), os=require('os'), {spawn}=require('child_process');
const ROOT=path.resolve(__dirname,'..','..'), WEEKS=path.join(ROOT,'data','weeks');
const EXE=process.env.CHROMIUM_PATH||(fs.existsSync('/opt/pw-browsers/chromium')?'/opt/pw-browsers/chromium':undefined);
let fail=0; const check=(c,msg)=>{ console.log((c?'  ✓ ':'  ✗ ')+msg); if(!c) fail++; };

const DERNIERE=fs.readdirSync(WEEKS).filter(w=>w.startsWith('week_')&&require('./semaines').avecFinale(WEEKS,w)).sort().pop();
const W=JSON.parse(fs.readFileSync(path.join(WEEKS,DERNIERE,'week.json'),'utf8'));
const vendredi=d=>{ const x=new Date(d+'T12:00:00Z'); x.setUTCDate(x.getUTCDate()-((x.getUTCDay()+2)%7)); return x.toISOString().slice(0,10); };
function semaineEssai(){
  const d=JSON.parse(JSON.stringify(W));
  const reg=d.schedule.filter(g=>g.phase==='regular'&&g.slot<=3);
  reg.forEach(g=>{ g.journee=g.slot; g.featured=false; });
  const vedette=reg.filter(g=>g.slot===2).sort((a,b)=>Date.parse(b.kickoff)-Date.parse(a.kickoff))[0];
  vedette.featured=true;
  d.schedule=reg; d.standings_by_slot=d.standings_by_slot.slice(0,3); d.futures=d.futures.slice(0,4);
  d.champion=d.runner_up=d.seeds=null;
  d.season={number:1,start:vendredi(d.week.start),week:1,days:[1,2,3,4,5,6,7]};
  d.season_results=[];
  return {d,vedette,reg};
}
const {d:DOC,vedette:VED,reg:REG}=semaineEssai();
const S2=REG.filter(g=>g.slot===2).sort((a,b)=>Date.parse(a.kickoff)-Date.parse(b.kickoff));
const T0=Date.parse(S2[0].kickoff)+60e3, DEMO=new Date(T0).toISOString();

async function server(port){
  const data=fs.mkdtempSync(path.join(os.tmpdir(),'gc-s28-'));
  process.on('exit',()=>{ try{ fs.rmSync(data,{recursive:true,force:true}); }catch(e){} });
  const dst=path.join(data,'weeks',DERNIERE); fs.mkdirSync(dst,{recursive:true});
  fs.symlinkSync(path.join(WEEKS,DERNIERE,'games'),path.join(dst,'games'));
  fs.writeFileSync(path.join(dst,'week.json'),JSON.stringify(DOC));
  const p=spawn('python3',['-m','uvicorn','serveur:app','--port',String(port)],{cwd:ROOT,
    env:Object.assign({},process.env,{GC_DATA:data,GC_TEST_HOOK:'1',GC_PUSH_LOOP:'0',GC_DEMO_AT:DEMO}),stdio:'ignore'});
  for(let i=0;i<240;i++){ try{ const r=await fetch(`http://localhost:${port}/api/time`); if(r.ok) return p; }catch(e){} await new Promise(r=>setTimeout(r,250)); }
  p.kill(); throw new Error('le serveur ne démarre pas');
}
const ouvrir=async(b,port,opts)=>{ const ctx=await b.newContext(Object.assign({viewport:{width:1440,height:1000}},opts||{}));
  await ctx.addInitScript(()=>{ try{ localStorage.setItem('gc-welcome-v1','1'); }catch(e){} });
  const p=await ctx.newPage(); p.errs=[]; p.on('pageerror',e=>p.errs.push(e.message));
  await p.goto(`http://localhost:${port}/`); await p.waitForFunction(()=>window.__gc&&window.__gc.season,null,{timeout:30000}); return p; };

(async()=>{
  const P1=8171;
  const srv=await server(P1), b=await chromium.launch({executablePath:EXE}), errs=[];
  try{
    const p=await ouvrir(b,P1);
    await p.waitForSelector('#s28Strip:not([hidden])',{timeout:20000}).catch(()=>{});
    const strip=await p.$eval('#s28Strip',e=>e.hidden?'':e.textContent.replace(/\s+/g,' ')).catch(()=>'');
    check(/★ Featured/.test(strip)&&strip.includes(W.teams[VED.home].name),`Live : la prochaine vedette dans le bandeau (« ${strip.slice(0,70)} »)`);

    // S-6 : le bandeau du nouveau format (semaine 1 de la saison 1), l'article « New season », la fermeture qui tient
    const intro=await p.$eval('#s28Intro',e=>getComputedStyle(e).display!=='none'?e.textContent.replace(/\s+/g,' '):'').catch(()=>'');
    check(/One season, 28 days/i.test(intro)&&/Season 1 is under way/.test(intro)&&/Grand Final on Sunday/.test(intro),`Live : le bandeau du nouveau format (« ${intro.slice(0,60)} »)`);
    check(await p.$$eval('#s28Intro .s28-cal .bar i',x=>x.length)===28,'la frise des 28 jours');
    const rd=await p.$('#s28IntroRead');
    if(rd){ await rd.click(); await p.waitForSelector('#viewNews .nw-v-cal',{timeout:20000}).catch(()=>{});
      const art=await p.$eval('#viewNews',e=>e.textContent.replace(/\s+/g,' ')).catch(()=>'');
      check(/Season 1 starts/.test(art)&&await p.$$eval('#viewNews .nw-v-cal .bar i',x=>x.length)===28,'« Read how it works » ouvre l\'article « New season » (frise)');
      await p.evaluate(()=>window.__gc.season.setView('live')); }
    else check(false,'« Read how it works » ouvre l\'article « New season » (frise)');
    await p.click('#s28IntroClose'); await p.waitForTimeout(200);
    check(await p.$eval('#s28Intro',e=>getComputedStyle(e).display)==='none','bandeau fermé');
    await p.reload(); await p.waitForFunction(()=>window.__gc&&window.__gc.season,null,{timeout:30000});
    check(await p.$eval('#s28Intro',e=>getComputedStyle(e).display)==='none','… et il ne revient pas (gc-s28-intro-v1)');

    await p.evaluate(()=>window.__gc.season.setView('schedule')); await p.waitForSelector('#viewSchedule .sch');
    const heads=await p.$$eval('#viewSchedule .sch-h',hs=>hs.map(h=>h.textContent.replace(/\s+/g,' ').trim()));
    check(['Matchday 1','Matchday 2','Matchday 3'].every(m=>heads.some(h=>h.startsWith(m))),`calendrier par journée (${heads.slice(0,3).join(' | ')})`);
    await p.evaluate(()=>document.querySelectorAll('details.sch-day').forEach(d=>d.open=true)); await p.waitForTimeout(200);
    check(await p.$$eval('#viewSchedule .sch-feat',x=>x.length)===1,'un match « ★ Featured »');
    check(await p.$$eval('#viewSchedule .sch-ph',x=>x.some(e=>/Division|Conference|Inter-conf/.test(e.textContent))),'étiquette Division / Conference / Inter-conf.');

    await p.evaluate(()=>window.__gc.season.setView('standings')); await p.waitForSelector('#viewStandings .st-po');
    check(await p.$$eval('#viewStandings .st-po .pp-r:not(.out)',x=>x.length)===8,'Playoff picture : 8 têtes de série');
    check(await p.$$eval('#viewStandings .st-po .bk-g',x=>x.length)===7,'tableau à 8 : 4 quarts, 2 demi-finales, la finale');
    await p.waitForSelector('#viewStandings .st-sfut .sfut',{timeout:20000});
    const odd=await p.$('#viewStandings .st-sfut button.odd:not([disabled])');
    check(!!odd,'Season futures : des cotes du serveur');
    if(odd){ const key=await odd.getAttribute('data-key'); await odd.click(); await p.waitForTimeout(300);
      check(await p.evaluate(k=>window.__gc.season.bets.slip().picks.some(x=>x.key===k),key),`un prix de saison va au bulletin (${key})`); }
    errs.push(...p.errs);

    const m=await ouvrir(b,P1,{viewport:{width:390,height:844},isMobile:true,hasTouch:true});
    await m.evaluate(()=>window.__gc.season.setView('standings')); await m.waitForSelector('#viewStandings .st-po'); await m.waitForTimeout(500);
    const sw=await m.evaluate(()=>document.documentElement.scrollWidth);
    check(sw<=390,`téléphone : pas de défilement horizontal (${sw} px pour 390)`);
    errs.push(...m.errs);
  }finally{ await b.close(); srv.kill(); }
  check(!errs.length,'aucune erreur JS'+(errs.length?' : '+errs.slice(0,3).join(' | '):''));
  console.log(fail?`${fail} échec(s)`:'OK'); process.exit(fail?1:0);
})().catch(e=>{ console.error(e); process.exit(1); });
