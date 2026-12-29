"""KURT-IO kartı: şema (.kicad_sch) ve baskı devre (.kicad_pcb) üretir."""
import re,uuid,sys,json
LB='/usr/share/kicad/symbols/';AD='kurt_io'
def ham(lib,n):
    t=open(LB+lib+'.kicad_sym').read();i=t.index(f'\n  (symbol "{n}"')+3;d=0;j=i;q=False
    while True:
        c=t[j]
        if c=='"' and t[j-1]!='\\':q=not q
        elif not q:
            if c=='(':d+=1
            elif c==')':
                d-=1
                if d==0:break
        j+=1
    return t[i:j+1]
def sembol(lib,n):
    s=ham(lib,n);m=re.search(r'\(extends "([^"]+)"\)',s)
    if m:
        b=ham(lib,m[1]);s=b.replace(f'"{m[1]}"',f'"{n}"',1).replace(f'"{m[1]}_',f'"{n}_')
    return s.replace(f'(symbol "{n}"',f'(symbol "{lib}:{n}"',1)
def pinler(s):
    return {m[4]:(float(m[1]),float(m[2]),int(float(m[3]))) for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\).*?\(number "([^"]+)"',s,re.S)}
R0,C0,L0='Resistor_SMD:R_0805_2012Metric','Capacitor_SMD:C_0805_2012Metric','LED_SMD:LED_0805_2012Metric'
T2,T3='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal','TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal'
# ref: (kütüphane, sembol, değer, kılıf, şema x,y, kart x,y,açı, {pin: ağ})
K={
'J1':('Connector','Screw_Terminal_01x02','24 V giriş',T2,40,45,8,13,-90,{'1':'+24V','2':'GND'}),
'F1':('Device','Polyfuse','0,5 A 60 V','Fuse:Fuse_1812_4532Metric',75,35,18.5,7,0,{'1':'+24V','2':'VKOR'}),
'D2':('Device','D_Schottky','SS16','Diode_SMD:D_SMA',106,38,18.5,12.2,180,{'2':'VKOR','1':'VIN'}),
'D1':('Device','D_TVS','SMBJ33CA','Diode_SMD:D_SMB',75,62,18.5,17.5,0,{'1':'VIN','2':'GND'}),
'C1':('Device','C','4,7 uF 100 V','Capacitor_SMD:C_1210_3225Metric',100,62,26.5,17.5,90,{'1':'VIN','2':'GND'}),
'U2':('Regulator_Switching','R-78HB3.3-0.5','R-78HB3.3-0.5','Converter_DCDC:Converter_DCDC_RECOM_R-78HB-0.5_THT',130,45,30,6.2,0,{'1':'VIN','2':'GND','3':'+3V3'}),
'C2':('Device','C','22 uF','Capacitor_SMD:C_1206_3216Metric',160,62,38.5,12.3,0,{'1':'+3V3','2':'GND'}),
'R1':('Device','R','1k',R0,180,45,44.5,12.3,0,{'1':'+3V3','2':'LG'}),
'D3':('Device','LED','Yeşil: besleme',L0,195,68,49.3,12.3,180,{'2':'LG','1':'GND'}),
'U1':('MCU_Microchip_ATmega','ATmega328P-A','ATmega328P-AU','Package_QFP:TQFP-32_7x7mm_P0.8mm',120,140,38,26,0,{'4':'+3V3','6':'+3V3','18':'+3V3','20':'AREF','3':'GND','5':'GND','21':'GND','29':'RESET','15':'MOSI','16':'MISO','17':'SCK','27':'SDA','28':'SCL','32':'EGIM','1':'DARBE','30':'RXD','31':'TXD','2':'YON','9':'DURUM'}),
'C3':('Device','C','100 nF',C0,40,95,30.2,25.2,90,{'1':'+3V3','2':'GND'}),
'C4':('Device','C','100 nF',C0,55,95,45.8,27.5,90,{'1':'+3V3','2':'GND'}),
'C5':('Device','C','100 nF',C0,70,95,45.8,23,90,{'1':'AREF','2':'GND'}),
'R2':('Device','R','10k',R0,40,125,43,18.8,0,{'1':'+3V3','2':'RESET'}),
'J3':('Connector_Generic','Conn_02x03_Odd_Even','Programlama (ISP)','Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical',50,150,52.2,17.2,0,{'1':'MISO','2':'+3V3','3':'SCK','4':'MOSI','5':'RESET','6':'GND'}),
'U3':('Interface_UART','SP3485EN','SP3485EN','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',205,110,24,28,180,{'1':'RXD','2':'YON','3':'YON','4':'TXD','5':'GND','6':'A','7':'B','8':'+3V3'}),
'C6':('Device','C','100 nF',C0,235,95,24,23.6,0,{'1':'+3V3','2':'GND'}),
'R3':('Device','R','120',R0,240,122,16.5,28,90,{'1':'A','2':'B'}),
'J2':('Connector','Screw_Terminal_01x03','RS-485 A B GND',T3,265,115,8,34.6,-90,{'1':'A','2':'B','3':'GND'}),
'U4':('Sensor_Motion','LIS3DH','LIS3DH eğim','Package_LGA:LGA-16_3x3mm_P0.5mm_LayoutBorder3x5y',205,170,31,38.5,0,{'1':'+3V3','14':'+3V3','8':'+3V3','4':'SCL','6':'SDA','7':'GND','5':'GND','10':'GND','12':'GND','11':'EGIM'}),
'C7':('Device','C','100 nF',C0,240,150,26,38.5,90,{'1':'+3V3','2':'GND'}),
'R4':('Device','R','4,7k',R0,240,182,36.5,37,90,{'1':'+3V3','2':'SDA'}),
'R5':('Device','R','4,7k',R0,258,182,39.2,37,90,{'1':'+3V3','2':'SCL'}),
'J4':('Connector','Screw_Terminal_01x02','Geiger darbesi',T2,40,180,52,33.6,90,{'1':'GM','2':'GND'}),
'R6':('Device','R','10k',R0,70,175,46.6,32.5,90,{'1':'GM','2':'BAZ'}),
'R7':('Device','R','100k',R0,85,190,46.6,37.2,90,{'1':'GND','2':'BAZ'}),
'Q1':('Transistor_BJT','MMBT3904','MMBT3904','Package_TO_SOT_SMD:SOT-23',100,175,43,33.5,180,{'1':'BAZ','2':'GND','3':'DARBE'}),
'R8':('Device','R','10k',R0,142,190,42.5,37.5,0,{'1':'+3V3','2':'DARBE'}),
'R9':('Device','R','1k',R0,165,175,37,16.8,0,{'1':'DURUM','2':'LS'}),
'D4':('Device','LED','Sarı: çalışıyor',L0,165,195,32.2,16.8,180,{'2':'LS','1':'GND'}),
}
YER={'J1':(8,12.5,-90),'F1':(20,7,0),'D2':(20,13,180),'D1':(20,18.5,0),'C1':(28.5,18.5,90),'U2':(33,7,0),'C2':(45,14.5,0),'R1':(52,8,0),'D3':(57.5,8,180),
'U1':(43,27.5,0),'C3':(34.3,26.7,90),'C4':(51.8,30,90),'C5':(51.8,25,90),'R2':(48,19,0),'J3':(60,16.5,0),'U3':(25,30,180),'C6':(25,25.3,0),'R3':(17.5,30,90),'J2':(8,26,-90),
'U4':(34,41,0),'C7':(29,41,90),'R4':(39.5,38.5,90),'R5':(42.5,38.5,90),'J4':(60,34.8,90),'R6':(52,35.5,90),'R7':(52,40.5,90),'Q1':(47.3,37,180),'R8':(47.3,41.5,0),'R9':(42,19,0),'D4':(36,19,180)}
for _r,(_x,_y,_a) in YER.items():k=list(K[_r]);k[6:9]=[_x,_y,_a];K[_r]=tuple(k)
RP={'J2':(8,42.2),'Q1':(44.6,35.2),'R8':(50.5,43),'R4':(39.5,35.8),'R5':(42.5,35.8),'D2':(26,13),'D1':(25.3,21.5),'D3':(57.5,10),'R1':(52,10)}
u=lambda:str(uuid.uuid4());KOK=u()
def sema():
    L={};G=[];bay=[]
    for ref,(lib,n,deg,kil,x,y,*_,ag) in K.items():
        s=L.setdefault(f'{lib}:{n}',sembol(lib,n));P=pinler(s);x=round(x/2.54)*2.54;y=round(y/2.54)*2.54
        dy=max(abs(p[1]) for p in P.values())+(6 if len(P)<4 else 4)
        a0=[p[2] for p in P.values()];yat=len(P)==2 and set(a0)<={0,180} and len(set(a0))==2
        if len(P)==2 and not yat:RX,RY,VX,VY,J=x+5,y-1.5,x+5,y+1.5,'(justify left)'
        elif yat:RX,RY,VX,VY,J=x,y-7,x,y-4.5,''
        else:
            sag=max(p[0] for p in P.values())
            RX,RY,VX,VY,J=(x+4,y-dy-1,x+4,y+dy+1,'(justify left)')
        g=f'(symbol (lib_id "{lib}:{n}") (at {x:.2f} {y:.2f} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {u()})\n (property "Reference" "{ref}" (at {RX:.2f} {RY:.2f} 0) (effects (font (size 1.6 1.6)) {J}))\n (property "Value" "{deg}" (at {VX:.2f} {VY:.2f} 0) (effects (font (size 1.27 1.27)) {J}))\n (property "Footprint" "{kil}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))\n'
        for p in P:g+=f' (pin "{p}" (uuid {u()}))\n'
        G.append(g+f' (instances (project "{AD}" (path "/{KOK}" (reference "{ref}") (unit 1)))))')
        gor=set()
        for p,(px,py,a) in P.items():
            X,Y=x+px,y-py
            if (X,Y) in gor:continue
            if p in ag:
                gor.add((X,Y));r={0:180,180:0,90:270,270:90}[a];ex,ey={0:(-2.54,0),180:(2.54,0),90:(0,2.54),270:(0,-2.54)}[a]
                G.append(f'(wire (pts (xy {X:.2f} {Y:.2f}) (xy {X+ex:.2f} {Y+ey:.2f})) (stroke (width 0) (type default)) (uuid {u()}))')
                G.append(f'(global_label "{ag[p]}" (shape passive) (at {X+ex:.2f} {Y+ey:.2f} {r}) (effects (font (size 1.27 1.27)) (justify {"right" if r in(180,270) else "left"})) (uuid {u()}))')
            else:G.append(f'(no_connect (at {X:.2f} {Y:.2f}) (uuid {u()}))')
    for t,x,y,s in [('KURT-IO  Sensör ve eğim kartı',15,14,4),('1. Besleme: 24 V girişi 3,3 V olur',30,22,2),('2. Mikrodenetleyici',95,85,2),('3. RS-485: ölçümleri bilgisayara yollar',165,85,2),('4. Eğim sensörü: robot ters döndü mü?',165,138,2),('5. Geiger tüpü darbe girişi',30,162,2),('Tasarım: Selçuk Dikici',15,203,2)]:G.append(f'(text "{t}" (at {x} {y} 0) (effects (font (size {s} {s}) bold) (justify left)) (uuid {u()}))')
    open(AD+'.kicad_sch','w').write(f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {KOK})\n(paper "A4")\n(title_block (title "KURT-IO sensör kartı") (date "2026-12-29") (rev "1") (company "KURT 1625"))\n(lib_symbols\n'+'\n'.join(L.values())+'\n)\n'+'\n'.join(G)+f'\n(sheet_instances (path "/" (page "1")))\n)\n')
def kart():
    import pcbnew as pb
    b=pb.NewBoard(AD+'.kicad_pcb');mm=pb.FromMM;v=lambda x,y:pb.VECTOR2I(mm(100+x),mm(80+y))
    d=b.GetDesignSettings();d.m_TrackMinWidth=mm(.2);d.m_MinClearance=mm(.15);d.m_CopperEdgeClearance=mm(.4)
    nc=d.m_NetSettings.m_DefaultNetClass;nc.SetClearance(mm(.15));nc.SetTrackWidth(mm(.25));nc.SetViaDiameter(mm(.8));nc.SetViaDrill(mm(.4))
    N={}
    for r,k in K.items():
        for a in k[-1].values():
            if a not in N:n=pb.NETINFO_ITEM(b,a);b.Add(n);N[a]=n
    for r,(lib,n,deg,kil,_,_,x,y,a,ag) in K.items():
        l,f=kil.split(':');F=pb.FootprintLoad(f'/usr/share/kicad/footprints/{l}.pretty',f);F.SetReference(r);F.SetValue(deg);F.SetOrientationDegrees(a);F.SetPosition(v(x,y));F.SetFPIDAsString(kil);b.Add(F)
        # ortala
        q=F.GetBoundingBox(False,False).Centre() if not r.startswith('J') and r!='U2' else None
        for p in F.Pads():
            if p.GetNumber() in ag:p.SetNet(N[ag[p.GetNumber()]])
        F.Value().SetVisible(False)
        if r in RP:F.Reference().SetPosition(v(*RP[r]))
        F.Reference().SetTextSize(pb.VECTOR2I(mm(.9),mm(.9)));F.Reference().SetTextThickness(mm(.14))
    W,H=68,48
    for i,(x,y) in enumerate(((3.5,3.5),(W-3.5,3.5),(3.5,H-3.5),(W-3.5,H-3.5))):
        F=pb.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty','MountingHole_3.2mm_M3');F.SetReference(f'H{i+1}');F.Reference().SetVisible(False);F.Value().SetVisible(False);F.SetPosition(v(x,y));b.Add(F)
    s=pb.PCB_SHAPE(b);s.SetShape(pb.SHAPE_T_RECT);s.SetStart(v(0,0));s.SetEnd(v(W,H));s.SetLayer(pb.Edge_Cuts);s.SetWidth(mm(.1));b.Add(s)
    for t,x,y,z,l in (('KURT-IO v1',15,45.7,1.3,pb.F_SilkS),('+24V',15.2,12,.9,pb.F_SilkS),('-',14.2,18,1.2,pb.F_SilkS),('A',14.3,26,1,pb.F_SilkS),('B',14.3,31.1,1,pb.F_SilkS),('G',14.3,36.2,1,pb.F_SilkS),('GEIGER',58.5,38.6,1,pb.F_SilkS),('Tasarim: Selcuk Dikici',34,44.5,1.2,pb.B_SilkS)):
        T=pb.PCB_TEXT(b);T.SetText(t);T.SetPosition(v(x,y));T.SetLayer(l);T.SetTextSize(pb.VECTOR2I(mm(z),mm(z)));T.SetTextThickness(mm(z*.15));T.SetMirrored(l==pb.B_SilkS);b.Add(T)
    # arkaya kurt logosu
    P=json.load(open('/home/claude/kurt/logo/kurt.json'));sc=.07;cx,cy=34,24
    for k,p in P.items():
        if k in('kulak_ve_yuz',):continue
        for sg in(1,-1):
            q=pb.PCB_SHAPE(b);q.SetShape(pb.SHAPE_T_POLY);q.SetPolyPoints([v(cx+sg*sc*x,cy-sc*y) for x,y in p]);q.SetFilled(True);q.SetWidth(0);q.SetLayer(pb.B_SilkS);b.Add(q)
    q=pb.PCB_SHAPE(b);q.SetShape(pb.SHAPE_T_POLY);e=P['kulak_ve_yuz'];q.SetPolyPoints([v(cx+sc*x,cy-sc*y) for x,y in e]+[v(cx-sc*x,cy-sc*y) for x,y in reversed(e)]);q.SetFilled(False);q.SetWidth(mm(.25));q.SetLayer(pb.B_SilkS);b.Add(q)
    pb.SaveBoard(AD+'.kicad_pcb',b);return b
if __name__=='__main__':
    sema();kart()
