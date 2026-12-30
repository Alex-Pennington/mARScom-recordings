"""Selected frames from the pre-render proof sheets, one page for each chapter."""
import sys,os,json,io,math,shutil
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PIL import Image
from pypdf import PdfReader
from scenes import ROWS,fname
from verify import p,load
from index import d,clock,base
for key,suffix in [('reg',''),('bold','-Bold'),('mono','Mono')]:
    pdfmetrics.registerFont(TTFont(key,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+suffix+'.ttf'))
def story(final=True):
    path=d/'T6-storyboard.pdf' if final else p/'review.pdf'
    c=Canvas(str(path),pagesize=(1120,820),pageCompression=True)
    c.setTitle('mARScom  /  T6 software-only storyboard')
    c.setAuthor('mARScom')
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,820-y-h,w,h,fill=1,stroke=0)
    def text(msg,x,y,size,font='reg',color='#F4F5F0',right=False):
        c.setFillColor(HexColor(color));c.setFont(font,size)
        (c.drawRightString if right else c.drawString)(x,820-y,msg)
    def draw(s,x,y,w):
        f=folder/'proof'/('%02d.jpg'%s['num'])
        with Image.open(f) as frame:
            frame.thumbnail((int(1.55*w),int(1.55*w*9/16)))
            buf=io.BytesIO()
            frame.save(buf,'JPEG',quality=85,optimize=False)
            buf.seek(0)
            h=w*9/16
            c.drawImage(ImageReader(buf),x,820-y-h,width=w,height=h)
        box(x,y+h,w,30,'#1D3036')
        text(clock(s['first']/30),x+9,y+h+20,12,'mono','#66E2C2')
        label=s['title']
        if s['kind']=='audio' and not s.get('stage'):label='Receive audio  /  '+s['rx']
        if s.get('closing'):label='Station readback'
        text(label,x+67,y+h+20,12,'bold')
    pos=pages=0
    for i,(_,name,desc) in enumerate(ROWS,1):
        folder=p/'edits'/fname(i)
        if not final and not (folder/'edit.json').is_file():continue
        spec=load(folder/'edit.json')
        shots=spec['shots']
        if not final and not (folder/'proof'/('%02d.jpg'%len(shots))).exists():continue
        pages+=1
        box(0,0,1120,820,'#10181C')
        text('mARScom   /   T6     SOFTWARE TEST',34,33,13,'mono','#66E2C2')
        text(f'CHAPTER   {i:02d} / 22',1084,33,13,'mono','#FFB95B',True)
        text(name,34,76,29,'bold')
        text(clock(spec['frames']/30)+'    /    '+str(len(shots))+' shots',1084,73,14,'mono','#A6B8BD',True)
        text(desc,34,106,14,'reg','#D0DDDB')
        if i==13:
            cues=[s for s in shots if s.get('stage')]
            assert [(s['tx'],s['stage']) for s in cues]==[(k,j) for k in 'AB' for j in (1,2,3)]
            for row,heading in enumerate(('Station A to station B','Station B to station A')):
                y=145+295*row
                text(heading,34,y,16,'bold','#66E2C2' if not row else '#FFB95B')
                for col in range(3):
                    draw(cues[3*row+col],34+355*col,y+13,340)
            text('“Software test. Station check.”',34,728,17,'bold')
            text('Both voice clips play in the center. The modem signal plays on the receiving station’s channel.',34,755,14,'reg','#D0DDDB')
        elif len(shots)<=2:
            draw(shots[0],34,143,672)
            if len(shots)>1:draw(shots[1],721,143,365)
            card=next((s for s in shots if s['kind']=='card'),None)
            detail=(card['rows'] if card else [('Local station',desc)])
            for n,(title,line) in enumerate(detail):
                x=34+355*n
                text(title,x,615,15,'bold','#66E2C2')
                for m,ln in enumerate(simpleSplit(line,'reg',13,310)):text(ln,x,646+19*m,13)
        else:
            chosen={0,len(shots)-1}
            for j,s in enumerate(shots):
                if s.get('results') and any(r!='PASS' for r in s['results']) and len(chosen)<4:chosen.add(j)
            for kind in ('audio','screen'):
                if len(chosen)>=4:break
                action=next((j for j,s in enumerate(shots) if s['kind']==kind and (kind=='audio' or 'Ctrl+Enter' in s.get('keys',[]) or s['title']=='Check the prompt')),None)
                if action is not None:chosen.add(action)
            while len(chosen)<min(len(shots),4):
                chosen.add(max(range(len(shots)),key=lambda j:min(abs(j-r) for r in chosen)))
            for n,j in enumerate(sorted(chosen)):
                draw(shots[j],34+535*(n%2),127+326*(n//2),514)
        box(34,778,1052,1,'#33454B')
        text('Times within chapter     /     A receives left     /     B receives right',34,802,12,'mono','#A6B8BD')
        text('Open chapter on GitHub  ↗',1085,802,12,'bold','#66E2C2',True)
        c.linkURL(base+'chapters/'+fname(i)+'.mp4',(875,8,1085,38),relative=0)
        c.showPage()
        pos+=spec['frames']
    c.save()
    if final:
        folder=p/'edits'/fname(11)
        shots=load(folder/'edit.json')['shots']
        cover=next((s for s in shots if s['num']>=27 and s['kind']=='audio'),shots[0])
        shutil.copyfile(folder/'proof'/('%02d.jpg'%cover['num']),d/'T6-cover.jpg')
    assert len(PdfReader(path).pages)==pages and (pages==22 or not final)
    print(path,pages)
if __name__=='__main__':story('--proof' not in sys.argv)
