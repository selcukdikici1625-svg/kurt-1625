import pcbnew as pb,subprocess,os,sys
A='kurt_io.kicad_pcb';b=pb.LoadBoard(A)
if sys.argv[1]=='dsn':
    print(pb.ExportSpecctraDSN(b,'/tmp/k/k.dsn'))
else:
    mm=pb.FromMM;import re
    t=open('/tmp/k/k.ses').read();r=float(re.search(r'\(resolution um (\d+)\)',t)[1]);t=t[t.index('(network_out'):];n1=n2=0;K=lambda x:int(round(float(x)/r*1000))
    for bl in re.split(r'\n\s*\(net ',t)[1:]:
        ad=re.match(r'"?([^"\s)]+)"?',bl)[1];net=b.FindNet(ad)
        for l,w,p in re.findall(r'\(path (\S+) ([\d.]+)\s+([-\d.\s]+)\)',bl):
            q=p.split();q=[(K(q[i]),-K(q[i+1])) for i in range(0,len(q),2)]
            for a,c in zip(q,q[1:]):
                T=pb.PCB_TRACK(b);T.SetStart(pb.VECTOR2I(*a));T.SetEnd(pb.VECTOR2I(*c));T.SetWidth(K(w));T.SetLayer(b.GetLayerID(l));T.SetNet(net);b.Add(T);n1+=1
        for x,y in re.findall(r'\(via "?[^"\s]+"? ([-\d.]+) ([-\d.]+)',bl):
            V=pb.PCB_VIA(b);V.SetPosition(pb.VECTOR2I(K(x),-K(y)));V.SetWidth(mm(.8));V.SetDrill(mm(.4));V.SetNet(net);b.Add(V);n2+=1
    print('yol',n1,'via',n2)
    g=b.FindNet('GND').GetNetCode()
    for l in(pb.F_Cu,pb.B_Cu):
        z=pb.ZONE(b);z.SetLayer(l);z.SetNetCode(g);o=z.Outline();o.NewOutline()
        for x,y in((100.5,80.5),(167.5,80.5),(167.5,127.5),(100.5,127.5)):o.Append(mm(x),mm(y))
        z.SetLocalClearance(mm(.2));z.SetMinThickness(mm(.25));z.SetThermalReliefGap(mm(.3));z.SetThermalReliefSpokeWidth(mm(.4));z.SetAssignedPriority(0);b.Add(z)
    pb.ZONE_FILLER(b).Fill(b.Zones());pb.SaveBoard(A,b);b.BuildConnectivity();print('baglanmayan',b.GetConnectivity().GetUnconnectedCount(True) if hasattr(b.GetConnectivity(),'GetUnconnectedCount') else '?')
    pb.WriteDRCReport(b,'/tmp/k/drc.rpt',pb.EDA_UNITS_MILLIMETRES,True)
