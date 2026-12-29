"""3B modelden CNC levha parçalarını keser: DXF, ölçülü PDF ve parça listesi üretir."""
import json,base64,csv,os,math,numpy as np,trimesh,ezdxf
from shapely.geometry import Polygon
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as MP
O='/home/claude/kurt/cnc/';os.makedirs(O+'dxf',exist_ok=True)
d=json.load(open('/tmp/k/fine.json'));B={b['id'].split('#')[1]:b for b in d['bodies']}
def mesh(n):
    b=B[n];s=d['shapes'][b['shape']];g=lambda k,t:np.frombuffer(base64.b64decode(s[k]),t).reshape(-1,3);return trimesh.Trimesh(g('positions','<f4').astype(float),g('indices','<u4').astype(int),process=True)
# ad, gövde, eksen, konum, kalınlık, malzeme, toplam adet, işlem notu, nokta (levhanın içi)
L=[("K01","Palet şasi plakası","frame_r","x",410,18,"6061-T6",2,"Lazer/su jeti, 1 sağ 1 sol. 42 ve 20 mm yuvaları kaynaktan sonra işle.",(0,225)),
("K02","Gergi yanağı","frame_r","x",423,8,"6061-T6",4,"Su jeti. Gergi yuvası kaynaktan sonra işlenir.",(-590,275)),
("K03","Şasi flanşı","frame_r","x",267,10,"6061-T6",8,"Lazer. 38 mm iç delik kaynaktan sonra.",(-436+20,225+40)),
("K04","Doğrultma kolu yanağı","arm_r","y",462,12,"S355",8,"Lazer. Alt delik H8 raybalanır.",(22,60)),
("K05","Kol uyarı levhası","arm_r","x",101,4,"S355",2,"Lazer.",(100,235)),
("K06","Menteşe braketi yanağı","bracket0","y",34,8,"S355",8,"Lazer, gövdeye kaynak.",(0,0-40)),
("K07","Piston yatağı tabanı","act_base0","z",425,4,"5083-H111",2,"Lazer.",(0,0)),
("K08","Piston yatağı yanağı","act_base0","y",34,8,"5083-H111",8,"Lazer. 16 mm pim deliği rayba.",(50,440)),
("K09","Tarama kolu ana plakası","boom_mount","y",-617.4,10,"S355",1,"Lazer.",(0,322)),
("K10","Tarama kolu kulağı","boom_mount","x",141,8,"S355",4,"Lazer. 20 mm delik H8.",(-650,300)),
("K11","Çatı menteşe kulağı","roof_frame","x",307,12,"6061-T6",2,"Lazer. 12 mm delik H8.",(505,640)),
("K12","Çatı piston kulağı","roof_frame","x",14,8,"6061-T6",2,"Lazer.",(40,665)),
("K13","Direk ayağı","mast","z",617,10,"6061-T6",1,"Lazer.",(80,-440)),
("K14","Direk tacı","mast","z",1165,14,"6061-T6",1,"Su jeti.",(150,-490)),
("K15","Çember ayağı","hoop","z",608,8,"6061-T6",2,"Lazer.",(300,570)),
("K16","Bogi yanağı","rock_r0","x",14,8,"6061-T6",12,"Lazer. Delikler kaynaktan sonra 20 H7.",(0,20)),
("K17","Cer dişlisi diski","sprocket_r","x",19,10,"6061-T6",4,"Su jeti. Kesmeden önce paleti ölç.",(0,100)),
("K18","Arka tampon ayağı","bumper_bar","y",617,9.6,"6061-T6",2,"Lazer.",(150,370)),
("K19","Arka tampon kolu","bumper_bar","x",128,8,"6061-T6",4,"Lazer.",(700,340)),
("K20","Üst kapak","cover","z",602,4,"5083-H111",1,"Lazer. Kuyu ve takviyeler kaynaklanır.",(300,-640)),
("K21","Servis kapağı","door_r","x",506,4,"5083-H111",2,"Lazer. Menteşe borusu kaynaklanır.",(0,511)),
("K22","Zemin tarama kapağı","sensor_lid","z",85,6,"HDPE",1,"CNC router.",(-250,-1010)),
("K23","Ad plakası","nameplate","y",661,1.8,"304 paslanmaz",1,"Lazer kesim ve kazıma.",(-55,545))]
AX={'x':(0,[1,2]),'y':(1,[0,2]),'z':(2,[0,1])}
def yuv(w,h,r):
    q=None;from shapely.geometry import box as bx
    return np.array(bx(r,r,w-r,h-r).buffer(r,quad_segs=24).exterior.coords)
def cem(x,y,dd):t=np.linspace(0,2*np.pi,73);return np.c_[x+dd/2*np.cos(t),y+dd/2*np.sin(t)]
OZEL={'K05':[yuv(828,56,8)],'K06':[np.array([(0,0),(0,56),(15.8,92),(45.8,92),(53.8,70),(45.8,48)],float),cem(29.8,70,16.2)],'K08':[yuv(36,74,.01),cem(18,56,16.2)],
'K10':[np.array([(0,0),(0,104),(70,80),(70,24)],float),cem(48,52,20.2)],'K18':[yuv(80,92,4)]+[cem(x,y,9) for x in(22,58) for y in(8,84)],'K19':[np.array([(0,0),(0,84),(150,62),(150,26)],float)],'K21':[yuv(690,105,12)]}
def daire(c):
    p=np.array(c);m=(p.max(0)+p.min(0))/2;r=np.hypot(*(p-m).T);return (m,r.mean()) if len(p)>10 and r.std()/r.mean()<.006 else None
satir=[];pdf=PdfPages(O+'KURT_1625_CNC_cizimleri.pdf');logo=plt.imread('/home/claude/kurt/logo/kurt_logo.png')
def antet(fig,no,ad,alt):
    a=fig.add_axes([0,.0,1,.105]);a.axis('off');a.add_patch(plt.Rectangle((0,0),1,1,fc='#0b4f5c'));a.set(xlim=(0,1),ylim=(0,1));a.text(.105,.62,f'{no}  {ad}',color='w',size=15,weight='bold',va='center');a.text(.105,.27,alt,color='w',size=8.5,va='center');a.text(.985,.62,'KURT 1625',color='#ffc400',size=13,weight='bold',ha='right',va='center');a.text(.985,.27,'Tasarım: Selçuk Dikici  |  Ölçüler mm  |  Genel tolerans ISO 2768-m',color='w',size=7.5,ha='right',va='center')
    q=fig.add_axes([.02,.012,.07,.08]);q.imshow(logo);q.axis('off')
plt.rcParams['font.family']=['Inter','DejaVu Sans']
for no,ad,g,e,k,t,mal,ad_,isl,nk in L:
    ax,uv=AX[e];n=np.zeros(3);n[ax]=1;o=n*k;s=None if no in OZEL else mesh(g).section(plane_origin=o,plane_normal=n)
    if no not in OZEL and s is None:print('KESIT YOK',no,mesh(g).bounds.round(1).tolist());continue
    D=OZEL.get(no) or [np.array(q)[:,uv] for q in s.discrete];nk=tuple(D[0].mean(0)) if no in OZEL else nk;Q=[Polygon(q).buffer(0) for q in D];ic=[i for i,q in enumerate(Q) if q.area>1];dis=[i for i in ic if not any(j!=i and Q[j].contains(Q[i].representative_point()) and Q[j].area>Q[i].area for j in ic)]
    from shapely.geometry import Point
    i0=min(dis,key=lambda i:Q[i].distance(Point(nk)));de=[i for i in ic if i!=i0 and Q[i0].contains(Q[i].representative_point())]
    x0,y0,x1,y1=Q[i0].bounds;org=np.array([x0,y0]);doc=ezdxf.new('R2010',setup=True);doc.units=4;ms=doc.modelspace();doc.layers.add('KESIM',color=1);doc.layers.add('YAZI',color=5)
    H=[]
    def yaz(c):
        c=c-org;q=daire(c)
        if q:ms.add_circle(q[0],q[1],dxfattribs={'layer':'KESIM'});return q
        r=np.array(Polygon(c).simplify(.02).exterior.coords)[:-1];ms.add_lwpolyline(r,close=True,dxfattribs={'layer':'KESIM'});return None
    yaz(D[i0])
    for i in de:H.append((yaz(D[i]),D[i]-org))
    ms.add_text(f'{no} {t}mm {mal} x{ad_}',height=max(3,(x1-x0)/40),dxfattribs={'layer':'YAZI'}).set_placement((0,-max(3,(x1-x0)/40)*2));doc.saveas(f'{O}dxf/{no}_{t:g}mm.dxf')
    w,h=x1-x0,y1-y0;ro={'6061-T6':2.7,'5083-H111':2.66,'S355':7.85,'HDPE':.96,'304 paslanmaz':8}[mal];kg=(Q[i0].area-sum(Q[i].area for i in de))*t*ro/1e6
    cev=Q[i0].exterior.length+sum(Q[i].exterior.length for i in de)
    satir.append([no,ad,ad_,mal,f'{t:g}',f'{w:.1f}',f'{h:.1f}',len(de),f'{cev/1000:.2f}',f'{kg:.2f}',isl,f'{no}_{t:g}mm.dxf'])
    fig=plt.figure(figsize=(11.69,8.27));a=fig.add_axes([.05,.15,.62,.8]);c=D[i0]-org;a.add_patch(MP(c,fc='#e6f0f2',ec='#0d2228',lw=1.4))
    R={}
    for q,p in H:
        a.add_patch(MP(p,fc='w',ec='#0d2228',lw=1))
        if q:R.setdefault(round(2*q[1],1),[]).append(q[0]);a.plot(*q[0],'+',color='#c8102e',ms=5)
    m=max(w,h)*.09
    for (p,q2,tx,rt) in(((0,-m*.7),(w,-m*.7),f'{w:.1f}',0),((-m*.7,0),(-m*.7,h),f'{h:.1f}',90)):
        a.annotate('',p,q2,arrowprops=dict(arrowstyle='<->',color='#0b4f5c'));a.text((p[0]+q2[0])/2-(m*.25 if rt else 0),(p[1]+q2[1])/2-(0 if rt else m*.25),tx,ha='center',va='center',rotation=rt,color='#0b4f5c',size=11,weight='bold')
    a.set(xlim=(-m*1.3,w+m*.4),ylim=(-m*1.3,h+m*.4));a.set_aspect('equal');a.axis('off')
    b=fig.add_axes([.69,.15,.29,.8]);b.axis('off');T=[f'Adet: {ad_}',f'Malzeme: {mal}',f'Kalınlık: {t:g} mm',f'Kesim boyu: {cev/1000:.2f} m',f'Bir adedi: {kg:.2f} kg','']+__import__('textwrap').wrap(isl,38)+['','Delikler (sol alt köşeden x ; y)']
    har='ABCDEFGH';n_=0
    for i,(dd,pp) in enumerate(sorted(R.items())):
        T.append(f'{har[i%8]}: {len(pp)} x Ø{dd:g}')
        for q in sorted(map(tuple,pp))[:10]:T.append(f'     {q[0]:.1f} ; {q[1]:.1f}')
        if len(pp)>10:T.append(f'     ... {len(pp)-10} delik daha, DXF dosyasında')
    b.text(0,1,'\n'.join(T[:44]),va='top',size=8.6,linespacing=1.5,color='#0d2228');antet(fig,no,ad,f'{no}_{t:g}mm.dxf');pdf.savefig(fig)
    if no in('K01','K04'):fig.savefig(O+f'{no}.png',dpi=110)
    plt.close(fig)
pdf.close()
D2=[("T01","Yol tekeri mili",12,"4140 çelik","Ø20 h6 x 163, iki uç M8 x 20","CNC torna"),("T02","Gergi mili",2,"4140 çelik","Ø20 h6 x 163, uçlar M8 x 20, ortada M10 dik delik","CNC torna + freze"),("T03","Cer dişlisi göbeği",2,"6061-T6","Ø64 x 110, delik Ø35 H7, 10 mm kama kanalı","CNC torna + broş"),("T04","Cer dişlisi pimi",22,"4140 çelik","Ø15 x 30","CNC torna"),("T05","Doğrultma menteşe pimi",4,"4140 çelik","Ø16 f7 x 84, iki uçta segman kanalı","CNC torna"),("T06","Piston pimi",8,"4140 çelik","Ø16 f7 x 48","CNC torna"),("T07","Bogi göbek borusu",12,"6061-T6","Ø38 x 22, delik Ø20 H7","CNC torna"),("F01","Zemin tarama teknesi",1,"HDPE","1080 x 250 x 42, et 9 mm, kol yuvaları","CNC freze (STEP)"),("F02","Palet şasi yatakları",2,"6061-T6","Kaynaklı şasiyi tek bağlamada işle","CNC freze (STEP)"),("B01","Alt tekne sacı",1,"5083-H111","4 mm, 524 x 1200 x 280 kapalı tekne","Lazer + abkant (STEP)"),("B02","Üst gövde sacı",1,"5083-H111","3 mm, 1000 x 1320 x 180, üst kenar pahlı","Lazer + abkant (STEP)"),("B03","Batarya kelepçesi",2,"304 paslanmaz","3 x 30 mm şerit, açılım yaklaşık 950 mm","Lazer + abkant")]
with open(O+'CNC_parca_listesi.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['No','Parça','Adet','Malzeme','Kalınlık mm','En mm','Boy mm','İç kesim','Kesim boyu m','Birim kg','İşlem','Dosya']);w.writerows([[c.replace('.',',') if isinstance(c,str) and c.replace('.','').isdigit() else c for c in r] for r in satir])
    w.writerow([]);w.writerow(['No','Parça','Adet','Malzeme','Ölçü','','','','','','İşlem','']);[w.writerow([a,b,c,m,o,'','','','','',i,'']) for a,b,c,m,o,i in D2]
json.dump(dict(levha=satir,diger=D2),open(O+'liste.json','w'),ensure_ascii=False)
for r in satir:print(r[:10])
