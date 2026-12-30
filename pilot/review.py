"""Pack the video and a cue list in one local review file. No server or external requests."""
import sys,json,base64,html
from pathlib import Path
output=Path(sys.argv[1])
cuts=json.loads((output/'edit.json').read_text())['shots']
video=base64.b64encode((output/'T1-preview.mp4').read_bytes()).decode()
rows=[]
for c in cuts:
    label=' · '.join('Right arrow' if k['value']=='ArrowRight' else k['value'] for k in c['keys'])
    if not label:label='A + B' if not c['tx'] else ('Right audio' if c['tx']=='A' else 'Left audio')
    rows.append(f"""<button data-start="{c['first']/30:.3f}"><b>{c['num']:02d}</b><span>{html.escape(c['title'])}<small>{html.escape(label)}</small></span><time>00:{c['first']/30:04.1f}</time></button>""")
doc="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; media-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>mARScom • T1 message and receipt</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f6f1;color:#132321;font:16px system-ui,sans-serif}body:before{content:"";display:block;height:6px;background:#086a5f}
main{max-width:1750px;padding:clamp(18px,3vw,48px);margin:auto}header,nav,.title,footer{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{margin-bottom:24px}.brand{font-size:22px;font-weight:800;letter-spacing:-.6px}h1{font-size:clamp(23px,2.4vw,40px);line-height:1.15;margin:0;letter-spacing:-.04em}
.title{border-bottom:1px solid #bccbc5;padding:0 0 17px;margin-bottom:22px}
small,b,.eyebrow,time,footer{font:600 13px ui-monospace,monospace;color:#436159}.eyebrow{color:#006b62;letter-spacing:.06em}
.layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(310px,24%);gap:clamp(16px,2vw,36px)}
video{width:100%;aspect-ratio:16/9;display:block;background:#10181c;color-scheme:dark}
button{color:inherit;cursor:pointer;font:inherit;border:0;background:none;text-align:left}
button:focus-visible{outline:3px solid #3b75d4;outline-offset:-4px}button:hover{background:#e4ece6}button:active{transform:translateY(1px)}
nav{margin-top:16px;justify-content:flex-start}nav button{border:1px solid #98aea7;padding:10px 16px;font-weight:650;font-size:15px;border-radius:5px}
nav button:first-child{background:#102823;color:white}nav button:first-child:hover{background:#075950}
nav button span{font:600 13px ui-monospace,monospace;margin-right:10px;color:#006960}
nav button:nth-child(2) span{color:#994708}
section p{margin:18px 0 0;color:#425651;line-height:1.55;font-size:15px}
aside{display:flex;flex-direction:column;max-height:calc(37vw + 128px);min-height:448px}
aside h2{font-size:19px;margin:0 0 10px}#list{overflow:auto;flex:1;scrollbar-color:#96aaa3 transparent}
#list button{width:100%;padding:13px 9px;display:grid;grid-template-columns:24px 1fr 60px;align-items:start;gap:8px;border-top:1px solid #d1dbd7;font-size:15px;font-weight:650;line-height:1.25}
small{display:block;margin-top:5px;font-size:12px;font-weight:500}
time{font-size:12px;text-align:right}b,time{padding-top:3px}#list button[aria-current=true]{background:#d8ebe5;box-shadow:inset 4px 0 #086a5f}
footer{border-top:1px solid #c3cfca;padding:20px 0 0;margin-top:24px;font-size:12px}
@media(max-width:900px){.layout{grid-template-columns:1fr}aside{min-height:340px}nav button{font-size:14px;padding:8px}nav{gap:6px}.brand{font-size:19px}#list button{padding:10px}section p{font-size:14px}}
</style>
<main><header><span class="brand">mARScom</span><span class="eyebrow">T1 / SOFTWARE TEST</span></header>
<div class="title"><h1>Message and receipt</h1><span class="eyebrow">00:58.9 &nbsp; / &nbsp; 20 SHOTS</span></div>
<div class="layout"><section>
<video id="player" controls playsinline preload="auto" aria-label="T1 preview with stereo modem audio" src="data:video/mp4;base64,VIDEO_DATA"></video>
<nav aria-label="Playback shortcuts">
<button id="replay">Play from start</button>
<button id="message"><span>00:20</span>Message · right</button>
<button id="reply"><span>00:48</span>Receipt · left</button>
</nav><p>Choose a shot to play from that point. The two modem bursts play at their original speed. The pauses give you time to read the screens.</p>
</section><aside><h2>Storyboard</h2><div id="list">CUE_LIST</div></aside></div>
<footer><span>Station A · QQ9AAA1 &nbsp; / &nbsp; Station B · QQ9BBB2</span><span>Simulated link · 48 kHz stereo</span></footer></main>
<script>
const v=document.getElementById('player'),list=document.getElementById('list'),rows=Array.from(list.children)
let last=-1
function mark(){
 let i=rows.findLastIndex(row=>Number(row.dataset.start)<=v.currentTime+.001)
 if(i<0||i===last)return
 if(last>=0)rows[last].removeAttribute('aria-current')
 rows[i].setAttribute('aria-current','true');last=i
 const rect=rows[i].getBoundingClientRect(),box=list.getBoundingClientRect()
 if(rect.bottom>box.bottom||rect.top<box.top)list.scrollTop+=rect.top-box.top-box.height/3
}
function cue(t){v.currentTime=t;mark();v.play()}
rows.forEach(r=>r.onclick=()=>cue(+r.dataset.start))
document.getElementById('replay').onclick=()=>cue(0)
document.getElementById('message').onclick=()=>cue(19.9)
document.getElementById('reply').onclick=()=>cue(48)
v.ontimeupdate=mark;v.onseeked=mark;mark()
</script></html>"""
(output/'T1-review.html').write_text(doc.replace('CUE_LIST',''.join(rows)).replace('VIDEO_DATA',video))
