"""A two-up shot list with the unaltered kiosk captures, video timing and key cues."""
import sys,json,wave
from pathlib import Path
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
take,output=map(Path,sys.argv[1:3])
script=json.loads((output/'edit.json').read_text())
with wave.open(str(output/'T1-link.wav')) as stream:
    pcm=np.frombuffer(stream.readframes(stream.getnframes()),dtype='<i2').reshape(-1,2)
base=Path('/usr/share/fonts/truetype')
for font,file in [('R','open-sans/OpenSans-Regular'),('B','open-sans/OpenSans-Bold'),('H','open-sans/OpenSans-ExtraBold'),('M','dejavu/DejaVuSansMono'),('D','dejavu/DejaVuSansMono-Bold')]:
    fonts.registerFont(TTFont(font, str(base/(file+'.ttf'))))
W,H=1080,1260
pdf=Canvas(str(output/'T1-storyboard.pdf'),pagesize=(W,H),pageCompression=1)
pdf.setTitle('mARScom   /   T1 message and receipt   /   Storyboard')
pdf.setAuthor('mARScom pilot')
paper,ink,gray,line,brand='#F6F7F4','#132321','#405654','#CAD5D1','#006B62'
colors={'A':brand,'B':'#994708','AB':ink}
def rect(x,y,w,h,c,rad=0):
    pdf.setFillColor(col(c))
    pdf.roundRect(x,H-y-h,w,h,rad,fill=1,stroke=0)
def write(x,y,s,size=16,font='R',color=ink,align='left',wrap=0):
    lines=[]
    if wrap:
        group=''
        for word in s.split():
            if fonts.stringWidth((group+' '+word).strip(),font,size)>wrap and group:
                lines.append(group);group=''
            group=(group+' '+word).strip()
        lines.append(group)
    else:lines=[s]
    pdf.setFillColor(col(color));pdf.setFont(font,size)
    for i,l in enumerate(lines):
        w=fonts.stringWidth(l,font,size)
        if wrap:assert w<=wrap+1,(l,w)
        xx=x-w if align=='right' else x
        assert xx>=0 and xx+w<W+1
        pdf.drawString(xx,H-y-size*.79-i*size*1.45,l)
    return len(lines)*1.45*size
def screen(c,k,x,y,w):
    pdf.drawImage(str(take/c['files'][k]),x,H-y-w*9/16,w,w*9/16,mask='auto')
def keylabel(k):
    return {'ArrowRight':'Right arrow','Ctrl+Enter':'Ctrl + Enter'}.get(k,k)
def clock(t):return f'{int(t//60):02d}:{t%60:04.1f}'
def shot(c,y):
    tag=c['tag']
    side=c['side'];num=c['num']
    tint=colors[side]
    start=c['first']/30
    pdf.bookmarkHorizontalAbsolute('n'+str(num),H-y+22)
    pdf.addOutlineEntry(f"{clock(start)}   {c['title']}",'n'+str(num),0,False)
    rect(44,y,50,38,ink,4)
    write(56,y+9,f'{num:02d}',20,'D',paper)
    write(111,y+2,c['title'],29,'B')
    write(1034,y+8,f"{clock(start)} - {clock(start+c['frames']/30)}",18,'M',gray,'right')
    if side=='AB':
        for k,x in [('A',44),('B',552)]:
            write(x,y+59,'STATION '+k+'   /   '+('QQ9AAA1' if k=='A' else 'QQ9BBB2'),16,'D',colors[k])
            screen(c,k,x,y+85,484)
        if c['tx']:
            rx='B' if c['tx']=='A' else 'A'
            colnum='AB'.index(rx)
            channel=['LEFT','RIGHT'][colnum]
            write(44,y+380,f"{c['tx']} TO {rx}   /   {channel} AUDIO",16,'D',colors[rx])
            write(44,y+411,c['desc'],18,'R',ink,wrap=420)
            p=c['first']*1600
            audio=abs(pcm[p:p+c['frames']*1600,colnum].astype(float))
            peaks=[max(a) for a in np.array_split(audio,162)]
            for i,m in enumerate(peaks):
                h=max(1.5,70*m/max(peaks))
                rect(552+i*3,y+422-h/2,2,h,colors[rx])
        else:
            write(44,y+380,'T1   /   CONTROLLER STAND',16,'D',brand)
            write(44,y+412,c['desc'],18,'R',ink,wrap=470)
            write(552,y+380,'STEREO   /   48 kHz RTP',16,'D',brand)
            write(552,y+412,'Listen on the right for the message at 00:19.9 and on the left for the reply at 00:48.0.',18,'R',ink,wrap=472)
    else:
        screen(c,side,44,y+63,736)
        x=803
        write(x,y+66,'STATION '+side+'   /   '+tag,16,'D',tint)
        h=write(x,y+104,c['desc'],18,'R',ink,wrap=225)
        assert h<200,(h,c['desc'])
        rect(x,y+311,231,1,line)
        write(x,y+330,'KEYS',14,'D',gray)
        ky=y+359
        for action in c['keys']:
            txt=keylabel(action['value'])
            if action['action']=='type':
                h=write(x,ky+5,txt,16,'D',tint,wrap=230)
                ky+=h
            else:
                ww=fonts.stringWidth(txt,'D',17)+30
                rect(x,ky,ww,34,ink,5);write(x+15,ky+9,txt,17,'D',paper)
                ky+=45
        assert ky<=y+481
for pg in range(10):
    rect(0,0,W,H,paper)
    rect(0,0,W,9,brand)
    write(44,35,'mARScom',28,'H')
    write(211,43,'T1   /   MESSAGE AND RECEIPT',17,'D',brand)
    write(1036,43,f'STORYBOARD    {pg+1:02d} / 10',16,'M',gray,'right')
    rect(44,90,992,1,line)
    shot(script['shots'][2*pg],124)
    rect(44,639,992,1,line)
    shot(script['shots'][2*pg+1],675)
    rect(44,1191,992,1,line)
    write(44,1210,'Software simulation   /   Candidate 9   /   First exchange',15,'R',gray)
    write(1036,1210,'1920 x 1080    30 fps    00:58.9',15,'M',gray,'right')
    pdf.showPage()
pdf.save()
