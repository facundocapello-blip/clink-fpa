const { chromium, webkit } = require(process.env.CLINK_PLAYWRIGHT || 'playwright');
const fs = require('node:fs');
const url=process.argv[2] || 'https://facundocapello-blip.github.io/clink-fpa/';
const outputPath=process.argv[3] || 'captura.json';
const edge=process.env.CLINK_BROWSER_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
(async()=>{
 const browser=await (process.argv.includes('--webkit')?webkit.launch():chromium.launch({executablePath:edge}));
 const ctx=await browser.newContext({viewport:{width:1280,height:850}});
 const page=await ctx.newPage(), errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('console',e=>{if(e.type()==='error') errors.push(e.text());});
 page.on('requestfailed',req=>errors.push(req.url()+': '+req.failure().errorText));
 const open=p=>p.goto(url,{waitUntil:'domcontentloaded',timeout:20000});
 const click=(sel,p=page)=>p.locator(sel).click({timeout:10000});
 const fill=async(sel,v,p=page)=>{await p.locator(sel).fill(String(v)); await p.locator(sel).press('Tab'); await p.evaluate(()=>new Promise(requestAnimationFrame));};
 const text=(s,p=page)=>p.locator(s).textContent();
 const shown=(s,p=page)=>p.locator(s).isVisible();
 const attrs=(s,p=page)=>p.locator(s).evaluateAll(els=>els.map(e=>({disabled:e.disabled,value:e.value,min:e.min,max:e.max})));
 const chart=()=>page.locator('.chart-body svg').evaluateAll(s=>s.map(x=>({rect:x.querySelectorAll('rect').length,text:x.textContent})));
 const matrix=(p=page)=>p.locator('#matrix-container tr').evaluateAll(r=>r.map(x=>[...x.cells].map(y=>y.textContent)));
 const sc=(v,p=page)=>click('[data-scenario='+v+']',p);
 const fx=(v,p=page)=>click('[data-fxmode='+v+']',p);
 const insp=(v,p=page)=>click('[data-insp-c='+v+']',p);
 const pnl=(p=page)=>p.locator('#pnl-tbody tr').evaluateAll(trs=>trs.map(tr=>[...tr.cells].map(td=>td.textContent.trim())));
 const macro=(p=page)=>p.locator('#macroTableBody tr').evaluateAll(trs=>trs.map(tr=>[...tr.cells].map(td=>td.textContent.trim())));
 async function csv(){
   const [d]=await Promise.all([page.waitForEvent('download'),click('#btnExportCsv')]);
   return fs.readFileSync(await d.path(),'utf8');
 }
 const res=await open(page);
 const output={http:res.status(), cases:{},checks:{}};
 const save=()=>fs.writeFileSync(outputPath,JSON.stringify(output,null,2),'utf8');
 await click('[data-dtab=pnl]');
 for(const mode of ['official','parallel']){
   await fx(mode);
   for(const s of ['base','hiper_lag','fx_shock','stress']){
     await sc(s);
     if(mode==='parallel') await fx(mode);
     output.cases[mode+'_'+s]={csv:await csv(),pnl:await pnl(),macro:await macro(),reconcile:await text('#reconcilePill'),recpamAR:await text('#insp-readout-recpam')};
     await insp('VE');
     output.cases[mode+'_'+s].recpamVE=await text('#insp-readout-recpam');
     await insp('AR');
   }
 }
 save();
 await sc('base'); await fx('official'); await click('[data-dtab=analisis]');
 output.checks.charts={base:await chart(), centerByCountry:{}};
 for(const c of ['AR','CL','PE','EC','PA','CO','MX','VE']){
    await click('[data-sens='+c+']');
    output.checks.charts.centerByCountry[c]=await matrix();
 }
 await click('[data-sens=AR]');
 await click('#matrix-container tbody tr:nth-child(4) td:nth-child(5)');
 output.checks.cellClick={custom:await shown('#customScenarioBadge'),inputs:await attrs('#iinp-infl,#iinp-deval'),center:(await matrix())[3][3]};
 const isolation=[];
 for(const c of ['EC','PA']){
   await sc('base'); await insp(c);
   const disabled=await attrs('#iinp-deval,#irng-deval,#iinp-baseFx');
   const baseline=await csv();
   await page.locator('#iinp-deval').evaluate(e=>{e.value='17';e.dispatchEvent(new Event('change',{bubbles:true}));});
   await page.evaluate(()=>new Promise(requestAnimationFrame));
   isolation.push({c,disabled,pnlUnchanged:(await csv())===baseline,row:(await macro()).find(r=>r[0].startsWith(c))});
 }
 output.checks.dollars=isolation;
 await sc('base'); await insp('AR');
 if(await page.locator('#iinp-growth').count()){
   await fill('#iinp-growth',10);
   output.checks.growth={csv:await csv(),custom:await shown('#customScenarioBadge')};
 }
 await sc('base'); await insp('AR'); await fill('#iinp-monPos',-8);
 output.checks.monetaryLiability={csv:await csv(),readout:await text('#insp-readout-recpam')};
 await sc('base'); await insp('AR');
 await sc('base'); await insp('EC'); await fill('#iinp-infl',-1); await fill('#iinp-pass',95.5);
 output.checks.deflation={matrix:await matrix(),net:await text('#insp-readout-net'),csv:await csv()};
 await insp('AR'); await sc('base');
 await page.locator('#irng-infl').focus(); await page.keyboard.press('ArrowRight');
 await page.evaluate(()=>new Promise(requestAnimationFrame));
 output.checks.slider={custom:await shown('#customScenarioBadge'),inp:await attrs('#iinp-infl'),readout:await text('#insp-readout-ebitda')};
 await fill('#iinp-infl',140); await fill('#iinp-deval',140);
 output.checks.maxAR={csv:await csv(),macro:(await macro())[0]};
 await insp('VE'); await fill('#iinp-infl',200); await fill('#iinp-deval',200);
 output.checks.maxVE={csv:await csv(),macro:(await macro()).at(-1)};
 await insp('AR'); await sc('base'); await fill('#iinp-deval',-100);
 output.checks.invalidDeval={csv:await csv(),macro:(await macro())[0],inputs:await attrs('#iinp-deval,#irng-deval'),toast:await text('#toast')};
 await sc('base'); await fill('#iinp-infl',-100);
 output.checks.invalidInfl={csv:await csv(),macro:(await macro())[0],inputs:await attrs('#iinp-infl,#irng-infl')};
 await sc('base');
 await fill('#iinp-baseFx',1500);
 output.checks.openFx={csv:await csv(),macro:(await macro())[0],custom:await shown('#customScenarioBadge')};
 await click('#btnOpenScale');
 output.checks.scale={presetTotals:{},disabled:await attrs('[data-sc=EC-fx],[data-sc=PA-fx]')};
 for(const s of ['demo','mid','corp']){
   await click('[data-scalepreset='+s+']');
   output.checks.scale.presetTotals[s]=await page.locator('[data-sc$="-rev"]').evaluateAll(els=>els.reduce((a,e)=>a+Number(e.value),0));
 }
 await click('[data-scalepreset=demo]');
 await page.locator('[data-sc=AR-rev]').fill('');
 await page.locator('[data-sc=CL-rev]').fill('-1');
 await click('#btnApplyScale');
 output.checks.scale.invalid={open:await shown('#scaleModal'),toast:await text('#toast'),stored:await page.evaluate(()=>JSON.parse(localStorage.getItem('clink_fpa_scale_v4')))};
 if(await shown('#scaleModal')) await click('#btnCancelScale');
 await click('#btnOpenScale');
 await click('[data-scalepreset=demo]');
 await page.locator('[data-sc=AR-rev]').fill('14.501');
 await page.locator('[data-sc=AR-tax]').fill('0');
 await click('#btnApplyScale');
 await page.reload({waitUntil:'domcontentloaded'});
 await click('#btnOpenScale');
 output.checks.scale.precisionAfterReload=await attrs('[data-sc=AR-rev],[data-sc=AR-tax]');
 await click('#btnCancelScale');
 await click('[data-dtab=pnl]');
 await click('[data-exp=rev]');
 await click('[data-exp=cogs]');
 await click('[data-exp=opex]');
 output.checks.expanded=await pnl();
 await click('[data-curr=LOCAL]');
 output.checks.local={head:await text('#pnl-thead-row'),rows:await pnl()};
 await click('[data-curr=USD]');
 await fill('[data-adj=AR]',-10000);
 output.checks.loss={csv:await csv()};
 await sc('base');
 output.checks.afterBase={csv:await csv(),custom:await shown('#customScenarioBadge')};
 await click('#btnReset');
 await click('[data-region=usd]');
 output.checks.region={macro:await macro(),csv:await csv()};
 await click('[data-toggle-c=PA]');
 output.checks.oneCountry={macro:await macro(),csv:await csv()};
 await click('[data-region=all]');
 await click('[data-dtab=memo]');
 for(const tone of ['ceo','mgr','wa']) await click('[data-tone='+tone+']');
 output.checks.memo=await page.locator('#sec-memo').innerText();
 const dims=(p,selectors)=>p.evaluate(ss=>Object.fromEntries(ss.map(s=>{const e=document.querySelector(s);return [s,e?{width:e.clientWidth,scroll:e.scrollWidth,top:e.getBoundingClientRect().top}:null];})),selectors);
 const widths=['html','body','.macro-table-wrap','.pnl-wrap','.chart-body','.matrix-wrap'];
 output.checks.desktop={};
 for(const w of [1920,1366,1280,1024,910]){
   await page.setViewportSize({width:w,height:850});
   const macroDimensions=await dims(page,widths);
   await click('[data-dtab=pnl]');
   const pnlDimensions=await dims(page,widths);
   await click('[data-dtab=analisis]');
   output.checks.desktop[w]={macro:macroDimensions,pnl:pnlDimensions,analysis:await dims(page,widths)};
 }
 await page.setViewportSize({width:901,height:850});
 await page.evaluate(()=>new Promise(requestAnimationFrame));
 const compact=await shown('.mobile-bottom-nav');
 await click(compact ? '[data-mtab=pnl]' : '[data-dtab=pnl]');
 output.checks.breakpoint={
   compact,
   width:(await dims(page,['.pnl-wrap']))['.pnl-wrap'],
   columns:await page.locator('#pnl-thead-row th').count()
 };
 output.checks.mobile={};
 for(const width of [430,390,320]){
   const phone=await browser.newPage({viewport:{width,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2});
   phone.on('pageerror',e=>errors.push('mobile '+width+': '+e.message));
   await open(phone);
   const d={cards:await phone.locator('#macroCardsMobile [data-mcard-sel]').count(),tableVisible:await shown('.macro-table-wrap',phone)};
   await click('[data-mcard-sel=CL]',phone);
   await phone.evaluate(()=>window.scrollTo(0,600));
   d.sticky=await phone.locator('.mobile-kpi-bar').evaluate(e=>({top:e.getBoundingClientRect().top,position:getComputedStyle(e).position}));
   await sc('stress',phone);
   await click('[data-mtab=pnl]',phone); await click('[data-mpnl=CL]',phone);
   d.pnl={head:await text('#pnl-thead-row',phone),pnl:await pnl(phone),dims:await dims(phone,widths)};
   await click('[data-mtab=analisis]',phone); d.analysis=await dims(phone,widths);
   await click('#btnOpenScale',phone);
   d.scale={shown:await shown('#scaleModalCards',phone), count:await phone.locator('#scaleModalCards input').count()};
   await phone.locator('[data-msc=CL-rev]').fill('13.25');
   await click('#btnApplyScale',phone);
   await click('[data-mtab=memo]',phone);
   d.memo=await shown('#sec-memo',phone);
   output.checks.mobile[width]=d;
   await phone.close();
 }
 if(process.argv.includes('--integral')){
   await page.setViewportSize({width:1280,height:850});
   await click('#btnOpenScale');
   await click('[data-scalepreset=demo]');
   await click('#btnApplyScale');
   await click('#btnReset');
   const countries=['AR','CL','PE','EC','PA','CO','MX','VE'];
   const scenarios=['base','hiper_lag','fx_shock','stress'];
   const modes=['official','parallel'];
   const scopes={
     hiperinflacion:['AR','VE'], flotantes:['CL','PE','CO','MX'],
     dolarizados:['EC','PA'], entidad:['VE']
   };
   output.integral={matrices:{}, scopes:{}, localCurrency:{}};
   for(const mode of modes){
     for(const scenario of scenarios){
       await sc(scenario);
       await fx(mode);
       await click('[data-dtab=analisis]');
       const byCountry={};
       for(const country of countries){
         await click('[data-sens='+country+']');
         byCountry[country]={
           cells:await page.locator('#matrix-container .sens-cell').evaluateAll(cells=>
             cells.map(cell=>[cell.dataset.sinf,cell.dataset.scol,cell.textContent.trim()])),
           headers: (await matrix())[0].slice(1)
         };
       }
       const key=mode+'_'+scenario;
       output.integral.matrices[key]=byCountry;
       await click('[data-dtab=pnl]');
       await click('[data-curr=LOCAL]');
       output.integral.localCurrency[key]=await pnl();
     }
   }
   for(const [scope,included] of Object.entries(scopes)){
     await click('[data-region=all]');
     for(const country of countries.filter(country=>!included.includes(country))){
       await click('[data-toggle-c='+country+']');
     }
     for(const mode of modes){
       for(const scenario of scenarios){
         await sc(scenario);
         await fx(mode);
         output.integral.scopes[[scope,mode,scenario].join(':')]={
           csv:await csv(), reconcile:await text('#reconcilePill')
         };
       }
     }
   }
   await click('[data-region=all]');
   await sc('stress');
   await fx('parallel');
   await click('[data-dtab=pnl]');
   await click('[data-curr=LOCAL]');
   await page.setViewportSize({width:910,height:850});
   output.integral.localCompact=(await dims(page,['.pnl-wrap']))['.pnl-wrap'];
   await page.setViewportSize({width:1280,height:850});
   await sc('base');
   await click('[data-dtab=analisis]');
   await click('[data-sens=AR]');
   const shock=page.locator('#matrix-container .sens-cell button').nth(19);
   await shock.press('Enter');
   output.integral.keyboard={
     inputs:(await attrs('#iinp-infl,#iinp-deval')).map(input=>input.value),
     focusOnCenter:await page.locator('#matrix-container .active-cell button').evaluate(button=>document.activeElement===button)
   };
 }
 if(process.env.CLINK_SCREENS){
   await page.setViewportSize({width:1280,height:950});
   await click('[data-dtab=pnl]');
   await page.locator('#sec-pnl').screenshot({path:process.env.CLINK_SCREENS+'/pnl-desktop.png'});
   const phone=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
   await open(phone);
   await click('[data-mtab=pnl]',phone); await click('[data-mpnl=AR]',phone);
   await phone.locator('#sec-pnl').screenshot({path:process.env.CLINK_SCREENS+'/pnl-mobile.png'});
   await phone.close();
 }
 output.errors=errors;
 save();
 console.log(JSON.stringify({http:output.http,scenarios:Object.keys(output.cases),checks:Object.keys(output.checks),errors},null,2));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1);});
