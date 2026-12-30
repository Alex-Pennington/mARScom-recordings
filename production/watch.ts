// An extra listener on the test's own Playwright pages. No changes to the app or assertions.

import {writeFileSync,appendFileSync} from 'node:fs';
const root=process.env.TAKE_DIR;
const seen=new WeakSet()
export function observe(){}
export function observeBrowser(browser){
 if(!root||seen.has(browser))return;
 seen.add(browser)
 const create=browser.newContext.bind(browser)
 browser.newContext=async(...args)=>{
  const ctx=await create(...args)
  await ctx.addInitScript(()=>{
    const report=(key:string)=>console.info('T1KEY:'+JSON.stringify({ms:Date.now(),url:location.href,key,screen:document.querySelector('[data-testid=screen-id]')?.textContent}));
    window.addEventListener('keydown', e=>{if(e.isTrusted&&!['Control','Shift','Meta','Alt'].includes(e.key))report((e.ctrlKey?'Ctrl+':'')+(e.altKey?'Alt+':'')+(e.shiftKey&&e.key.length>1?'Shift+':'')+e.key)},true);
    window.addEventListener('click', e=>{if(e.isTrusted)report('Click '+(e.target as HTMLElement).getAttribute('data-testid'))},true)
  })
  ctx.on('page',async page=>{
    let n=0;const id=Date.now()+'-'+Math.random().toString(36).slice(2,8)
    function send(o){appendFileSync(root+'/events',JSON.stringify({...o,id,source:'pw'})+'\n')}
    page.on('console',m=>{if(m.text().startsWith('T1KEY:'))send(JSON.parse(m.text().slice(6)))})
    try{
     await page.waitForURL(/^http:\/\/127\.0\.0\.1:/, {waitUntil:'commit',timeout:8000});
     const c=await ctx.newCDPSession(page);
     c.on('Page.screencastFrame',({sessionId,data,metadata})=>{
       c.send('Page.screencastFrameAck',{sessionId}).catch(()=>{});
       if(!page.url().includes('127.0.0.1'))return;
       const f='frames/'+id+'-'+(++n)+'.jpg';
       writeFileSync(root+'/'+f,Buffer.from(data,'base64'))
       send({ms:Math.round(1000*metadata.timestamp),url:page.url(),f})
     });
     for(let tries=0;tries<4;tries++){
       try{await c.send('Page.startScreencast',{format:'jpeg',quality:96,everyNthFrame:1});break;}
       catch(error){if(tries===3)throw error;await new Promise(resolve=>setTimeout(resolve,40));}
     }
    }catch(e){send({error:String(e),ms:Date.now()})}
  });
  return ctx
 }
}
