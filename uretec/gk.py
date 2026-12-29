import json,os
P='/home/claude/cad-8a9e/project/'
f=lambda v:f"{round(v,3):g} mm"
AL='"5083-H111" (density: 2660 kg/m3, modulus: 71 GPa, yield: 125 MPa)';T6='"6061-T6"';HD='"HDPE" (density: 960 kg/m3)';ST='"S355" (density: 7850 kg/m3, modulus: 210 GPa, yield: 355 MPa)'
GRI,PET,SAR,KOY,MET="#e6e9ea","#0f5a6b","#f2c200","#4a5056","#c3c9ce"
class Pr:
    def __init__(s,ad,ne,renk,mal=None,kg=None,des=None,yap=None,alt=None):
        s.ad=ad;s.n=0;s.l=[f'partdown 3',f'part "{ne}" {{']
        if mal:s.l.append(f'  material {mal}')
        if kg:s.l.append(f'  mass {kg:g} kg')
        s.l.append(f'  color "{renk}"')
        if des is not None:s.l+=['  bought',f'  designation "{des}"']
        if yap:s.l.append(f'  made by {yap}')
        if alt:s.l.append(f'  or made by {alt}')
        s.l.append('')
    def __call__(s,t):s.l.append('  '+t);return s
    def not_(s,t):return s('// '+t)
    def sk(s,pl,exp,h,ad=None,fn='extrude',ex='',renk=None,yuz='end'):
        if pl.startswith('xz('):pl=f"xz({f(-float(pl[3:-4]))})"      # xz(d) düzlemi y=-d'dedir
        s.n+=1;a=ad or f'g{s.n}';s(f'sketch {a}_sk on {pl} {{ o = {exp} }}')
        s(f'{a} = cut({a}_sk, depth: {f(h)}{ex})' if fn=='cut' else f'{a} = extrude({a}_sk, {f(h)}{ex})')
        if renk:s(f'color {a} "{renk}"')
        return a
    def box(s,x0,y0,z0,x1,y1,z1,r=0,**k):
        return s.sk(f'xy({f(z0)})',f'rect({f(x1-x0)}, {f(y1-y0)}, center: [{f((x0+x1)/2)}, {f((y0+y1)/2)}]'+(f', corner: {f(r)}' if r else '')+')',z1-z0,**k)
    def cyl(s,ek,a,b,d,t0,t1,**k):
        q=k.get('fn')=='cut'      # kesme düzlem normalinin tersine gider
        pl={'z':f'xy({f(t1 if q else t0)})','x':f'yz({f(t1 if q else t0)})','y':f'xz({f(t0 if q else t1)})'}[ek]
        return s.sk(pl,f'circle(d: {f(d)}, center: [{f(a)}, {f(b)}])',t1-t0,**k)
    def ayna(s,a,ad,d='yz'):return s(f'{ad} = mirror({a}, across: {d})')
    def fr(s,ad,o,z,x):return s(f'frame {ad} = place(origin: [{", ".join(f(v) if v else "0" for v in o)}], z: {z}, x: {x})'.replace("'",""))
    def son(s,o=True):
        if o:s('frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, 1, 0])')
        s.l.append('}');open(P+s.ad+'.part.txt','w').write('\n'.join(s.l)+'\n');return s.ad
K=json.load(open('/home/claude/kurt/logo/kurt.json'))
def kurt(p,pl,cx,cy,h,kal,aynala=1,ters=False):
    """Logo katmanları: her renk ayrı kabartma. pl düzleminde merkez cx,cy, yükseklik h."""
    s=h/202;R=dict(kulak_ve_yuz="#ffffff",kulak_ic=SAR,kas=PET,goz=SAR,yanak=PET,burun_sirt=PET,burun=PET)
    for i,(k,v) in enumerate(K.items()):
        def pg(sg):return 'polygon(['+', '.join(f'[{f(cx+sg*s*x)}, {f(cy+s*(y+3))}]' for x,y in v)+'])'
        e=pg(1)+' + '+pg(-1);t=kal if i==0 else kal+.4
        p.sk(pl,e,t,ad='logo_'+k,ex=', down: true' if ters else '',renk=R[k])
