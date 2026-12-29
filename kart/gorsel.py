import subprocess,re,os,sys
sys.path.insert(0,'.');from uret import K
import pcbnew as pb
b=pb.LoadBoard('kurt_io.kicad_pcb');W,H=68,48;os.makedirs('/tmp/k/g',exist_ok=True)
def kat(l,ad):
    subprocess.run(['kicad-cli','pcb','export','svg','--page-size-mode','0','--exclude-drawing-sheet','--black-and-white','-l',l,'-o',f'/tmp/k/g/{ad}.svg','kurt_io.kicad_pcb'],stdout=subprocess.DEVNULL)
for s in'FB':
    for l in('Cu','Mask','SilkS'):kat(f'{s}.{l}',s+l)
def sv(ad,renk):
    t=open(f'/tmp/k/g/{ad}.svg').read();t=t[t.index('<g '):t.rindex('</svg>')]
    return re.sub(r'#000000',renk,t)
def par(r,k):
    F=b.FindFootprintByReference(r);x=F.GetPosition().x/1e6-100;y=F.GetPosition().y/1e6-80;bb=F.GetBoundingBox(False,False)
    cx,cy,w,h=bb.Centre().x/1e6-100,bb.Centre().y/1e6-80,bb.GetWidth()/1e6,bb.GetHeight()/1e6;n=r[0]
    R=lambda x,y,w,h,f,e='':f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx=".15" fill="{f}" {e}/>'
    a=int(F.GetOrientationDegrees())%180;o='';g='filter="url(#g)"'
    def yat(l,q,c,u=None):
        A,B=(l,q) if a==0 else(q,l);z=R(x,y,A,B,c,g)
        if u:
            for s in(-1,1):z+=R(x+(s*l*.4 if a==0 else 0),y+(0 if a==0 else s*l*.4),*((l*.2,q) if a==0 else(q,l*.2)),u)
        return z
    if n=='R':o=yat(2,1.25,'#1c1c1f','#c9ccd0')
    elif n=='C':
        l,q={'C1':(3.2,2.5),'C2':(3.2,1.6)}.get(r,(2,1.25));o=yat(l,q,'#b08a5a','#c9ccd0')
    elif r in('D3','D4'):o=yat(2,1.25,'#e9e4d2','#c9ccd0')+R(x,y,1,1,'#7dff8a' if r=='D3' else'#ffd23c')
    elif n=='D':o=yat(4.5 if r=='D1' else 4.2,3.6 if r=='D1' else 2.6,'#232427')
    elif n=='F':o=yat(4.5,3.2,'#2f7d3b','#c9ccd0')
    elif r=='U1':o=R(x,y,7,7,'#232427',g)+f'<circle cx="{x-2.7}" cy="{y-2.7}" r=".35" fill="#555"/><text x="{x}" y="{y+.3}" font-size="1.05" fill="#aeb2b8" text-anchor="middle">ATMEGA328P</text>'
    elif r=='U3':o=R(x,y,3.9,4.9,'#232427',g)+f'<text x="{x}" y="{y+.3}" font-size=".8" fill="#aeb2b8" text-anchor="middle">SP3485</text>'
    elif r=='U4':o=R(x,y,3,3,'#232427',g)+f'<text x="{x}" y="{y+.25}" font-size=".65" fill="#aeb2b8" text-anchor="middle">LIS3DH</text>'
    elif r=='U2':o=R(x+2.54,y+1.95,11.5,8.5,'#1f2023',g)+f'<text x="{x+2.54}" y="{y+2.4}" font-size="1.2" fill="#d6d8db" text-anchor="middle">R-78HB3.3</text>'
    elif r=='Q1':o=R(x,y,1.3,2.9,'#232427',g)
    elif r=='J3':
        o=R(x+1.27,y+2.54,5,7.6,'#1d1d1f',g)
        for i in range(2):
            for j in range(3):o+=R(x+i*2.54,y+j*2.54,.64,.64,'#e3c25a')
    elif n=='J':
        P=[(p.GetPosition().x/1e6-100,p.GetPosition().y/1e6-80) for p in F.Pads()];s=-1 if r!='J4' else 1
        my=sum(p[1] for p in P)/len(P);L=len(P)*5.08
        o=R(P[0][0]+s*.4,my,9.8,L,'#2f8f4e',g)+R(P[0][0]+s*3.6,my,1.6,L,'#277a42')
        for px,py in P:o+=f'<circle cx="{px}" cy="{py}" r="1.7" fill="#c9ccd0"/><rect x="{px-1.5}" y="{py-.25}" width="3" height=".5" fill="#70757b" transform="rotate(35 {px} {py})"/>'
    return o
def ciz(s,parca,ad,sec=None,yol='gorsel'):
    ic=f'''<rect width="{W}" height="{H}" rx=".4" fill="#0a4a57"/><g transform="translate(-100 -80)">{sv(s+'Cu','#14697a')}</g>
<mask id="m"><rect x="-10" y="-10" width="90" height="70" fill="#000"/><g transform="translate(-100 -80)">{sv(s+'Mask','#fff')}</g></mask>
<g mask="url(#m)"><rect width="{W}" height="{H}" fill="#0a4a57"/><g transform="translate(-100 -80)">{sv(s+'Cu','#d9b45a')}</g></g>
<g transform="translate(-100 -80)">{sv(s+'SilkS','#f4f6f7')}</g>'''
    for F in b.GetFootprints():
        for p in F.Pads():
            d=p.GetDrillSize().x/1e6
            if d:ic+=f'<circle cx="{p.GetPosition().x/1e6-100}" cy="{p.GetPosition().y/1e6-80}" r="{d/2}" fill="#e9edf0"/>'
    if parca:ic+=''.join(par(r,k) for r,k in K.items() if sec is None or r in sec)
    if s=='B':ic=f'<g transform="translate({W} 0) scale(-1 1)">{ic}</g>'
    h=f'<body style="margin:0;background:#e9edf0"><svg xmlns="http://www.w3.org/2000/svg" width="1640" height="1160" viewBox="-3.5 -3 75 54" font-family="DejaVu Sans"><defs><filter id="g" x="-30%" y="-30%" width="170%" height="170%"><feDropShadow dx=".35" dy=".45" stdDeviation=".3" flood-opacity=".5"/></filter></defs>{ic}</svg>'
    open(f'/tmp/k/g/{ad}.html','w').write(h)
    subprocess.run(['google-chrome','--headless','--no-sandbox','--hide-scrollbars','--window-size=1640,1160',f'--screenshot={yol}/{ad}.png',f'file:///tmp/k/g/{ad}.html'],stderr=subprocess.DEVNULL)
if __name__=='__main__':
    ciz('F',1,'kart_dizili');ciz('F',0,'kart_ust');ciz('B',0,'kart_alt')
    subprocess.run(['google-chrome','--headless','--no-sandbox','--hide-scrollbars','--window-size=2245,1587',f'--screenshot=gorsel/sema.png','file:///tmp/k/g/s.html'],stderr=subprocess.DEVNULL) if open('/tmp/k/g/s.html','w').write(f'<body style="margin:0;background:#fff"><img src="{os.path.abspath("gorsel/kurt_io.svg")}" style="width:2245px">') else 0
