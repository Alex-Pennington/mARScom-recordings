import {createCanvas,loadImage} from '@napi-rs/canvas'
import fs from 'node:fs'
import {join} from 'node:path'
import {once} from 'node:events'
const [take,out,mode='full']=process.argv.slice(2)
const edit=JSON.parse(fs.readFileSync(join(out,'edit.json')))
const events=fs.readFileSync(join(take,'events.jsonl'),'utf8').trim().split('\n').map(s=>JSON.parse(s))
const snaps=events.filter(e=>e.kind==='snap')
const films=events.filter(e=>e.kind==='film').sort((a,b)=>a.ms-b.ms)
const track=fs.readFileSync(join(out,'T1-link.wav'))
const samples=new Int16Array(track.buffer,track.byteOffset+44,(track.length-44)/2)
const cv=createCanvas(1920,1080),g=cv.getContext('2d')
g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high'
const bg='#10181c', light='#f4f5f0', mute='#a6b8bd', dim='#789198', line='#33454b', sub='#172429'
const accent={A:'#66E2C2',B:'#FFB95B',AB:'#e7eeed'}
const call={A:'QQ9AAA1',B:'QQ9BBB2'}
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
const time=sec=>'00:'+String(Math.floor(sec)).padStart(2,'0')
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
  txt('T1  /  SOFTWARE TEST',373,50,22,mute,700,mono)
  txt(c.title,1103,47,41,light,700,sans,'center')
  txt(String(c.num).padStart(2,'0')+' / 20',1872,50,26,mute,700,mono,'right')
  rect(48,93,1824,2,line)
}
function name(k,x,y,small=false,kind=''){
  const co=accent[k]
  rect(x,y-14,6,28,co)
  txt('STATION '+k,x+19,y,small?20:24,co,700,mono)
  txt(call[k],x+(small?144:174),y,small?20:24,light,500,mono)
  if(kind)txt(kind,x+896,y,21,kind==='TRANSMIT'?light:co,700,mono,'right')
}
const groups=[['START',1],['COMPOSE',2],['SEND',6],['RECEIVE',10],['RECEIPT',15],['VERIFY',19]]
function footer(c,i){
  let progress=i/(edit.frames-1)
  rect(48,1000,1824,4,line)
  rect(48,1000,1824*progress,4,accent.A)
  for(let j=0;j<groups.length;j++){
    let [label,id]=groups[j],cur=c.num>=id && (j===groups.length-1||c.num<groups[j+1][1])
    let x=48+j*240
    txt(label,x,1041,21,cur?accent.A:mute,cur?700:400,mono)
    if (j<groups.length-1)txt('/',x+177,1041,20,'#4d666d',500,mono)
  }
  txt(time(i/30)+' / 00:59',1872,1041,22,light,500,mono,'right')
}
const filmAt=(k,ms,alt)=>films.findLast(e=>e.side===k && e.ms<=ms)?.f||alt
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
async function dual(c,rel,i){
  const tx=c.tx,rx=tx==='A'?'B':'A'
  for(const k of ['A','B']){
    const x=k==='A'?48:976
    name(k,x,138,false,tx?(k===tx?'TRANSMIT':'RECEIVE'):'')
    await shot(tx?filmAt(k,c.ms+rel*1000,c.files[k]):c.files[k],x,171,896)
  }
  if(!tx){
    txt('TWO SOFTWARE STATIONS',48,755,22,accent.A,700,mono)
    txt('One message. One receipt.',48,821,49,light,700)
    txt('The appliance runs both web screens on a simulated radio link.',48,898,28,mute,500)
    rect(1092,736,2,195,line)
    txt('STEREO AUDIO   /   RTP',1150,755,22,mute,700,mono)
    for(const [j,k] of ['B','A'].entries()){
      let y=825+72*j
      rect(1150,y-22,106,44,accent[k],6)
      txt(j?'LEFT':'RIGHT',1203,y,22,bg,700,mono,'center')
      txt(j?'Receipt at 00:48':'Message at 00:20',1284,y,30,light,600)
    }
  }else{
    let level=0
    for(let j=0;j<1600;j++)level=Math.max(level,Math.abs(sample(i*1600+j,rx)))
    txt('110A   /   600S   /   SIMULATED AIR',48,735,22,mute,700,mono)
    txt('Station '+tx+'  →  Station '+rx,48,809,46,light,700)
    rect(48,868,9,45,level>.005?accent[rx]:dim)
    txt(rx==='A'?'LEFT AUDIO':'RIGHT AUDIO',78,891,25,accent[rx],700,mono)
    txt('RX  '+call[rx],322,891,25,light,500,mono)
    scope(rx,i)
  }
}
function keycap(t,x,y,on,k){
  font(34,700,mono)
  let w=Math.max(78,Math.ceil(g.measureText(t).width+44))
  rect(x,y+6,w,64,'#080e10',9)
  rect(x,y,w,64,on?accent[k]:'#dfebe9',9)
  txt(t,x+w/2,y+32,34,bg,700,mono,'center')
  return x+w+14
}
async function single(c,t){
  const k=c.side,l=k==='A'?'B':'A',co=accent[k]
  const x=1524
  name(k,48,134)
  txt(c.tag,1488,134,21,mute,700,mono,'right')
  let target=c.files[k],typed='',last=c.keys.at(-1)
  const start=c.keys[0].ms
  const drawTime=last.action==='type'?(last.value.length>13?1.35:.98):0
  if(drawTime){
    const part=c.keys.length>1?.30:0
    const ratio=clip((t-part)/drawTime)
    const ms=t<part?start+(last.ms-start)*t/part:last.ms+(c.ms-last.ms)*ratio
    const keys=snaps.find(r=>r.side===k&&r.ms===c.ms).keys
    typed=keys.filter(e=>e.ms<=ms).map(e=>e.key).join('')
    if(ratio<1)target=filmAt(k,ms,target)
  }else if(t<.19){
    target=filmAt(k,start-2,target)
  }else if(c.num===10 && t<.7){
    target=snaps[10].f
  }else if([8,17].includes(c.num)){
    target=filmAt(k,start+Math.min(1,(t-.19)/1.81)*(c.ms-start)+180,target)
  }
  await shot(target,48,166,1440)
  name(l,x,135,true)
  await shot(c.files[l],x,166,336)
  rect(x,402,348,2,line)
  txt('KEYS   /   '+k,x,451,21,co,700,mono)
  let kx=x
  for(const [i,a] of c.keys.entries()){
    if(i && t<(c.num===10?.7:.3))continue
    if(a.action==='type'){
      const val=typed+(t<(drawTime+(i?.3:0))?'▏':'')
      paragraph(val,x,i?619:538,346,25,36,light,700,mono)
    }else{
      const startTime=i?(c.num===10?.7:.3):0
      const val=({ArrowRight:'→','Ctrl+Enter':'Ctrl + Enter'})[a.value]||a.value
      kx=keycap(val,kx,506,t-startTime<.52,k)
    }
  }
  rect(x,709,348,2,line)
  const bot=paragraph(c.desc,x,765,348,26,37,light,500)
  if(bot>970)throw Error('Note overflow '+c.num)
}
for (const c of edit.shots){
  for(let j=0;j<c.frames;j++){
    if(mode==='proof' && j!==Math.floor(c.frames*.72))continue
    const i=c.first+j
    mast(c)
    if(c.side==='AB')await dual(c,j/30,i)
    else await single(c,j/30)
    footer(c,i)
    if(mode==='proof')fs.writeFileSync(join(out,'proof',String(c.num).padStart(2,'0')+'.png'),cv.toBuffer('image/png'))
    else if(!process.stdout.write(cv.data()))await once(process.stdout,'drain')
  }
  console.error('Shot '+c.num+' / '+edit.shots.length)
}
