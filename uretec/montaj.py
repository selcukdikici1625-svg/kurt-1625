import json,sys
sys.path.insert(0,'/home/claude/kurt/uretec');from gk import P,f
A=json.load(open('/tmp/A.json'));U=[];J=[];F=[]
use=lambda n,p=None,ek='':U.append(f'  use {n} = part("{p or n}.part"{", "+ek if ek else ""})')
jn=lambda n,k,a,b,ek='':J.append(f'  joint {n} = {k}({a}, {b}, same_way: true{", "+ek if ek else ""})')
fr=lambda n,o,z,x:J.append(f'  frame {n} = place(origin: [{", ".join(f(v) if v else "0" for v in o)}], z: {z}, x: {x})')
use('hull')
for n in('body','cover'):use(n);jn('j_'+n,'fixed','hull.o' if n=='body' else 'body.o',n+'.o')
for i,y in enumerate((-80,80)):fr(f'sp{i}',[0,y,0],'[0, 0, 1]','[0, 1, 0]');use(f'strap{i}','strap');jn(f'j_strap{i}','fixed',f'sp{i}',f'strap{i}.o')
for i,y in enumerate((-440,440)):fr(f'yb{i}',[0,y,0],'[0, 0, 1]','[0, 1, 0]');use(f'act_base{i}','act_base');jn(f'j_act_base{i}','fixed',f'yb{i}',f'act_base{i}.o')
for i,(a,y) in enumerate(((1,-440),(1,440),(-1,-440),(-1,440))):fr(f'mb{i}',[530*a,y,430],'[0, 0, -1]',f'[{a}, 0, 0]');use(f'bracket{i}','arm_bracket');jn(f'j_bracket{i}','fixed',f'mb{i}',f'bracket{i}.c')
sabit=[a for a in A if a not in('roof_frame','roof_glass','wing','boom','sensor_head','sensor_lid','coils','gpr','gamma','gas','bumper_front','motor')]
for a in sabit:use(a);jn('j_'+a,'fixed','hull.o',a+'.o')
for s,m in(('r',''),('l','mirror: yz')):
    use('motor_'+s,'motor',m);jn('j_motor_'+s,'fixed','hull.o',f'motor_{s}.o')
    use('frame_'+s,'side_frame',m);jn('j_frame_'+s,'fixed','hull.o',f'frame_{s}.o')
    use('track_'+s,'track',m);jn('j_track_'+s,'fixed',f'frame_{s}.o',f'track_{s}.o')
    sg=1 if s=='r' else -1;Z='[1, 0, 0]' if sg>0 else '[-1, 0, 0]';X='[0, 1, 0]'
    fr('sp_'+s,[410*sg,540,260],Z,X)
    use('sprocket_'+s,'sprocket',m);J.append(f'  joint drive_{s} = revolute(sp_{s}, sprocket_{s}.ax, same_way: true)')
    use('shaft_'+s,'drive_shaft',m);jn('j_shaft_'+s,'fixed',f'sprocket_{s}.ax',f'shaft_{s}.ax');use('scap_'+s,'end_cap',m);jn('j_scap_'+s,'fixed',f'sprocket_{s}.cap',f'scap_{s}.ax')
    fr('id_'+s,[410*sg,-552.658,260],Z,X);use('iaxle_'+s,'idler_axle',m);jn('j_iaxle_'+s,'fixed','id_'+s,f'iaxle_{s}.ax')
    for w,ex in(('a',True),('b',False)):
        use(f'idler_{w}{s}','idler_wheel',m);J.append(f'  joint idle_{w}{s} = revolute(id_{s}, idler_{w}{s}.ax'+(', same_way: true' if ex else '')+f', follows: drive_{s}, ratio: {1 if ex else -1})')
        use(f'icap_{w}{s}','end_cap',m);jn(f'j_icap_{w}{s}','fixed',f'iaxle_{s}.{"right" if ex else "left"}',f'icap_{w}{s}.ax')
    fr('tb_'+s,[410*sg,-490.9,260],Z,X);use('tbolt_'+s,'tension_bolt',m);jn('j_tbolt_'+s,'fixed','tb_'+s,f'tbolt_{s}.ax')
    for i,y in enumerate((-320,0,320)):
        k=f'{s}{i}';fr('bp_'+k,[410*sg,y,200],Z,X);use('tors_'+k,'torsion',m);jn('j_tors_'+k,'fixed','bp_'+k,f'tors_{k}.ax')
        use('rock_'+k,'rocker',m);J.append(f'  joint bogi_{k} = revolute(bp_{k}, rock_{k}.ax, same_way: true, limit: -8..8 deg, at: 0 deg)')
        for q in'ab':
            kk=k+q;use('axle_'+kk,'axle',m);jn('j_axle_'+kk,'fixed',f'rock_{k}.axle_{q}',f'axle_{kk}.ax')
            for w,ex in(('o',True),('i',False)):
                use(f'w{w}_{kk}','wheel',m);J.append(f'  joint roll_{w}_{kk} = fixed(axle_{kk}.ax, w{w}_{kk}.ax'+(', same_way: true' if ex else '')+')')
                use(f'c{w}_{kk}','end_cap',m);jn(f'jc{w}_{kk}','fixed',f'axle_{kk}.{"right" if ex else "left"}',f'c{w}_{kk}.ax')
    # kapı
    d='right' if sg>0 else 'left';use('door_'+s,'door_'+d);fr('dh_'+s,[506*sg,0,569],'[0, -1, 0]' if sg>0 else '[0, 1, 0]','[1, 0, 0]');J.append(f'  joint kapak_{s} = revolute(dh_{s}, door_{s}.hinge, same_way: true, limit: {"0..150" if sg>0 else "0..150"} deg, at: 0 deg)')
    # doğrultma
    use('arm_'+s,'right_arm_'+s);fr('ah_'+s,[530*sg,0,430],f'[0, {sg}, 0]','[1, 0, 0]')
    J.append(f'  joint dogrultma_{s} = revolute(ah_{s}, arm_{s}.hinge, same_way: true, limit: 0..84 deg, at: 0 deg)')
    for q,y in(('a',-440),('b',440)):
        k=s+q;fr('ab_'+k,[60*sg,y,480],'[0, -1, 0]',f'[{sg}, 0, 0]')
        use('act_'+k,'act');use('rod_'+k,'act_rod');J.append(f'  joint piston_{k} = revolute(ab_{k}, act_{k}.pin, same_way: true, free: true, at: 0 deg)');J.append(f'  joint strok_{k} = prismatic(act_{k}.out, rod_{k}.base, same_way: true, free: true, at: 20 mm)');J.append(f'  close mafsal_{k} = revolute(rod_{k}.pin, arm_{s}.push_{q}, same_way: true)' )
# çatı
use('roof_frame');use('roof_glass');fr('rt',[0,505,622],'[-1, 0, 0]','[0, 1, 0]');J.append('  joint cati = revolute(rt, roof_frame.tilt, same_way: true, limit: 0..35 deg, at: 0 deg)');jn('j_glass','fixed','roof_frame.o','roof_glass.o')
use('wing_r','wing');use('wing_l','wing','mirror: yz');J+=['  joint kanat_r = revolute(roof_frame.fold_r, wing_r.fold, same_way: true, limit: 0..180 deg, at: 0 deg)','  joint kanat_l = revolute(roof_frame.fold_l, wing_l.fold, same_way: true, limit: 0..180 deg, at: 0 deg)']
use('piston_g','actuator_body');use('piston_m','actuator_rod')
J+=['  frame act_b = place(origin: [0, 300 mm, 500 mm], z: [1, 0, 0], x: [0, 1, 0])','  joint pis_sal = revolute(act_b, piston_g.pin, same_way: true, free: true, at: 60 deg)','  joint pis_strok = prismatic(piston_g.out, piston_m.base, same_way: true, free: true, at: 10 mm)','  close pis_uc = revolute(piston_m.pin, roof_frame.pin_f, same_way: true)']
# ön kol
use('boom');J.append('  joint tarama = revolute(boom_mount.pivot, boom.pivot, same_way: true, limit: -80..0 deg, at: 0 deg)')
fr('_',[0,0,0],'','') if 0 else None
for a in('sensor_head','sensor_lid','gpr','gamma','gas','bumper_front'):use(a);jn('j_'+a,'fixed','boom.head',a+'.o')
for i,x in enumerate((-390,0,390)):use(f'coil{i}','coils');jn(f'j_coil{i}','fixed',f'sensor_head.c{i}',f'coil{i}.o')
# tekrarlar
for i,(o,z,x) in enumerate([([0,-490,1180],'[0, 0, 1]','[1, 0, 0]'),([0,610,1222],'[0, 0, 1]','[1, 0, 0]')]):
    o=[-137,-490,1172] if i==0 else o;fr(f'gf{i}',o,z,x);use(f'gnss{i}','gnss');jn(f'j_gnss{i}','fixed',f'gf{i}',f'gnss{i}.seat')
for i,(o,z,x) in enumerate([([-60,660.2,460],'[0, 1, 0]','[1, 0, 0]'),([330,-560,604],'[0, 0, 1]','[1, 0, 0]'),([-330,-560,604],'[0, 0, 1]','[1, 0, 0]')]):
    fr(f'ef{i}',o,z,x);use(f'estop{i}','estop_box');jn(f'j_estop{i}','fixed',f'ef{i}',f'estop{i}.seat')
S=[([-400,-660,540],'[0, -1, 0]','[1, 0, 0]'),([60,-660,470],'[0, -1, 0]','[1, 0, 0]'),([400,-660,540],'[0, -1, 0]','[1, 0, 0]'),([-350,660,520],'[0, 1, 0]','[1, 0, 0]'),([500,-560,480],'[1, 0, 0]','[0, 1, 0]'),([500,560,480],'[1, 0, 0]','[0, 1, 0]'),([-500,-560,480],'[-1, 0, 0]','[0, 1, 0]'),([-500,560,480],'[-1, 0, 0]','[0, 1, 0]')]
for i,(o,z,x) in enumerate(S):fr(f'sf{i}',o,z,x);use(f'sonar{i}','sonar');jn(f'j_sonar{i}','fixed',f'sf{i}',f'sonar{i}.seat')
use('cover_screws','screw','copies: 26, d: 6 mm, boy: 14 mm');jn('j_cs','fixed','cover.screw_seats','cover_screws.seat');use('eyes','lifting_eye','copies: 4');jn('j_ey','fixed','cover.eye_seats','eyes.seat')
use('mast_screws','screw','copies: 4, d: 10 mm, boy: 20 mm');jn('j_ms','fixed','mast.seats','mast_screws.seat');use('boom_screws','screw','copies: 8, d: 10 mm, boy: 22 mm');jn('j_bs','fixed','boom_mount.seats','boom_screws.seat')
for s in'rl':use('fs_'+s,'screw','copies: 16, d: 10 mm, boy: 20 mm');jn('j_fs_'+s,'fixed',f'frame_{s}.screw_seats',f'fs_{s}.seat')
F=['  fit t1 = threaded(cover_screws, body)','  fit t2 = threaded(eyes, body)','  fit t3 = threaded(mast_screws, cover)','  fit t4 = threaded(boom_screws, hull)','  fit t5 = threaded(fs_r, hull)','  fit t6 = threaded(fs_l, hull)']
O=['  pose tasima = [kanat_r: 180 deg, kanat_l: 180 deg, tarama: -80 deg]','  pose dogrultma = [dogrultma_r: 82 deg]','  pose servis = [dogrultma_r: 82 deg, kapak_r: 140 deg]']
open(P+'main.asm.txt','w').write('partdown 3\nassembly "KURT 1625" {\n'+'\n'.join(U+['']+J+['']+F+O)+'\n}\n')
