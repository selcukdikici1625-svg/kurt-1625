import sys;sys.path.insert(0,'/home/claude/kurt/uretec')
from gk import *
A=[]
def dur(p):A.append(p.son())
# --- gövde içi
p=Pr('battery','LiFePO4 batarya 48 V 100 Ah',"#1f6fc4",kg=42,des='LiFePO4 51,2 V 100 Ah, BMS, CAN, IP65, 440 x 380 x 220 mm');p.box(-220,-190,144,220,190,364,12);p.box(150,-170,364,190,-130,376,6,renk="#c8102e");p.box(-190,-170,364,-150,-130,376,6,renk=KOY);dur(p)
p=Pr('strap','Batarya kelepçesi',MET,'"304 stainless"',yap='laser then bend',alt='waterjet, material "304 stainless"')
for y in(0,):
    p.sk(f'xz({f(y+15)})',f'polygon([[{f(-254)}, 144 mm], [-223 mm, 144 mm], [-223 mm, 366.5 mm], [223 mm, 366.5 mm], [223 mm, 144 mm], [254 mm, 144 mm], [254 mm, 147 mm], [226 mm, 147 mm], [226 mm, 369.5 mm], [-226 mm, 369.5 mm], [-226 mm, 147 mm], [-254 mm, 147 mm]])',30)
p.fr('tb',[0,0,147],[0,0,1],[1,0,0])
p('holes = hole(tb, at: [[-240 mm, 0], [240 mm, 0]], d: 11 mm, depth: 3 mm)');p.fr('o',[0,0,0],[0,0,1],[0,1,0]);p.son(False)
p=Pr('motor','Redüktörlü cer motoru',KOY,kg=11,des='48 V BLDC 750 W + planet redüktör i=50, 60 d/dk, 180 Nm, elektromanyetik frenli, IP67');p.box(249,485,205,257.5,595,315,4,renk=MET);p.cyl('x',540,260,100,110,249);p.cyl('x',540,260,112,12,110);p.cyl('x',540,260,35.6,158,260,fn='cut');dur(p)
p=Pr('ipc','Endüstriyel bilgisayar (Debian)',KOY,kg=1.3,des='Fansız endüstriyel PC, Atom x6425E, 9-48 V DC, -40..70 C, 2x GbE, 4x COM, CAN, TPM 2.0, SPI flashta kalıcı BIOS şifresi')
p.box(330,-206,431,453,26,435,6);p.box(330,-180,434.8,453,0,470,4);p.sk('xy(470 mm)','repeat(rect(5 mm, 172 mm), at: ['+', '.join(f'[{f(338+i*10.7)}, -90 mm]' for i in range(11))+'])',14,ad='kanat');dur(p)
p=Pr('hf_radio','HF telsiz 100 W',KOY,kg=3.2,des='HF alıcı-verici 1,6-30 MHz, 100 W, SSB veri kipi, Hamlib uyumlu, 13,8 V');p.box(275,45,431,470,330,436,4);p.box(290,55,435,460,315,520,6);p.sk('xz(55 mm)','rect(150 mm, 66 mm, center: [375 mm, 478 mm], corner: 4 mm)',3,renk="#22303c");p.cyl('y',430,478,22,52,60,renk=SAR);dur(p)
p=Pr('panel','Güvenlik PLC ve elektrik panosu',MET,kg=6.5,des='DIN ray panosu: güvenlik PLC (PL e), 63 A Class T sigorta, B10 kesiciler, 48/24 V ve 48/13,8 V dönüştürücü, kontaktör')
p.box(-470,-310,431,-285,310,435,6)
for x in(-440,-340):p.box(x-17,-300,435,x+17,300,442,0)
for i,(y0,y1,c) in enumerate([(-290,-190,SAR),(-184,-94,KOY),(-88,-34,KOY),(-28,26,GRI),(32,122,KOY),(128,290,MET)]):p.box(-478,y0,442,-402,y1,524,3,renk=c)
for i in range(8):p.box(-378,-290+i*36,442,-302,-256+i*36,506,2,renk=GRI if i%2 else MET)
p.box(-378,10,442,-302,290,500,3,renk=KOY);dur(p)
p=Pr('io_card','KURT-IO kartı ve kutusu',PET,kg=.35,des='KURT-IO sensör kartı, alüminyum kutuda, IP54');p.box(-450,492,423.2,-310,592,455,5);p.box(-440,502,455,-320,582,456,3,renk=SAR);dur(p)
# --- ters dönme
p=Pr('act','Doğrultma pistonu gövdesi',KOY,kg=5.5,des='48 V elektrikli silindir 15 kN, strok 160 mm, kendinden kilitli, IP66')
p.sk('xz(12 mm)','slot(from: [0, 0], to: [30 mm, 0], width: 34 mm) - circle(d: 16.2 mm)',24);p.cyl('x',0,0,42,26,268);p.box(26,-30,-22.4,106,30,22.4,6)
p.cyl('x',0,0,30.4,90,270,fn='cut')
p.fr('pin',[0,0,0],[0,-1,0],[1,0,0]);p.fr('out',[268,0,0],[1,0,0],[0,1,0]);p.son(False)
p=Pr('act_rod','Doğrultma pistonu mili',MET,'"304 stainless"',des='');p.cyl('z',0,0,30,-172,150);p.sk('xz(12 mm)','slot(from: [0, 144 mm], to: [0, 172 mm], width: 32 mm) - circle(d: 16.2 mm, center: [0, 172 mm])',24);p.fr('base',[0,0,0],[0,0,1],[0,1,0]);p.fr('pin',[0,0,172],[0,1,0],[1,0,0]);p.son(False)
for sd,sg in(('r',1),('l',-1)):
    p=Pr(f'right_arm_{sd}','Doğrultma kolu ve yan koruma ('+('sağ' if sg>0 else 'sol')+')',SAR,ST,yap='laser then bend then weld then coat',alt='machine, material "7075-T6"')
    p.not_('why: menteşe altta, itme ucu üstte olmalı; tersi robotu doğrultmak yerine iyice devirir')
    X=lambda v:f(sg*v)
    leg=f'slot(from: [0, 0], to: [{X(80)}, 245 mm], width: 56 mm, end_width: 44 mm) + slot(from: [0, 0], to: [{X(-10)}, 88 mm], width: 40 mm, end_width: 36 mm) - circle(d: 16.2 mm) - circle(d: 15.6 mm, center: [{X(-10)}, 88 mm])'
    for i,y in enumerate((-462,-418,418,462)):p.sk(f'xz({f(y+6)})',leg,12,ad=f'yanak_{i}')
    p.sk('xz(468 mm)',f'rect(40 mm, 40 mm, center: [{X(80)}, 245 mm], corner: 6 mm) - rect(30 mm, 30 mm, center: [{X(80)}, 245 mm], corner: 3 mm)',936,ad='itme_borusu')
    for y in(-440,440):
        a,b=sorted((sg*44,sg*66));p.box(a,y-16.2,130,b,y+16.2,205,2);p.cyl('y',sg*-10,88,16,y-22,y+22,renk=MET)
    a,d=(99,'') if sg>0 else(-99,', down: true')
    p.sk(f'yz({f(a)})','rect(828 mm, 56 mm, center: [0, 235 mm], corner: 8 mm)',4,ad='levha',ex=d)
    if sg>0:p.sk('yz(103 mm)','text("ELİNİZİ SOKMAYIN", height: 26 mm, font: bold, at: [0, 222 mm], align: center)',.6,ad='yazi',renk="#22303c")
    else:p.fr('yz_sol',[-103,0,0],[-1,0,0],[0,-1,0]);p.sk('yz_sol','text("ELİNİZİ SOKMAYIN", height: 26 mm, font: bold, at: [0, 222 mm], align: center)',.6,ad='yazi',renk="#22303c")
    p.fr('hinge',[0,0,0],[0,sg,0],[1,0,0]);p.fr('push_a',[sg*-10,-440,88],[0,1,0],[1,0,0]);p.fr('push_b',[sg*-10,440,88],[0,1,0],[1,0,0]);p.son(False)
p=Pr('arm_bracket','Doğrultma kolu menteşe braketi',PET,ST,yap='laser then weld then coat',alt='machine, material "S355"')
for d in(-34,34):p.sk(f'xz({f(d+4)})','polygon([[-29.8 mm, -70 mm], [-29.8 mm, -14 mm], [-14 mm, 22 mm], [16 mm, 22 mm], [24 mm, 0], [16 mm, -22 mm]])',8)
p.cyl('y',0,0,16,-42,42,renk=MET);p.fr('c',[0,0,0],[0,0,1],[1,0,0]);p.son(False)
p=Pr('act_base','Piston arka yatağı',GRI,AL,yap='laser then weld',alt='machine, material "6061-T6"')
for d in(-38,30):
    for a in(-1,1):p.box(min(a*42,a*78),d,424,max(a*42,a*78),d+8,498)
p.box(-290,-50,423.2,290,50,427.2,6)
for a in(-1,1):p.cyl('y',a*60,480,16,-34,34,renk=MET)
p.fr('o',[0,0,0],[0,0,1],[0,1,0]);p.son(False)
# --- çatı
p=Pr('roof_frame','Çatı çerçevesi',MET,T6,yap='saw then weld then coat',alt='machine, material "6061-T6"')
p.sk('xy(670 mm)','rect(980 mm, 900 mm, center: [0, 80 mm]) - rect(920 mm, 840 mm, center: [0, 80 mm])',30);
for x in(-160,160):p.box(x-15,-340,670,x+15,500,700)
p.box(-170,20,670,170,60,700)
for s in(1,-1):p.sk(f'yz({f(s*307-6)})','polygon([[480 mm, 670 mm], [530 mm, 670 mm], [521 mm, 614 mm], [505 mm, 607 mm], [489 mm, 614 mm]]) - circle(d: 12.2 mm, center: [505 mm, 622 mm])',12)
for s in(-14,14):p.sk(f'yz({f(s-4)})','polygon([[5 mm, 672 mm], [75 mm, 672 mm], [52 mm, 638 mm], [28 mm, 638 mm]]) - circle(d: 12.2 mm, center: [40 mm, 650 mm])',8)
p.fr('tilt',[0,505,622],[-1,0,0],[0,1,0]);p.fr('pin_f',[0,40,650],[1,0,0],[0,1,0])
p.fr('fold_r',[492,0,710],[0,-1,0],[1,0,0]);p.fr('fold_l',[-492,0,710],[0,-1,0],[-1,0,0]);dur(p)
def hucre(p,cx,cy,nx,ny,z,sx=108,sy=106):p.sk(f'xy({f(z)})',f'repeat(rect({f(sx-4)}, {f(sy-4)}, corner: 6 mm), at: grid(center: [{f(cx)}, {f(cy)}], count: [{nx}, {ny}], step: [{f(sx)}, {f(sy)}]))',.4,ad='hucre',renk="#16386b")
p=Pr('roof_glass','Orta güneş paneli 160 W',"#dfe4e8",kg=9.5,des='Cam-cam monokristal PV 980 x 900 mm, 160 W, 5 mm emniyet camı');p.box(-480,-370,700,480,530,706,8);hucre(p,0,80,8,8,706);dur(p)
p=Pr('wing','Katlanır güneş kanadı 120 W',"#dfe4e8",kg=6.2,des='Karbon sırtlı esnek monokristal PV 470 x 900 mm, 120 W');p.box(500,-370,700,968,530,712,10);hucre(p,733,80,4,8,712)
for y in(-300,80,460):p.sk(f'xz({f(y+20)})','circle(d: 7 mm, center: [492 mm, 710 mm]) + rect(12 mm, 3 mm, center: [498 mm, 710 mm])',40)
p.fr('fold',[492,0,710],[0,-1,0],[1,0,0]);dur(p)
# --- direk ve arka çember
p=Pr('mast','Sensör direği',GRI,T6,yap='saw then weld then coat',alt='machine, material "6061-T6"')
p.sk('xy(612 mm)','rect(180 mm, 150 mm, center: [0, -490 mm], corner: 10 mm)',10);p.sk('xy(622 mm)','circle(d: 60 mm, center: [0, -490 mm]) - circle(d: 48 mm, center: [0, -490 mm])',538)
for a in(1,-1):p.sk('xz(-486 mm)',f'polygon([[{f(a*28)}, 622 mm], [{f(a*82)}, 622 mm], [{f(a*82)}, 630 mm], [{f(a*34)}, 740 mm], [{f(a*28)}, 740 mm]])',8)
p.box(-190,-515,1158,190,-465,1172,8);p.box(-60,-525.5,952,60,-512,1048,4)
p.fr('ft',[0,0,622],[0,0,1],[1,0,0]);p('foot = hole(ft, at: [[-75 mm, -545 mm], [-75 mm, -435 mm], [75 mm, -545 mm], [75 mm, -435 mm]], d: 11 mm, depth: 10 mm)');p('frame seats = axis(foot, at: g1.top)');dur(p)
p=Pr('lidar','3B lidar',KOY,kg=.9,des='3B lidar 32 kanal, 120 m, 360 derece, IP67');p.cyl('z',0,-490,84,1172,1190);p.cyl('z',0,-490,103,1190,1246,renk="#22303c");p.cyl('z',0,-490,96,1246,1256);dur(p)
p=Pr('beacon','Tepe lambası',"#f07d1a",kg=.4,des='24 V LED tepe lambası + 95 dB siren, IP65');p.cyl('z',110,-490,64,1172,1186,renk=KOY);p.cyl('z',110,-490,58,1186,1240);dur(p)
p=Pr('camera','Stereo ve termal kamera',GRI,kg=1.1,des='Stereo derinlik kamerası + 320x240 termal kamera, ısıtmalı cam, IP67');p.box(-95,-575,958,95,-526,1042,10)
p.sk('xz(-575 mm)','rect(170 mm, 60 mm, center: [0, 1000 mm], corner: 12 mm)',1.5,renk="#22303c");p.sk('xz(-576.5 mm)','repeat(circle(d: 34 mm), at: [[-58 mm, 1000 mm], [0, 1000 mm], [58 mm, 1000 mm]])',4,renk=PET);dur(p)
p=Pr('hoop','Arka koruma çemberi',GRI,T6,yap='bend then weld then coat',alt='saw then weld, material "6061-T6"')
p.not_('why: direkle birlikte robotun sırt üstü dengede kalmasını zorlaştırır, yana yatırır')
p('ark = tube(along: [[-300 mm, 600 mm, 605 mm], [-300 mm, 610 mm, 1020 mm], [-90 mm, 610 mm, 1200 mm], [90 mm, 610 mm, 1200 mm], [300 mm, 610 mm, 1020 mm], [300 mm, 600 mm, 605 mm]], d: 38 mm, wall: 4 mm, bend: 90 mm)')
for s in(1,-1):p.box(s*300-22,560,604.2,s*300+22,628,612,6)
p.box(-40,570,1184,40,650,1222,8);dur(p)
p=Pr('gnss','RTK GNSS anteni',"#f7f8f8",kg=.35,des='RTK GNSS anten, L1/L2/L5, IP67');p.cyl('z',0,0,110,0,14);p('dom = loft_dummy') if 0 else None;p.sk('xy(14 mm)','circle(d: 150 mm)',34,ad='dom');p('kub = fillet(edges(dom.end, dom.sides), 26 mm)');p.fr('seat',[0,0,0],[0,0,1],[1,0,0]);p.son(False)
p=Pr('weather','Hava istasyonu',"#f7f8f8",kg=.5,des='Ultrasonik rüzgâr, yağmur, sıcaklık sensörü, IP66');p('ust = tube(along: [[322 mm, 610 mm, 960 mm], [372 mm, 610 mm, 960 mm], [372 mm, 610 mm, 1075 mm]], d: 20 mm, bend: 25 mm)')
for z in(1086,1100,1114,1128):p.cyl('z',372,610,76,z,z+7)
p.cyl('z',372,610,44,1070,1150);p.cyl('z',372,610,80,1150,1160);dur(p)
p=Pr('ant_868','868 MHz kumanda anteni',KOY,kg=.2,des='868 MHz 5 dBi çubuk anten, N tipi, IP67');p('kol = tube(along: [[-322 mm, 610 mm, 960 mm], [-372 mm, 610 mm, 960 mm], [-372 mm, 610 mm, 1070 mm]], d: 20 mm, bend: 25 mm)');p.cyl('z',-372,610,28,1066,1110);p.cyl('z',-372,610,18,1110,1470);dur(p)
# --- HF anten
p=Pr('hf_tuner','HF anten ayarlayıcı',PET,kg=2.4,des='Otomatik anten ayarlayıcı 1,8-30 MHz, 125 W, uzun tel/çubuk, IP67');p.box(300,669.2,440,480,745,590,10);p.box(310,745,452,470,751,578,2.5,renk=GRI);dur(p)
p=Pr('hf_whip','HF çubuk anten 2,5 m',KOY,kg=2.8,des='HF çubuk anten 2,5 m, yaylı taban, yatırma mafsalı, NVIS için yatık kullanılabilir')
p.cyl('z',390,707,70,590.5,612,renk=GRI);p.cyl('z',390,707,30,612,640);
for i in range(6):p.cyl('z',390,707,52,640+i*18,640+i*18+11)
p.cyl('z',390,707,30,640,760);p.cyl('z',390,707,22,760,1500);p.cyl('z',390,707,12,1500,3100);p.cyl('z',390,707,20,3100,3116,renk="#c8102e");dur(p)
# --- ön kol ve tarama
p=Pr('boom_mount','Tarama kolu braketi',PET,ST,yap='laser then weld then coat',alt='machine, material "S355"')
p.sk('xz(-612.4 mm)','rect(420 mm, 130 mm, center: [0, 322 mm], corner: 8 mm)',10,ad='pl')
for x in(-189,-141,141,189):p.sk(f'yz({f(x-4)})','polygon([[-620 mm, 270 mm], [-620 mm, 374 mm], [-690 mm, 350 mm], [-690 mm, 294 mm]]) - circle(d: 20.2 mm, center: [-668 mm, 322 mm])',8)
p('holes = hole(pl.front, at: [[-120 mm, 272 mm], [-120 mm, 372 mm], [-40 mm, 272 mm], [-40 mm, 372 mm], [40 mm, 272 mm], [40 mm, 372 mm], [120 mm, 272 mm], [120 mm, 372 mm]], d: 11 mm)') ;p('frame seats = axis(holes, at: pl.front)')
p.fr('pivot',[0,-668,322],[1,0,0],[0,1,0]);dur(p)
p=Pr('boom','Metalsiz tarama kolu',GRI,'"GFRP" (density: 1900 kg/m3)',yap='layup',alt='machine, material "GFRP"')
p.not_('why: metal kol mayın dedektörünü köreltir')
for x in(-165,165):p.cyl('x',-668,322,48,x-19,x+19);p(f'boru_{"a" if x<0 else "b"} = tube(along: [[{f(x)}, -676 mm, 322 mm], [{f(x)}, -760 mm, 300 mm], [{f(x)}, -940 mm, 130 mm], [{f(x)}, -1010 mm, 122 mm]], d: 36 mm, bend: 60 mm)');p.box(x-45,-1050,88.4,x+45,-960,100,8);p.box(x-12,-1020,100,x+12,-990,120)
p('kopru = tube(along: [[-165 mm, -800 mm, 262.2 mm], [165 mm, -800 mm, 262.2 mm]], d: 30 mm)')
p.fr('pivot',[0,-668,322],[1,0,0],[0,1,0]);p.fr('ft',[0,0,100],[0,0,1],[1,0,0]);D='[-197 mm, -1038 mm], [-197 mm, -972 mm], [-133 mm, -1038 mm], [-133 mm, -972 mm], [133 mm, -1038 mm], [133 mm, -972 mm], [197 mm, -1038 mm], [197 mm, -972 mm]'
p(f'foot = hole(ft, at: [{D}], d: 8.6 mm, depth: 12 mm)');p('frame head = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, 1, 0])');dur(p)
p=Pr('sensor_head','Zemin tarama teknesi',GRI,HD,yap='cnc_router',alt='print(process: "SLS"), material "PA12"')
p.sk('xy(40 mm)','rect(1080 mm, 250 mm, center: [0, -1010 mm], corner: 40 mm)',42,ad='tekne');p('ic_kenar = shell(open: tekne.end, wall: 9 mm)');
for x in(-165,165):p.box(x-45,-1050,48,x+45,-960,82,8)
for i,x in enumerate((-390,0,390)):p.fr(f'c{i}',[x,0,0],[0,0,1],[0,1,0])
dur(p)
p=Pr('sensor_lid','Zemin tarama kapağı',GRI,HD,yap='cnc_router',alt='laser, material "HDPE"');p.sk('xy(82.2 mm)','rect(1080 mm, 250 mm, center: [0, -1010 mm], corner: 40 mm)',6,ad='kapak');p.sk('xy(88.2 mm)','repeat(circle(d: 214 mm), at: [[-370 mm, -1010 mm], [0, -1010 mm], [370 mm, -1010 mm]]) - repeat(circle(d: 200 mm), at: [[-370 mm, -1010 mm], [0, -1010 mm], [370 mm, -1010 mm]])',.5,ad='halka',renk=PET)
p(f'vida = hole(kapak.top, at: [{D}], d: 8.6 mm)');dur(p)
p=Pr('coils','Metal dedektör bobinleri',"#b87333",kg=.6,des='Darbe endüksiyonlu bobin Ø200 mm');p.sk('xy(50 mm)','circle(d: 200 mm, center: [0, -1010 mm]) - circle(d: 176 mm, center: [0, -1010 mm])',14);p.fr('o',[0,0,0],[0,0,1],[0,1,0]);p.son(False)
p=Pr('gpr','Yere nüfuz eden radar',SAR,kg=2.6,des='Yer radarı 900 MHz, 220 x 150 x 80 mm, IP67');p.box(-85,-1085,89,85,-1050,150,6) ;p.box(-85,-1050,100,85,-905,150,6);dur(p)
p=Pr('gamma','Gama spektrometresi',"#f07d1a",kg=1.6,des='NaI(Tl) 2x2 inç + GM tüp, 0,01 µSv/h - 1 Sv/h, IP67');p.cyl('z',0,-852,64,172,352);p.cyl('z',0,-800,30.4,170,354,fn='cut') if 0 else None;p.sk('xy(236 mm)','rect(70 mm, 30 mm, center: [0, -830 mm]) - circle(d: 31 mm, center: [0, -800 mm])',52,renk=KOY) ;dur(p)
p=Pr('gas','Gaz ve parçacık örnekleyici',PET,kg=1.1,des='PID + elektrokimyasal gaz + aerosol sayacı, pompalı, IP54');p.box(230,-1060,89,330,-960,165,10);p.sk('xz(-1060 mm)','repeat(circle(d: 9 mm), at: grid(center: [280 mm, 128 mm], count: [4, 3], step: [20 mm, 18 mm]))',2,renk=KOY);dur(p)
p=Pr('bumper_front','Ön temas tamponu',SAR,'"PU foam" (density: 160 kg/m3)',des='Basınca duyarlı güvenlik tamponu, metalsiz, 60 mm derin, 2 NC, PL d');p.sk('xy(38 mm)','rect(1200 mm, 200 mm, center: [0, -1100 mm], corner: 60 mm) - rect(1081 mm, 260 mm, center: [0, -1005 mm], corner: 40 mm)',46);dur(p)
p=Pr('bumper_rear','Arka temas tamponu',SAR,kg=1.4,des='Basınca duyarlı güvenlik tamponu 60 mm derin, 960 mm, 2 NC, PL d');p.box(-480,800,310,480,860,370,12);dur(p)
p=Pr('bumper_bar','Arka tampon taşıyıcısı',PET,T6,yap='laser then saw then weld then coat',alt='machine, material "6061-T6"');p.box(-470,772,320,470,799.8,360,3)
for s in(1,-1):
    p.box(s*150-40,612.4,292,s*150+40,622,384,4);
    for d in(-26,18):p.sk(f'yz({f(s*150+d)})','polygon([[622 mm, 296 mm], [622 mm, 380 mm], [772 mm, 358 mm], [772 mm, 322 mm]])',8)
p.fr('ft',[0,622,0],[0,1,0],[-1,0,0]);p('holes = hole(ft, at: [[-168 mm, 300 mm], [-168 mm, 376 mm], [-132 mm, 300 mm], [-132 mm, 376 mm], [132 mm, 300 mm], [132 mm, 376 mm], [168 mm, 300 mm], [168 mm, 376 mm]], d: 9 mm, depth: 9.6 mm)')
dur(p)
p=Pr('flag_box','İşaret bayrağı dağıtıcısı',"#f07d1a",kg=2.2,des='20 adet işaret bayrağı, yayla değil ağırlıkla bırakır, 24 V kilit');p.box(-290,663.2,428,-180,755,560,8);p.box(-275,680,404,-195,740,428,4,renk=KOY);dur(p)
p=Pr('charge','Otomatik şarj kontağı',KOY,kg=1.2,des='Otonom şarj kontağı 48 V 40 A, enerjisiz yaklaşır');p.box(30,663.2,428,170,690,500,6);p.sk('xz(700 mm)','repeat(rect(24 mm, 44 mm, corner: 4 mm), at: [[70 mm, 464 mm], [130 mm, 464 mm]])',10,renk="#b87333");dur(p)
p=Pr('estop_box','Acil durdurma düğmesi',SAR,kg=.35,des='Acil stop Ø40 mantar, kutulu, IP67, 2 NC');p.sk('xy','rect(76 mm, 76 mm, corner: 8 mm)',52);p.sk('xy(52 mm)','circle(d: 24 mm)',10,renk=KOY);p.sk('xy(62 mm)','circle(d: 42 mm)',16,ad='mantar',renk="#c8102e");p.fr('seat',[0,0,0],[0,0,1],[1,0,0]);p.son(False)
p=Pr('isolator','Kilitlenebilir ana şalter',KOY,kg=.5,des='Batarya ana şalteri 48 V DC 250 A, asma kilit delikli, IP67');p.cyl('y',135,535,46,600,661);p.sk('xz(668 mm)','rect(64 mm, 64 mm, center: [135 mm, 535 mm], corner: 6 mm)',7.8);p.sk('xz(690 mm)','rect(14 mm, 46 mm, center: [135 mm, 535 mm], corner: 5 mm)',22,renk="#c8102e")
dur(p)
p=Pr('nameplate','Ad plakası ve kurt logosu',PET,'"304 stainless"',yap='laser then engrave',alt='cnc_router, material "304 stainless"');p.sk('xz(662 mm)','rect(200 mm, 86 mm, center: [-60 mm, 513 mm], corner: 6 mm)',1.8) if 0 else p.sk('xz(662 mm)','rect(190 mm, 78 mm, center: [-55 mm, 545 mm], corner: 6 mm)',1.8);p.s2=1
# arka yüz +y'ye bakar: aynalanmış metin için çerçeve
p.fr('yz_arka',[-55,662,545],[0,1,0],[-1,0,0])
s=66/202
for i,(k,v) in enumerate(K.items()):
    c=dict(kulak_ve_yuz="#ffffff",kulak_ic=SAR,goz=SAR).get(k,PET);pg=lambda q:'polygon(['+', '.join(f'[{f(-58+q*s*x)}, {f(s*(y+3))}]' for x,y in v)+'])';p.sk('yz_arka',pg(1)+' + '+pg(-1),.4+(.3 if i else 0),ad='logo_'+k,renk=c)
p.sk('yz_arka','text("KURT 1625", height: 17 mm, font: bold, at: [28 mm, 6 mm], align: center) + text("Tasarım: Selçuk Dikici", height: 6 mm, font: sans, at: [28 mm, -12 mm], align: center) + text("SİLAHSIZDIR", height: 7 mm, font: sans, at: [28 mm, -26 mm], align: center)',.5,ad='yazi',renk="#ffffff");dur(p)
p=Pr('sonar','Ultrasonik sensör',KOY,kg=.12,des='Ultrasonik mesafe sensörü M30, 0,2-4 m, IP67');p.sk('xy(-30 mm)','circle(d: 26 mm)',30) ;p.sk('xy','circle(d: 40 mm)',10);p.sk('xy(10 mm)','circle(d: 28 mm)',2,renk=SAR);p.fr('seat',[0,0,0],[0,0,1],[1,0,0]);p.son(False)
p=Pr('radio_stop','Kablosuz stop ve kumanda alıcısı',SAR,kg=.5,des='868 MHz kumanda alıcısı, 2 NC güvenlik rölesi, PL e, sinyal kesilince 0,5 s içinde açar');p.box(-420,555,604,-300,625,650,8) if 0 else p.box(-430,565,604,-350,640,650,8);p.cyl('z',-390,600,12,650,651.5,renk="#2fae5f");dur(p)
# kapılara logo
for sd,ax,s0 in(('right','yz(508.2 mm)',1),('left','yz(-508.2 mm)',-1)):
    t=open(P+f'door_{sd}.part.txt').read()
    if 'logo_' not in t:
        q=Pr('x','x','#fff');q.l=[];s=84/202
        for i,(k,v) in enumerate(K.items()):
            c=dict(kulak_ve_yuz="#ffffff",kulak_ic=SAR,goz=SAR).get(k,PET);pg=lambda g:'polygon(['+', '.join(f'[{f(-245*s0+g*s*x)}, {f(511.5+s*(y+3))}]' for x,y in v)+'])'
            q.sk(ax,pg(1)+' + '+pg(-1),.5+(.3 if i else 0),ad='logo_'+k,ex='' if s0>0 else ', down: true',renk=c)
        t=t.replace('  // Çeyrek tur kilitler','  // Kurt logosu\n'+'\n'.join(q.l)+'\n  // Çeyrek tur kilitler');open(P+f'door_{sd}.part.txt','w').write(t)
import shutil
for n in('screw',):shutil.copy('/home/claude/cad-975f/project/screw.part.txt',P)
t=open('/home/claude/cad-975f/project/lifting_eye.part.txt').read().replace('M10 x 17','M12 x 20').replace('230 kg','340 kg').replace('170 kg','240 kg').replace('Kaldırma halkası M10','Kaldırma halkası M12').replace('s = circle(d: 10 mm)','s = circle(d: 12 mm)').replace('extrude(shank_sk, 17 mm','extrude(shank_sk, 20 mm');open(P+'lifting_eye.part.txt','w').write(t)
json.dump(A,open('/tmp/A.json','w'));print(len(A),A)

t=open(P+'body.part.txt').read()
if 'arm_slots' not in t:
    t=t.replace('  frame o = place(','  // Doğrultma pistonlarının körüklü geçişi ve ultrasonik sensör delikleri\n  sketch arm_slot_sk on yz(-510 mm) { s = repeat(rect(44 mm, 128 mm, corner: 8 mm), at: [[-440 mm, 494 mm], [440 mm, 494 mm]]) }\n  arm_slots = cut(arm_slot_sk, depth: 1020 mm)\n  sketch son_sk on yz(-510 mm) { s = repeat(circle(d: 27 mm), at: [[-560 mm, 480 mm], [560 mm, 480 mm]]) }\n  sonar_side = cut(son_sk, depth: 1020 mm)\n  sketch son_f_sk on xz(650 mm) { s = repeat(circle(d: 27 mm), at: [[-400 mm, 540 mm], [0, 560 mm], [400 mm, 540 mm]]) }\n  sonar_front = cut(son_f_sk, depth: 20 mm, from: 0 mm)\n  sketch son_b_sk on xz(670 mm) { s = circle(d: 27 mm, center: [-350 mm, 520 mm]) }\n  sonar_back = cut(son_b_sk, depth: 20 mm)\n  frame o = place(',1).replace('depth: 20 mm, from: 0 mm','depth: 20 mm');open(P+'body.part.txt','w').write(t)
