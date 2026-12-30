"""Offline chapter and shot navigator. Uses the MP4 next to the HTML file."""
from pathlib import Path
from verify import d,load,p
from scenes import ROWS,fname
import html,json
def build(root=d,rows=ROWS):
    meta=load(root/'verified.json')
    assert len(rows)==len(meta['chapters'])
    chapters=[]
    for i,ch in enumerate(meta['chapters'],1):
        spec=load(p/'edits'/fname(i)/'edit.json')
        start=ch['start_frame']
        shots=[]
        for s in spec['shots']:
            label=' · '.join(s.get('keys',[]))
            if 'rx' in s:label='Receive '+s['rx']+' · '+('Left' if s['rx']=='A' else 'Right')
            if 'stage' in s:
                channel=('Left' if s['receiver']=='A' else 'Right') if s['kind']=='audio' else 'Center'
                label=f"{s['tx']} to {s['receiver']} · {channel}"
            shots.append([start+s['first'],s['title'],label or s.get('tag') or 'Station view',s['kind']])
        chapters.append(dict(start=start,name=ch['name'],length=ch['frames'],shots=shots))
    src=Path(__file__).resolve().parents[1]/'pilot/review.py'
    css=src.read_text().split('<style>')[1].split('</style>')[0]
    doc="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; media-src 'self' file: blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>mARScom · T6 software test</title>
<style>STYLE
#tabs{display:flex;gap:18px;margin:0 0 10px}
#tabs button{font-size:16px;font-weight:700;padding:6px 0;color:#44615a;border-bottom:3px solid transparent}
#tabs button[aria-pressed=true]{color:#075b52;border-color:#087564}
#list button{grid-template-columns:28px minmax(0,1fr) 48px;overflow-wrap:anywhere}
#list small{line-height:1.4}
#missing{padding:12px;background:#f6e9cc}
button:disabled{opacity:.5;cursor:default}
nav{gap:9px}nav button{padding:9px 12px;font-size:14px}
@media(min-width:901px){aside{max-height:min(690px,calc(36vw + 126px))}}
</style>
<main><header><span class="brand">mARScom</span><span class="eyebrow">T6 / SOFTWARE TEST</span></header>
<div class="title"><h1 id="title">Software sequence</h1><span class="eyebrow">FILM_LENGTH &nbsp; / &nbsp; COUNT CHAPTERS</span></div>
<div class="layout"><section>
<video id="player" controls playsinline preload="metadata" aria-label="T6 software test with stereo modem audio and voice playback" src="T6-software.mp4"></video>
<p id="missing" hidden>Keep T6-software.mp4 beside this page or select your copy here. <input id="file" type="file" accept="video/mp4"></p>
<nav aria-label="Playback shortcuts">
<button id="start">Play from start</button><button id="back">Previous shot</button>
<button id="forward">Next shot</button><button id="sound">Next audio cue</button>
</nav><p>Choose a chapter to play it. Shots and Audio show the cues in the current chapter. In Chapter 13, listen for the original voice, the modem signal and the decoded voice in each direction.</p>
</section><aside>
<div id="tabs" role="group" aria-label="Cue list"><button>Chapters</button><button>Shots</button><button>Audio</button></div>
<div id="list" aria-label="Playback cues"></div></aside></div>
<footer><span>Station A · left &nbsp; / &nbsp; Station B · right</span><span>Simulated link · 48 kHz stereo</span></footer></main>
<script>
const chapters=CHAPTER_DATA
const byId=id=>document.getElementById(id), v=byId('player'),list=byId('list'),tabs=Array.from(byId('tabs').children)
const all=chapters.flatMap(c=>c.shots),isAudio=s=>['audio','speech'].includes(s[3]),audio=all.filter(isAudio)
const pad=n=>String(n).padStart(2,'0'),time=n=>pad(Math.floor(n/1800))+':'+pad(Math.floor(n/30)%60)
let mode=0,chapter=-1,current=-1,entries=[]
function jump(frame){
 if(frame==null)return
 v.currentTime=frame/30
 v.play().catch(()=>{})
 mark()
}
function fill(){
 const shots=chapters[chapter].shots
 entries=mode===0?chapters.map((c,i)=>[c.start,c.name,time(c.length)+' · '+c.shots.length+' shots',i+1]):
 shots.map((s,i)=>[s[0],s[1],s[2],i+1]).filter(s=>mode===1||isAudio(shots[s[3]-1]))
 current=-1
 list.replaceChildren()
 if(!entries.length)list.textContent='No transmissions in this chapter.'
 for(const [start,title,label,num] of entries){
   const b=document.createElement('button')
   b.innerHTML='<b></b><span></span><time></time>'
   b.children[0].textContent=pad(num)
   b.children[1].textContent=title
   const info=document.createElement('small')
   info.textContent=label
   b.children[1].append(info)
   b.children[2].textContent=time(start)
   b.onclick=()=>jump(start)
   list.append(b)
 }
 list.scrollTop=0
 tabs.forEach((b,i)=>b.setAttribute('aria-pressed',i===mode))
}
function frame(){return Math.floor(v.currentTime*30+.01)}
function mark(redraw=false){
 const at=frame(),i=Math.max(0,chapters.findLastIndex(c=>c.start<=at))
 if(i!==chapter){
   chapter=i
   byId('title').textContent=pad(i+1)+' / '+chapters[i].name
   if(mode)redraw=true
 }
 if(redraw===true)fill()
 const j=entries.findLastIndex(s=>s[0]<=at)
 if(j!==current){
   if(current>=0)list.children[current].removeAttribute('aria-current')
   current=j
   if(j>=0){
    const el=list.children[j]
    el.setAttribute('aria-current','true')
    const a=el.getBoundingClientRect(),b=list.getBoundingClientRect()
    if(a.bottom>b.bottom||a.top<b.top)list.scrollTop+=a.top-b.top-b.height/3
   }
 }
 byId('sound').disabled=at>=audio.at(-1)[0]
 byId('forward').disabled=at>=all.at(-1)[0]
}
v.ontimeupdate=()=>mark()
v.onloadedmetadata=()=>{byId('missing').hidden=true;mark()}
v.onerror=()=>{byId('missing').hidden=false}
if(v.error)byId('missing').hidden=false
byId('file').onchange=e=>{if(e.target.files.length)v.src=URL.createObjectURL(e.target.files[0])}
tabs.forEach((b,i)=>b.onclick=()=>{mode=i;mark(true)})
byId('start').onclick=()=>jump(0)
byId('sound').onclick=()=>jump(audio.find(s=>s[0]>frame())?.[0])
byId('back').onclick=()=>jump(all[Math.max(0,all.findLastIndex(s=>s[0]<=frame())-1)][0])
byId('forward').onclick=()=>jump(all.find(s=>s[0]>frame())?.[0])
mark(true)
</script></html>"""
    sec=int(meta['seconds']+.5)
    doc=doc.replace('STYLE',css).replace('COUNT',str(len(chapters))).replace('FILM_LENGTH',f'{sec//60:02d}:{sec%60:02d}')
    (root/'T6-review.html').write_text(doc.replace('CHAPTER_DATA',json.dumps(chapters,ensure_ascii=False).replace('<',r'\u003c')))
if __name__=='__main__':build()
