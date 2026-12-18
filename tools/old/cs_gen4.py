import sys,json,math
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from shapely import affinity
T=sys.argv[1]; C=150.0; D='cs4'; R4=lambda v:round(v,4)
def P(p): return [R4(p[0]),R4(p[1])]
def build(U,emit):
    cmds=[]
    def add(cmd,**p): cmds.append({'command':cmd,'params':p})
    def svg(name,polys):
        d=''
        for p in polys: d+='M'+' L'.join('%.4f %.4f'%(C+x,C-y) for x,y in list(p.exterior.coords)[:-1])+' Z '
        path='%s/%s/%s.svg'%(T,D,name)
        if emit: open(path,'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="300mm" height="300mm" viewBox="0 0 300 300">\n<path fill-rule="evenodd" d="%s"/>\n</svg>\n'%d)
        return path
    def draw(segs):
        for s in segs:
            if s[0]=='line': add('sketch.line',points=[P(p) for p in s[1]])
            elif s[0]=='spline': add('sketch.spline.fit_point',points=[P(p) for p in s[1]],**({'periodic':True} if len(s)>2 else {}))
            elif s[0]=='arc': add('sketch.arc.center_point',center=P(s[1]),start=P(s[2]),end=P(s[3]))
    def lathe(name,segs,z0=0.0):
        sk=name+' profile'; add('sketch.create',plane={'origin':[0,0,R4(z0)],'x_dir':[1,0,0],'y_dir':[0,0,1]},name=sk); draw(segs); add('sketch.finish')
        add('solid.revolve',sketch=sk,axis='Z',operation='new',name=name,body_name=name)
    def lathe_poly(name,pts,z0=0.0): lathe(name,[('line',pts+[pts[0]])],z0)
    def ext(name,segs,z,h,op='new',target=None,feat=None):
        feat=feat or name; sk=feat+' outline'; add('sketch.create',plane='XY',name=sk); draw(segs); add('sketch.finish')
        kw=dict(sketch=sk,start_offset=R4(z),distance=R4(h),operation=op,name=feat)
        if op=='new': kw['body_name']=name
        else: kw['targets']=[target]
        add('solid.extrude',**kw)
    def prism(name,polys,z,h,op='new',target=None,feat=None):
        out=[]
        for g in (polys if isinstance(polys,list) else [polys]): out+= list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
        feat=feat or name; p=svg('P_'+feat.replace(' ','_'),out); sk=feat+' outline'
        add('sketch.create',plane='XY',name=sk); add('sketch.insert_svg',path=p,at=[0,0],align='center',size_from='viewbox',width=300); add('sketch.finish')
        kw=dict(sketch=sk,start_offset=R4(z),distance=R4(h),operation=op,name=feat)
        if op=='new': kw['body_name']=name
        else: kw['targets']=[target]
        add('solid.extrude',**kw)
    def cyl(name,r,z,h,op='new',target=None,feat=None):
        kw=dict(radius=r,height=R4(h),base=[0,0,R4(z)],operation=op,name=feat or name)
        if op=='new': kw['body_name']=name
        else: kw['targets']=[target]
        add('solid.cylinder',**kw)
    WR=1.8; FT=1.2; ZP=42.0; ZT=60.0; ZD=51.0; ZN=66.0
    for n,e,c in [('rod_d','2 mm','metal rod (or 1.75 mm filament) the pieces thread onto'),('rod_clear','0.2 mm','extra hole size for pieces that slide on the rod'),('rod_press','0.05 mm','extra hole size in the drive coupler (glue the rod in)'),
      ('wick_r','1.8 mm','spacer bead radius'),('base_d','68 mm','servo plate diameter'),('plate_t','18 mm','servo plate thickness'),('deck_t','9 mm','deck under the coupler bore'),
      ('bore_d','36.5 mm','coupler bore'),('servo_len','23.4 mm','servo body opening length (SG90 23 + 0.4)'),('servo_w','12.6 mm','servo body opening width (12.2 + 0.4)'),
      ('servo_off','5.15 mm','servo body centre to output shaft'),('servo_pitch','27.8 mm','servo mounting hole spacing'),('pilot_d','1.7 mm','pilot hole for the servo screws'),
      ('flow_t','1.2 mm','order-flow disc thickness'),('case_floor','2.4 mm','case floor thickness'),('esp_stand_h','14 mm','height of the stand the ESP32 board rests on'),('esp_stand_w','18 mm','stand width, fits between the header rows'),
      ('esp_len','55 mm','ESP32 board length, centred in the case'),('usb_w','14 mm','USB-C opening width'),('usb_h','8 mm','USB-C opening height')]:
        add('parameters.add',name=n,expression=e,comment=c)
    lathe_poly('Base case',[(0,0),(35,0),(36,1),(36,45),(35,46),(34.2,46),(34.2,ZP),(32,ZP),(32,2.4),(0,2.4)])
    add('solid.box',length='esp_len - 5 mm',width='esp_stand_w',height='esp_stand_h',corner=['-esp_len/2','-esp_stand_w/2','case_floor'],operation='join',targets=['Base case'],name='ESP32 stand')
    add('solid.box',length=2.5,width='esp_stand_w',height='esp_stand_h + 3.1 mm',corner=['-esp_len/2 - 2.5 mm','-esp_stand_w/2','case_floor'],operation='join',targets=['Base case'],name='ESP32 end stop')
    add('solid.box',length=4,width=20,height=2.5,corner=[-2,-10,'case_floor'],operation='cut',targets=['Base case'],name='Zip-tie tunnel')
    add('solid.box',length=10,width='usb_w',height='usb_h',corner=[29,'-usb_w/2','case_floor + esp_stand_h + 3.2 mm - usb_h/2'],operation='cut',targets=['Base case'],name='USB-C opening')
    add('solid.cylinder',diameter='base_d',height='plate_t',base=[0,0,ZP],operation='new',name='Servo plate',body_name='Servo plate')
    add('solid.chamfer',edges=[[34,0,ZT]],distance=1.5,body='Servo plate',name='Plate top chamfer')
    add('solid.cylinder',diameter='bore_d',height='plate_t - deck_t',base=[0,0,ZD],operation='cut',targets=['Servo plate'],name='Coupler bore')
    add('solid.box',length='servo_len',width='servo_w',height='deck_t',corner=['servo_off - servo_len/2','-servo_w/2',ZP],operation='cut',targets=['Servo plate'],name='Servo opening')
    add('solid.cylinder',diameter='pilot_d',height=7,base=['servo_off + servo_pitch/2',0,ZP],operation='cut',targets=['Servo plate'],name='Servo screw pilot 1')
    add('solid.cylinder',diameter='pilot_d',height=7,base=['servo_off - servo_pitch/2',0,ZP],operation='cut',targets=['Servo plate'],name='Servo screw pilot 2')
    lathe_poly('Drive coupler',[(0,ZD),(18,ZD),(18,59.5),(17.5,ZT),(6,ZT),(WR,ZN),(0,ZN)])
    add('solid.box',length=37,width=7.6,height=6,corner=[-18.5,-3.8,ZD],operation='cut',targets=['Drive coupler'],name='Horn slot X')
    add('solid.box',length=7.6,width=37,height=6,corner=[-3.8,-18.5,ZD],operation='cut',targets=['Drive coupler'],name='Horn slot Y')
    add('solid.cylinder',diameter='rod_d + rod_press',height=8,base=[0,0,58],operation='cut',targets=['Drive coupler'],name='Coupler rod hole')
    HB=13.16*U; HL=15.2*U; hc=16.3*U; u=lambda p:(p[0]*U,p[1]*U)
    def bowl(f): return [('line',[f((0,0)),f((WR,0)),f((WR,3.6*U))]),('spline',[f(p) for p in [(WR,3.6*U),(max(6.4*U,WR+0.1),6.1*U),(10.8*U,8.5*U),(14.9*U,10.8*U),(16*U,HB)]]),('line',[f((16*U,HB)),f((0,HB)),f((0,0))])]
    upk=[u(p) for p in [(16,0),(15.3,2.35),(11.9,4.7),(9.5,6.6),(9.7,8),(11.2,9.6),(10.8,11.75)]]
    upTop=[('spline',upk+[(max(7.8*U,1.75),14.1*U),(1.6,hc)]),('line',[(1.6,hc),(0,hc),(0,0),(16*U,0)])]
    def upLow(f): return [('spline',[f(p) for p in upk+[(max(8.2*U,WR+0.1),13.8*U),(WR,HL)]]),('line',[f((WR,HL)),f((0,HL)),f((0,0)),f((16*U,0))])]
    TH=4.7
    tip=[('line',[(0,TH),(0,0),(1.6,0)]),('spline',[(1.6,0),(1.9,0.9),(1.8,1.8),(1.3,2.9),(0.8,3.9),(0.3,4.6),(0.15,TH)]),('line',[(0.15,TH),(0,TH)])]
    flare=[u(p) for p in [(0,0),(29,0),(30,1),(30,2.5),(23,18.5),(22,19.5),(22,20),(0,20)]]; FH=20*U
    DR,dr,dc,dw=3.4,1.3,0.38,0.8; cy=dr-dc; dx=math.sqrt(dr*dr-cy*cy); dl=DR-math.sqrt(dr*dr-(dw-cy)**2); DH=2*dr-dc
    donut=[('line',[(dl,dw),(0,dw),(0,0),(DR+dx,0)]),('arc',(DR,cy),(DR+dx,0),(dl,dw))]
    RD=3.0; hd=math.sqrt(RD*RD-WR*WR)
    dome=[('line',[(WR,hd),(0,hd),(0,0),(RD,0)]),('arc',(0,0),(RD,0),(WR,hd))]
    z=ZN; through=[]; sleeves=[]; col={}; flowz={}
    def paint(c,*names): col.setdefault(c,[]).extend(names)
    def sleeve(h,z):
        n='Wick bead %d'%(len(sleeves)+1); sleeves.append(n)
        add('solid.cylinder',radius='wick_r',height=R4(h),base=[0,0,R4(z)],operation='new',name=n,body_name=n); through.append(n); return z+h
    G=max(5*U,1.2)
    lathe('Low finial dome',upLow(lambda p:(p[0],HL-p[1])),z); through.append('Low finial dome'); z+=HL
    lathe('Low finial bowl',bowl(lambda p:(p[0],HB-p[1])),z); through.append('Low finial bowl'); z+=HB
    z=sleeve(G,z)
    ZLD=z; cyl('Low test disc',2.6,z,1.4); add('solid.chamfer',edges=[[2.6,0,R4(z+1.4)]],distance=0.3,body='Low test disc',name='Low disc chamfer'); through.append('Low test disc'); z+=1.4
    z=sleeve(G,z)
    lathe('Bollinger lower',donut,z); through.append('Bollinger lower'); z+=dw
    z=sleeve(DH-dw+G,z)
    lathe_poly('Body flare low',flare,z); through.append('Body flare low'); z+=FH
    flows=[(1.2,7.0),(11.5,16.0),(170.4,287.9),(76.0,345.4),(216.8,326.5),(91.7,161.3),(43.1,26.0),(0.6,1.8)]
    price=['119.39','119.95','120.50','121.06','121.62','122.17','122.73','123.29']
    BR=22*U
    def flow(i,z,top=False):
        b,s=flows[i]; rb=R4((27+13*(b/345.4)**2)*U) if not top else 3.2; rs=R4((27+13*(s/345.4)**2)*U) if not top else 3.2
        hr=R4(19*U) if not top else 2.2
        nb='Flow %s buy'%price[i]; ns='Flow %s sell'%price[i]; flowz[price[i]]=z
        ext(nb,[('arc',(0,0),(0,rb),(0,-rb)),('line',[(0,-rb),(0,rb)])],z,FT); ext(ns,[('arc',(0,0),(0,-rs),(0,rs)),('line',[(0,rs),(0,-rs)])],z,FT)
        cyl(nb,hr+0.15,z+FT/2,FT/2,op='cut',target=nb,feat=nb+' hub seat'); cyl(nb,hr,z,FT/2,op='join',target=nb,feat=nb+' hub')
        cyl(ns,hr+0.15,z,FT/2,op='cut',target=ns,feat=ns+' hub seat'); cyl(ns,hr,z+FT/2,FT/2,op='join',target=ns,feat=ns+' hub')
        through.extend([nb,ns]); paint('#1FA97A',nb); paint('#E0355A',ns); return z+FT
    nc=[0]; SH=23*U
    def seg(z):
        nc[0]+=1; n='Body segment %d'%nc[0]
        cyl(n,R4(BR),z,SH); add('solid.cylinder',radius=0.9,height=R4(SH),base=[R4(BR+0.9-0.35),0,R4(z)],operation='cut',targets=[n],name='Flute %d'%nc[0])
        add('solid.pattern.circular',features=['Flute %d'%nc[0]],axis='Z',count=12,name='Flutes %d'%nc[0])
        through.append(n); paint('#C8202F',n); return z+SH
    z=flow(0,z); z=seg(z); z=flow(1,z); z=seg(z); z=flow(2,z); z=seg(z)
    z=sleeve(max(4*U,1.0),z); ZPE=z; through.append('Avg price pearls'); z+=0.8
    PR,pr,pc=36.6*U,6.7*U,1.9*U
    z=sleeve(2*pr-pc-0.8+G*0.9,z)
    z=flow(3,z); z=seg(z); z=flow(4,z); z=seg(z); z=flow(5,z); z=seg(z); z=flow(6,z)
    lathe_poly('Body flare high',[(r,FH-h) for r,h in flare],z); through.append('Body flare high'); z+=FH
    z=flow(7,z,top=True)
    z=sleeve(G,z)
    def rrect(x0,x1,w,r,ang): return affinity.rotate(box(x0+r,-w+r,x1-r,w-r).buffer(r,resolution=6),ang,origin=(0,0))
    ZX=z; prism('EMA cross bar',rrect(-5.6,5.6,2.1,0.6,45),z,2.0); prism('EMA 9 bar',rrect(-5.6,5.6,2.1,0.6,-45),z,2.0)
    sq=affinity.rotate(box(-2.2,-2.2,2.2,2.2),45,origin=(0,0)); p=svg('P_EMA_lap',[sq])
    add('sketch.create',plane='XY',name='EMA cross lap outline'); add('sketch.insert_svg',path=p,at=[0,0],align='center',size_from='viewbox',width=300); add('sketch.finish')
    add('solid.extrude',sketch='EMA cross lap outline',start_offset=R4(z+1.0),distance=1.0,operation='cut',targets=['EMA cross bar'],name='EMA 21 bar cross-lap')
    add('solid.extrude',sketch='EMA cross lap outline',start_offset=R4(z),distance=1.0,operation='cut',targets=['EMA 9 bar'],name='EMA 9 bar cross-lap')
    through.extend(['EMA cross bar','EMA 9 bar']); z+=2.0
    z=sleeve(G,z)
    def ray(poly,a):
        g=poly.exterior.intersection(LineString([(0,0),(60*math.cos(a),60*math.sin(a))]))
        pts=[g] if g.geom_type=='Point' else list(g.geoms); q=max(pts,key=lambda q:q.x*q.x+q.y*q.y); return (q.x,q.y)
    sm=Polygon([((16.8+2*math.cos(8*a))*U*math.cos(a),(16.8+2*math.cos(8*a))*U*math.sin(a)) for a in [2*math.pi*k/720 for k in range(720)]])
    for i,(ins,a,b) in enumerate([(0,0.4,1.5),(0.3,0,0.4),(0.35,1.5,2.1)]):
        g=sm.buffer(-ins,resolution=8) if ins else sm
        ext('SMA 20 flower',[('spline',[ray(g,2*math.pi*k/32) for k in range(32)],True)],z+a,b-a,op='new' if i==0 else 'join',target='SMA 20 flower',feat='SMA 20 flower' if i==0 else 'SMA 20 flower layer %d'%(i+1))
    through.append('SMA 20 flower'); z+=2.1
    z=sleeve(max(3*U,0.8),z)
    cf=Polygon([(16.9*U*(0.7+0.3*abs(math.cos(2.5*a))**0.5)*math.cos(a),16.9*U*(0.7+0.3*abs(math.cos(2.5*a))**0.5)*math.sin(a)) for a in [2*math.pi*k/1800 for k in range(1800)]])
    for i,(ins,a,b) in enumerate([(0,0,1.0),(0.3,1.0,1.4)]):
        g=cf.buffer(-ins,resolution=8) if ins else cf; segs=[]
        for k in range(5):
            a0=math.radians(36+72*k); segs.append(('spline',[ray(g,a0+math.radians(72)*t) for t in (0,0.03,0.08,0.18,0.32,0.5,0.68,0.82,0.92,0.97,1)]))
        ext('SuperTrend flower',segs,z+a,b-a,op='new' if i==0 else 'join',target='SuperTrend flower',feat='SuperTrend flower' if i==0 else 'SuperTrend flower layer %d'%(i+1))
    through.append('SuperTrend flower'); z+=1.4
    ZDM=z; lathe('SuperTrend dome',dome,z); through.append('SuperTrend dome'); z+=hd
    z=sleeve(G,z)
    lathe('Bollinger upper',donut,z); through.append('Bollinger upper'); z+=dw
    z=sleeve(DH-dw+G,z)
    prism('High test bar',rrect(-5.9,5.9,2.1,0.7,45),z,1.4); through.append('High test bar'); z+=1.4
    lathe('High finial bowl',bowl(lambda p:p),z); through.append('High finial bowl'); z+=HB
    lathe('High finial dome',upTop,z); through.append('High finial dome'); ZTIP=z+hc
    lathe('High finial tip',tip,ZTIP); top=ZTIP+TH
    if not emit: return top
    PZ=ZPE+pr-pc
    for k in range(18):
        a=2*math.pi*k/18; kw=dict(radius=R4(pr),center=[R4(PR*math.sin(a)),R4(PR*math.cos(a)),R4(PZ)],name='Pearl %d'%(k+1))
        if k==0: kw.update(operation='new',body_name='Avg price pearls')
        else: kw.update(operation='join',targets=['Avg price pearls'])
        add('solid.sphere',**kw)
    web=unary_union([Point(0,0).buffer(2.2,resolution=16)]+[affinity.rotate(box(0,-0.5,PR,0.5),90+120*k+10,origin=(0,0)) for k in range(3)])
    prism('Avg price pearls',web,ZPE,0.8,op='join',target='Avg price pearls',feat='Pearl spokes')
    add('solid.box',length=40,width=40,height=5,corner=[-20,-20,R4(ZPE-5)],operation='cut',targets=['Avg price pearls'],name='Pearl flat base')
    add('sketch.create',plane={'origin':[0,0,R4(ZDM)],'x_dir':[1,0,0],'y_dir':[0,1,0]},name='Dome rib circles')
    for k in range(6):
        a=math.pi*k/6+0.1; add('sketch.circle.center',center=[R4(RD*math.cos(a)),R4(RD*math.sin(a))],radius=0.3)
    add('sketch.finish')
    for k in range(6):
        a=math.pi*k/6+0.1
        add('solid.revolve',sketch='Dome rib circles',profiles=[{'point':[R4(RD*math.cos(a)),R4(RD*math.sin(a))]}],axis={'origin':[0,0,R4(ZDM)],'dir':[round(-math.sin(a),6),round(math.cos(a),6),0]},operation='cut',targets=['SuperTrend dome'],name='Dome rib %d'%(k+1))
    add('solid.cylinder',diameter='rod_d + rod_clear',height=R4(ZTIP+2.4-ZN+0.5),base=[0,0,ZN-0.5],operation='cut',targets=through+['High finial tip'],name='Rod hole through stack')
    paint('#C8202F','Body flare low','Body flare high'); paint('#7A1020',*sleeves); paint('#2B2BB8','Low finial dome','Low finial bowl','High finial bowl','High finial dome','SuperTrend dome')
    paint('#F0A6E0','Drive coupler','Low test disc','Avg price pearls','High test bar','High finial tip'); paint('#F3E3C3','Bollinger lower','Bollinger upper')
    paint('#F2C12E','SuperTrend flower','EMA 9 bar'); paint('#F07A1E','SMA 20 flower','EMA cross bar'); paint('#2A2326','Base case','Servo plate')
    for c,ns in col.items(): add('appearance.assign',bodies=ns,color=c)
    json.dump(cmds,open('%s/%s/all.json'%(T,D),'w'))
    json.dump(dict(U=U,top=top,ZTIP=ZTIP,rod_len=ZTIP+2.4-58,sleeves=sleeves,nbodies=3+len(through)+1),open(sys.argv[2],'w'),indent=1)
    return top
lo,hi=0.15,0.3
for _ in range(50):
    m=(lo+hi)/2
    if build(m,False)>160: hi=m
    else: lo=m
U=(lo+hi)/2; top=build(U,True); print('U',round(U,4),'top',round(top,3),open(sys.argv[2]).read()[:260])
