"""KURT-IO ve robot malzeme listelerini yazar."""
import csv,re,glob,collections
from uret import K
U={'R-78HB3.3-0.5':'RECOM','ATmega328P-AU':'Microchip','SP3485EN':'MaxLinear','LIS3DH eğim':'STMicroelectronics','MMBT3904':'onsemi veya eşdeğeri','SMBJ33CA':'Littelfuse veya eşdeğeri','SS16':'Vishay veya eşdeğeri'}
G=collections.OrderedDict()
for r,k in sorted(K.items(),key=lambda a:(a[0][0],int(a[0][1:]))):G.setdefault((k[2],k[3].split(':')[1]),[]).append(r)
with open('uretim/malzeme_listesi.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['Yerler','Adet','Değer / ürün','Kılıf','Üretici'])
    for (d,q),r in G.items():w.writerow([' '.join(r),len(r),d,q,U.get(d,'genel')])
P='/home/claude/cad-8a9e/project/';A=open(P+'main.asm.txt').read();n=collections.Counter()
for m in re.finditer(r'use \w+ = part\("([\w]+)\.part"([^)]*)\)',A):
    c=re.search(r'copies: (\d+)',m[2]);n[m[1]]+=int(c[1]) if c else 1
S=[]
for a,c in n.items():
    t=open(P+a+'.part.txt').read();ad=re.search(r'part "([^"]+)"',t)[1];d=re.search(r'designation "([^"]*)"',t);m=re.search(r'material "([^"]+)"',t);y=re.search(r'made by ([^\n]+)',t)
    S.append(['Satın alınır' if d else 'Üretilir',ad,c,(d[1] if d and '{' not in d[1] else '') or (m[1] if m else ''),''])
S.sort(key=lambda s:(s[0],s[1]))
with open('/home/claude/kurt/robot_3b/robot_malzeme_listesi.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['Tür','Parça','Adet','Özellik / malzeme']);[w.writerow(s[:4]) for s in S]
print(len(G),len(S),sum(s[2] for s in S))
