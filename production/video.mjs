import {createCanvas,loadImage} from '@napi-rs/canvas'
import fs from 'node:fs'
import {join} from 'node:path'
import {once} from 'node:events'
const [out,mode='full']=process.argv.slice(2)
const edit=JSON.parse(fs.readFileSync(join(out,'edit.json')))
const take=join(out,'../../takes',edit.take||'')
const track=fs.readFileSync(join(out,'link.wav'))
const samples=new Int16Array(track.buffer,track.byteOffset+44,(track.length-44)/2)
const call=edit.calls
const cv=createCanvas(1920,1080),g=cv.getContext('2d')
g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high'
const bg='#10181c', light='#f4f5f0', mute='#a6b8bd', dim='#789198', line='#33454b', sub='#172429'
const accent={A:'#66E2C2',B:'#FFB95B',AB:'#e7eeed'}
const mono='"DejaVu Sans Mono"',sans='"Open Sans"'
const clip=(v,lo=0,hi=1)=>Math.min(hi,Math.max(v,lo))
const rect=(x,y,w,h,color,r=0)=>{
  g.fillStyle=color
  if(!r){g.fillRect(x,y,w,h);return}
  g.beginPath();g.roundRect(x,y,w,h,r);g.fill()
}
function font(s,weight=600,f=sans){g.font=weight+' '+s+'px '+f}
function txt(t,x,y,s=24,col=light,weight=600,f=sans,align='left'){
  font(s,weight,f);g.textAlign=align;g.textBaseline='middle';g.fillStyle=col
  let w=g.measureText(t).width
  const left=align==='left'?x:align==='right'?x-w:x-w/2
  if(left<0 || left+w>1920)throw Error('Text outside: '+t)
  g.fillText(t,x,y)
}
function paragraph(t,x,y,width,size,lead,color=light,weight=500,f=sans){
  font(size,weight,f)
  let l=''
  for(const w of t.split(' ')){
    if(g.measureText(l+' '+w).width>width && l){
      txt(l,x,y,size,color,weight,f);y+=lead;l=''
    }
    l+=l?' '+w:w
  }
  if(l)txt(l,x,y,size,color,weight,f)
  return y
}
const cache=new Map()
async function image(f){
  if(!cache.has(f)){
    if(cache.size>9)cache.delete(cache.keys().next().value)
    cache.set(f,await loadImage(join(take,f)))
  }
  return cache.get(f)
}
async function shot(file,x,y,w){
  const h=w*9/16
  rect(x-2,y-2,w+4,h+4,line)
  g.drawImage(await image(file),x,y,w,h)
}
function mast(c) {
  rect(0,0,1920,1080,bg)
  let bars=[14,24,46,22,34,15]
  for (let i=0;i<bars.length;i++)rect(48+9*i,48-bars[i]/2,5,bars[i],i<3?accent.A:accent.B,2)
  txt('mARScom',114,48,40,light,800)
  rect(345,26,2,45,line)
  txt('T6  /  SOFTWARE TEST',373,50,22,mute,700,mono)
  txt(c.title,1143,47,39,light,700,sans,'center')
  txt(String(c.num).padStart(2,'0')+' / '+String(edit.shots.length).padStart(2,'0'),1872,50,26,mute,700,mono,'right')
  rect(48,93,1824,2,line)
}
function name(k,x,y,small=false,kind=''){
  const co=accent[k]
  rect(x,y-14,6,28,co)
  txt('STATION '+k,x+19,y,small?20:24,co,700,mono)
  txt(call[k],x+(small?144:174),y,small?20:24,light,500,mono)
  if(kind)txt(kind,x+896,y,21,kind==='TRANSMIT'?light:co,700,mono,'right')
}
function sample(i,k){return samples[2*i+(k==='A'?0:1)]/32768||0}
function scope(rx,ix){
  const center=ix*1600+800,co=accent[rx]
  const x=794,w=1076,y=854
  for(let j=0;j<=4;j++)rect(x,y-84+j*42,w,1,j===2?'#62747a':line)
  for(let j=0;j<=10;j++)rect(x+j*w/10,y-84,1,168,line)
  // Exactly 20 ms of 48 kHz samples with no interpolation.
  g.lineWidth=2.6;g.strokeStyle=co;g.beginPath()
  for(let j=0;j<960;j++){
    const v=sample(center-480+j,rx)
    const yy=y-154*v
    if(!j)g.moveTo(x,yy);else g.lineTo(x+w*j/959,yy)
  }
  g.stroke()
  txt('RECEIVE WAVEFORM',x,730,21,mute,700,mono)
  txt('20 ms    /    48 kHz',1872,730,21,mute,500,mono,'right')
}
const z=n=>String(n).padStart(2,'0')
const time=sec=>z(Math.floor(sec/60))+':'+z(Math.floor(sec)%60)
function footer(c,i){
  rect(48,1000,1824,4,line)
  rect(48,1000,1824*i/(edit.frames-1),4,accent.A)
  txt('CHAPTER '+z(edit.index)+' / 22',48,1041,22,accent.A,700,mono)
  txt('/',281,1041,22,dim,500,mono)
  txt(edit.title.toUpperCase(),328,1041,22,mute,600,mono)
  txt(time(i/30)+' / '+time(Math.ceil(edit.frames/30)),1872,1041,22,light,500,mono,'right')
}
function card(c){
  txt(c.tag,48,154,23,accent.A,700,mono)
  txt('TEST RESULTS     /     NO LINK AUDIO',1872,154,22,mute,500,mono,'right')
  for(const [n,[a,b]] of c.rows.entries()){
    const y=211+210*n
    rect(48,y,1824,2,line)
    txt(z(n+1),48,y+100,29,dim,700,mono)
    txt(a,148,y+98,34,light,700)
    font(32,500)
    const rows=g.measureText(b).width>974
    const bottom=paragraph(b,691,y+(rows?77:99),974,32,46,'#deebe9',500)
    if(bottom>y+175)throw Error('long row '+b)
    const result=c.results?.[n]||'PASS'
    rect(1724,y+76,146,52,result==='PASS'?'#163b35':'#402e19',7)
    txt(result,1797,y+102,result.length>5?21:26,result==='PASS'?accent.A:accent.B,700,mono,'center')
  }
  rect(48,841,1824,2,line)
  txt(c.ref,48,916,25,mute,500,mono)
}
async function single(c,t){
  const k=c.side,l=k==='A'?'B':'A',co=accent[k]
  const x=1524
  name(k,48,134)
  txt(c.tag,1488,134,21,mute,700,mono,'right')
  await shot(c.files[k],48,166,1440)
  if(c.files[l]){
    name(l,x,135,true)
    await shot(c.files[l],x,166,336)
  }else{
    txt('LOCAL CHECK',x,144,22,co,700,mono)
    paragraph(edit.index===16?'The receiver listens to its own transmission.':'Only this kiosk is active in the recording.',x,216,342,26,37,mute)
  }
  rect(x,402,348,2,line)
  txt(c.keys.length?'KEYS   /   '+k:'STATION CHECK',x,451,21,co,700,mono)
  if(!c.keys.length){
    paragraph('No operator input',x,533,336,26,38,mute,500)
  }else{
    let u=0,v=0
    const n=c.keys.length
    for(const [i,key] of c.keys.entries()){
      const s=n>4?22:n>=3?25:30,h=n>4?48:62
      font(s,700,mono)
      let w=Math.max(65,Math.ceil(g.measureText(key).width+34))
      if(w>342){
        if(u){u=0;v+=h+15}
        const lines=key.match(/.{1,19}/gu)||[]
        for(const a of lines.slice(0,3)){
          txt(a,x,526+v,26,light,700,mono);v+=38
        }
        continue
      }
      if(u+w>348){u=0;v+=h+16}
      if(v+h>207)throw Error('Keys overflow '+c.num+' '+c.keys)
      rect(x+u,502+v+5,w,h,'#080e10',8)
      rect(x+u,502+v,w,h,t<.5?co:'#dfebe9',8)
      txt(key,x+u+w/2,502+v+h/2,s,bg,700,mono,'center')
      u+=w+10
    }
  }
  rect(x,716,348,2,line)
  const bot=paragraph(c.desc,x,762,348,25,35,light,500)
  if(bot>966)throw Error('Note overflow '+c.num+' '+c.desc)
}
// Source and receiver audio stay at their own full lengths, with waveform time measured in samples.
function speechScope(c,frame){
  const x=794,y=859,w=1076,height=164
  const co=accent[c.stage===1?c.tx:c.receiver]
  const offset=c.first*1600+c.offset
  const rel=clip(((frame-c.first+.5)*1600-c.offset)/c.samples)
  txt('“Software test. Station check.”',x,730,29,light,600,sans)
  txt('8 kHz   /   '+(c.samples/48000).toFixed(2)+' s',1872,731,21,mute,500,mono,'right')
  for(let r=0;r<=4;r++)rect(x,y-height/2+height*r/4,w,1,r===2?'#61767b':line)
  for(let j=0;j<=10;j++)rect(x+w*j/10,y-height/2,1,height,line)
  for(let j=0;j<w;j+=3){
    const a=offset+Math.floor(c.samples*j/w),b=offset+Math.floor(c.samples*(j+3)/w)
    let hi=0,lo=0
    for(let tick=a;tick<Math.min(offset+c.samples,b);tick++){
      const f=sample(tick,'A');hi=Math.max(hi,f);lo=Math.min(lo,f)
    }
    rect(x+j,y-hi*83,2,Math.max(1,(hi-lo)*83),j/w<=rel?co:'#688389',1)
  }
  if(rel>0 && rel<1){
    rect(x+rel*w-1,y-height/2-4,3,height+8,light)
    rect(x+rel*w-4,y-height/2-6,9,6,light,2)
  }
}
function audioPanel(c,i){
  const {tx,receiver,stage}=c
  const co=accent[stage===1?tx:receiver]
  let label=['','SOURCE WAV','1200S   /   SIMULATED AIR','CODEC2 700C'][stage]
  txt('STAGE '+z(stage)+' / 03    ·    '+label,48,735,22,co,700,mono)
  txt('Station '+tx+'  →  Station '+receiver,48,809,46,light,700)
  rect(48,868,9,45,co)
  const direction=receiver==='A'?'LEFT':'RIGHT'
  const channel=['','SOURCE  '+call[tx],direction+' AUDIO   /   RX  '+call[receiver],'PLAYBACK  '+call[receiver]][stage]
  txt(channel,78,891,25,co,700,mono)
  if(stage===2) scope(receiver,i)
  else speechScope(c,i)
}
async function dual(c,j,i){
  const rx=c.rx
  const fsnap=rx?c.film.findLast(r=>r[0]<=j)[1]:c.files
  for(const k of ['A','B']){
    const x=k==='A'?48:976
    if(fsnap[k]){
      const role=c.stage===1?(k===c.tx?'SOURCE':''):rx?(k===rx?'RECEIVE':'TRANSMIT'):c.stage===3?(k===c.receiver?'PLAYBACK':''):''
      name(k,x,138,false,role)
      await shot(fsnap[k],x,171,896)
    }else{
      txt('SOFTWARE STAND',x,140,21,mute,700,mono)
      rect(x,171,896,504,sub)
      txt(edit.index===16?'Self-receive test':'Single kiosk view',x+50,282,43,light,700)
      paragraph(edit.index===16?'Station A loops its own modem audio back into its receiver and checks the result in the receive log.':'This step was recorded from one active station page.',x+50,395,733,32,48,mute)
    }
  }
  if(c.stage){ audioPanel(c,i); return }
  if(!rx){
    const live=Object.keys(edit.channels).some(k=>edit.channels[k].bursts.length>0)
    txt(c.closing?'STATION READBACK':'SOFTWARE TEST   /   '+z(edit.index),48,751,22,accent.A,700,mono)
    paragraph(c.desc,48,817,1050,33,47,light,600)
    rect(1135,736,2,195,line)
    txt(live?(edit.index===13?'MODEM AUDIO   /   RTP':'STEREO AUDIO   /   RTP'):'LOCAL STATIONS',1185,755,22,mute,700,mono)
    if(live){
      for(const [j,k] of ['A','B'].entries()){
        let y=825+72*j
        rect(1185,y-22,106,44,accent[k],6)
        txt(j?'RIGHT':'LEFT',1238,y,22,bg,700,mono,'center')
        txt('Station '+k+' receives',1320,y,29,light,600)
      }
    }else paragraph('No modem transmission during this check.',1185,836,635,31,42,light,500)
  }else{
    let level=0
    for(let j=0;j<1600;j++)level=Math.max(level,Math.abs(sample(i*1600+j,rx)))
    txt(c.early?'CONTROLLER AUDIO   /   KIOSK REFERENCE':'RTP   /   SIMULATED AIR',48,735,22,mute,700,mono)
    txt(edit.index===16?'Station A  →  local RX':'Station '+(rx==='A'?'B':'A')+'  →  Station '+rx,48,809,46,light,700)
    rect(48,868,9,45,level>.005?accent[rx]:dim)
    txt(rx==='A'?'LEFT AUDIO':'RIGHT AUDIO',78,891,25,accent[rx],700,mono)
    txt('RX  '+call[rx],322,891,25,light,500,mono)
    scope(rx,i)
  }
}
for(const c of edit.shots){
  // Voice and modem waveforms in Chapter 13 move at 30 fps. Kiosk screens hold for five frames.
  const step=c.stage?1:5
  const proof=edit.index===13?Math.floor(c.frames*.55):5*Math.floor(c.frames/5*.55)
  for(let j=mode==='proof'?proof:0;j<c.frames;j+=step){
    if(mode==='proof' && j!==proof)break
    const i=c.first+j
    mast(c)
    if(c.kind==='card')card(c)
    else if(c.kind==='screen')await single(c,j/30)
    else await dual(c,Math.floor(j/5),i)
    footer(c,i)
    if(mode==='proof')fs.writeFileSync(join(out,'proof',z(c.num)+'.jpg'),cv.toBuffer('image/jpeg',93))
    else {
      const buf=cv.data()
      for(let repeat=0;repeat<(edit.index===13?step:1);repeat++){
        if(!process.stdout.write(buf))await once(process.stdout,'drain')
      }
    }
  }
}
