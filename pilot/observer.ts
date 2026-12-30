// Capture without altering any controls, screen content, timeouts or assertions.
import {test} from '@playwright/test';
import {appendFileSync, mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import { PlaywrightUI } from './station';
const out=process.env.GALE_RT_OUT!;
const log=(row:any)=>appendFileSync(join(out,'events.jsonl'),JSON.stringify(row)+'\n');
const pages=new Map<any,any>();
const open=PlaywrightUI.open;
let live=false;
test.beforeEach(async({},info)=>{live=info.title.includes('round trip both ways');});
PlaywrightUI.open=async function(browser,url){
  const ui=await open.call(PlaywrightUI,browser,url);
  if(!live)return ui;
  const page=ui.page, side=url===process.env.GALE_A_URL?'A':'B';
  mkdirSync(join(out,side),{recursive:true});
  const cdp=await page.context().newCDPSession(page);
  const info={cdp,side,i:0};
  pages.set(page,info);
  await page.evaluate(()=>{
    const w=window as any;w.__take=[];
    window.addEventListener('keydown',e=>{
      if(e.isTrusted)w.__take.push({ms:Date.now(),key:e.key,ctrl:e.ctrlKey,shift:e.shiftKey,alt:e.altKey,code:e.code});
    },true);
  });
  cdp.on('Page.screencastFrame',({data,sessionId,metadata})=>{
    void cdp.send('Page.screencastFrameAck',{sessionId}).catch(()=>{});
    const f=side+'/p'+String(++info.i).padStart(5,'0')+'.jpg';
    writeFileSync(join(out,f),Buffer.from(data,'base64'));
    log({kind:'film',side,ms:Math.round(metadata.timestamp!*1000),f});
  });
  await cdp.send('Page.startScreencast',{format:'jpeg',quality:99,everyNthFrame:1});
  return ui;
};
async function shot(page,action,value){
  const {side,cdp}=pages.get(page);
  const dom=await page.evaluate(()=>{
    const el=(id)=>document.querySelector('[data-testid="'+id+'"]');
    return {screen:el('screen-id')?.textContent,q:el('confirm')?.textContent,tab:el('view-pane')?.getAttribute('data-tab'),
      text:document.body.innerText, keys:(window as any).__take.splice(0)};
  });
  const ms=Date.now(),f=side+'/'+ms+'.png';
  const {data}=await cdp.send('Page.captureScreenshot',{format:'png',fromSurface:true});
  writeFileSync(join(out,f),Buffer.from(data,'base64'));
  log({kind:'snap',ms,side,f,action,value,...dom});
}
for(const name of ['key','type'] as const){
  const original=PlaywrightUI.prototype[name];
  PlaywrightUI.prototype[name]=async function(value:string){
    if(live && pages.has(this.page)){
      await shot(this.page,name,value);
      log({kind:'action',side:pages.get(this.page).side,ms:Date.now(),action:name,value});
    }
    return original.call(this,value);
  };
}
test.afterEach(async()=>{
  if(!live)return;
  for(const [page,info] of pages){
    if(!page.isClosed()){
      await shot(page,'end','');
      await info.cdp.send('Page.stopScreencast');
    }
  }
  pages.clear();
});
