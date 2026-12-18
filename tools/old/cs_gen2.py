import sys,json,math
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from shapely import affinity
T=sys.argv[1]; C=150.0; D='cs2'
stages={}; R4=lambda v:round(v,4)
def P(p): return [R4(p[0]),R4(p[1])]
def svg(name,polys):
    d=''
    for p in polys:
        for ring in [p.exterior]+list(p.interiors):
            d+='M'+' L'.join('%.4f %.4f'%(C+x,C-y) for x,y in list(ring.coords)[:-1])+' Z '
    path='%s/%s/%s.svg'%(T,D,name)
    open(path,'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="300mm" height="300mm" viewBox="0 0 300 300">\n<path fill-rule="evenodd" d="%s"/>\n</svg>\n'%d)
    return path
def add(st,cmd,**p): stages.setdefault(st,[]).append({'command':cmd,'params':p})
def draw(st,segs):
    for s in segs:
        if s[0]=='line': add(st,'sketch.line',points=[P(p) for p in s[1]])
        elif s[0]=='spline': add(st,'sketch.spline.fit_point',points=[P(p) for p in s[1]],**({'periodic':True} if len(s)>2 else {}))
        elif s[0]=='arc': add(st,'sketch.arc.center_point',center=P(s[1]),start=P(s[2]),end=P(s[3]))
def lathe(st,name,segs,z0=0.0):
    sk=name+' profile'
    add(st,'sketch.create',plane={'origin':[0,0,R4(z0)],'x_dir':[1,0,0],'y_dir':[0,0,1]},name=sk); draw(st,segs); add(st,'sketch.finish')
    add(st,'solid.revolve',sketch=sk,axis='Z',operation='new',name=name,body_name=name)
def lathe_poly(st,name,pts,z0=0.0): lathe(st,name,[('line',pts+[pts[0]])],z0)
def ext(st,name,segs,z,h,op='new',target=None,feat=None):
    feat=feat or name; sk=feat+' outline'
    add(st,'sketch.create',plane='XY',name=sk); draw(st,segs); add(st,'sketch.finish')
    kw=dict(sketch=sk,start_offset=R4(z),distance=R4(h),operation=op,name=feat)
    if op=='new': kw['body_name']=name
    else: kw['targets']=[target]
    add(st,'solid.extrude',**kw)
def prism(st,name,polys,z,h,op='new',target=None,feat=None):
    out=[]
    for g in (polys if isinstance(polys,list) else [polys]): out+= list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
    feat=feat or name; p=svg('P_'+feat.replace(' ','_'),out); sk=feat+' outline'
    add(st,'sketch.create',plane='XY',name=sk); add(st,'sketch.insert_svg',path=p,at=[0,0],align='center',size_from='viewbox',width=300); add(st,'sketch.finish')
    kw=dict(sketch=sk,start_offset=R4(z),distance=R4(h),operation=op,name=feat)
    if op=='new': kw['body_name']=name
    else: kw['targets']=[target]
    add(st,'solid.extrude',**kw)
def cyl(st,name,r,z,h,op='new',target=None,feat=None,x=0):
    kw=dict(radius=r,height=R4(h),base=[x,0,R4(z)],operation=op,name=feat or name)
    if op=='new': kw['body_name']=name
    else: kw['targets']=[target]
    add(st,'solid.cylinder',**kw)
WR=5.75
add(0,'new_design',new_tab=True)
for n,e,c in [('hex_af','8 mm','spine hex across flats'),('hex_slide','0.3 mm','extra bore size for pieces that slide on the spine'),('hex_press','0.15 mm','extra socket size for glued ends (coupler, top finial)'),
  ('wick_r','5.75 mm','spacer sleeve radius'),('base_d','110 mm','servo plate diameter'),('plate_t','18 mm','servo plate thickness'),('deck_t','9 mm','deck under the coupler bore'),
  ('bore_d','36.5 mm','coupler bore'),('servo_len','23.4 mm','servo body opening length (SG90 23 + 0.4)'),('servo_w','12.6 mm','servo body opening width (12.2 + 0.4)'),
  ('servo_off','5.15 mm','servo body centre to output shaft'),('servo_pitch','27.8 mm','servo mounting hole spacing'),('pilot_d','1.7 mm','pilot hole for the servo screws'),
  ('flow_t','3 mm','order-flow disc thickness'),('body_r','22 mm','candle body radius'),('seg_h','23 mm','body segment height'),('flute_r','2.5 mm','flute cutter radius'),('flute_d','0.85 mm','flute depth')]:
    add(0,'parameters.add',name=n,expression=e,comment=c)
ZP=26.0; ZT=44.0; ZD=35.0; ZN=58.0
lathe_poly(1,'Base ring',[(52,0),(57,0),(58,1),(58,29),(57,30),(55.2,30),(55.2,26),(52,26)])
add(1,'solid.box',length=10,width=8,height=4,corner=[50,-4,0],operation='cut',targets=['Base ring'],name='Cable notch')
add(1,'solid.cylinder',diameter='base_d',height='plate_t',base=[0,0,ZP],operation='new',name='Servo plate',body_name='Servo plate')
add(1,'solid.chamfer',edges=[[55,0,ZT]],distance=1.5,body='Servo plate',name='Plate top chamfer')
add(1,'solid.cylinder',diameter='bore_d',height='plate_t - deck_t',base=[0,0,ZD],operation='cut',targets=['Servo plate'],name='Coupler bore')
add(1,'solid.box',length='servo_len',width='servo_w',height='deck_t',corner=['servo_off - servo_len/2','-servo_w/2',ZP],operation='cut',targets=['Servo plate'],name='Servo opening')
add(1,'solid.cylinder',diameter='pilot_d',height=7,base=['servo_off + servo_pitch/2',0,ZP],operation='cut',targets=['Servo plate'],name='Servo screw pilot 1')
add(1,'solid.cylinder',diameter='pilot_d',height=7,base=['servo_off - servo_pitch/2',0,ZP],operation='cut',targets=['Servo plate'],name='Servo screw pilot 2')
lathe_poly(1,'Drive coupler',[(0,ZD),(18,ZD),(18,43.5),(17.5,ZT),(10,ZT),(WR,ZN),(0,ZN)])
add(1,'solid.box',length=37,width=7.6,height=6,corner=[-18.5,-3.8,ZD],operation='cut',targets=['Drive coupler'],name='Horn slot X')
add(1,'solid.box',length=7.6,width=37,height=6,corner=[-3.8,-18.5,ZD],operation='cut',targets=['Drive coupler'],name='Horn slot Y')
HB=13.16; HL=15.2; hc=16.3
def bowl(f): return [('line',[f((0,0)),f((WR,0)),f((WR,3.6))]),('spline',[f(p) for p in [(WR,3.6),(6.4,6.1),(10.8,8.5),(14.9,10.8),(16,HB)]]),('line',[f((16,HB)),f((0,HB)),f((0,0))])]
upk=[(16,0),(15.3,2.35),(11.9,4.7),(9.5,6.6),(9.7,8),(11.2,9.6),(10.8,11.75)]
upTop=[('spline',upk+[(7.8,14.1),(3.3,hc)]),('line',[(3.3,hc),(2,hc),(2,hc+3.6),(1.6,hc+4),(0,hc+4),(0,0),(16,0)])]
def upLow(f): return [('spline',[f(p) for p in upk+[(8.2,13.8),(WR,HL)]]),('line',[f((WR,HL)),f((0,HL)),f((0,0)),f((16,0))])]
tip=[('line',[(0,19.6),(0,0),(3.25,0)]),('spline',[(3.25,0),(4.4,3.3),(4.1,7),(2.8,11.75),(1.5,16),(0.6,18.8),(0.2,19.6)]),('line',[(0.2,19.6),(0,19.6)])]
flare=[(0,0),(29,0),(30,1),(30,2.5),(23,18.5),(22,19.5),(22,20),(0,20)]
dx=math.sqrt(25-3.6**2); dl=12-math.sqrt(25-1.2**2)
donut=[('line',[(dl,2.4),(0,2.4),(0,0),(12+dx,0)]),('arc',(12,3.6),(12+dx,0),(dl,2.4))]
RD=12.8; hd=math.sqrt(RD*RD-WR*WR)
dome=[('line',[(WR,hd),(0,hd),(0,0),(RD,0)]),('arc',(0,0),(RD,0),(WR,hd))]
ident=lambda p:p
z=ZN; through=[]; sleeves=[]; col={}
def paint(c,*names): col.setdefault(c,[]).extend(names)
def sleeve(h,z):
    n='Wick sleeve %d'%(len(sleeves)+1); sleeves.append(n)
    add(4,'solid.cylinder',radius='wick_r',height=R4(h),base=[0,0,R4(z)],operation='new',name=n,body_name=n); through.append(n); return z+h
lathe(2,'Low finial dome',upLow(lambda p:(p[0],HL-p[1])),z); through.append('Low finial dome'); z+=HL
lathe(2,'Low finial bowl',bowl(lambda p:(p[0],HB-p[1])),z); through.append('Low finial bowl'); z+=HB
z=sleeve(5,z)
ZLD=z; cyl(4,'Low test disc',9.5,z,6); through.append('Low test disc'); z+=6
z=sleeve(5,z)
lathe(2,'Bollinger lower',donut,z); through.append('Bollinger lower'); z+=2.4
z=sleeve(11.2,z)
lathe_poly(2,'Body flare low',flare,z); through.append('Body flare low'); z+=20
flows=[(1.2,7.0),(11.5,16.0),(170.4,287.9),(76.0,345.4),(216.8,326.5),(91.7,161.3),(43.1,26.0),(0.6,1.8)]
price=['119.39','119.95','120.50','121.06','121.62','122.17','122.73','123.29']
flowR={}
def flow(i,z,rin):
    b,s=flows[i]; rb=R4(rin+5+13*(b/345.4)**2); rs=R4(rin+5+13*(s/345.4)**2)
    nb='Flow %s buy'%price[i]; ns='Flow %s sell'%price[i]; flowR[price[i]]=(rb,rs)
    ext(3,nb,[('arc',(0,0),(0,rb),(0,-rb)),('line',[(0,-rb),(0,rb)])],z,3); ext(3,ns,[('arc',(0,0),(0,-rs),(0,rs)),('line',[(0,rs),(0,-rs)])],z,3)
    through.extend([nb,ns]); paint('#1FA97A',nb); paint('#E0355A',ns); return z+3
nc=0
def seg(z):
    global nc; nc+=1; n='Body segment %d'%nc
    add(3,'solid.cylinder',radius='body_r',height='seg_h',base=[0,0,R4(z)],operation='new',name=n,body_name=n)
    add(3,'solid.cylinder',radius='flute_r',height='seg_h',base=['body_r + flute_r - flute_d',0,R4(z)],operation='cut',targets=[n],name='Flute %d'%nc)
    add(3,'solid.pattern.circular',features=['Flute %d'%nc],axis='Z',count=24,name='Flutes %d'%nc)
    through.append(n); paint('#C8202F',n); return z+23
z=flow(0,z,22); z=seg(z); z=flow(1,z,22); z=seg(z); z=flow(2,z,22); z=seg(z)
z=sleeve(4,z); ZPE=z; through.append('Avg price pearls'); z+=2.4
z=sleeve(13.6,z)
z=flow(3,z,22); z=seg(z); z=flow(4,z,22); z=seg(z); z=flow(5,z,22); z=seg(z); z=flow(6,z,22)
lathe_poly(2,'Body flare high',[(r,20-h) for r,h in flare],z); through.append('Body flare high'); z+=20
z=flow(7,z,WR)
z=sleeve(5,z)
def rrect(x0,x1,w,r,ang): return affinity.rotate(box(x0+r,-w+r,x1-r,w-r).buffer(r,resolution=6),ang,origin=(0,0))
prism(4,'EMA cross bar',rrect(-22,22,6.5,2,45),z,8); prism(4,'EMA cross arm A',rrect(6.5,22,6.5,2,-45).union(affinity.rotate(box(6.5,-6.5,10,6.5),-45,origin=(0,0))),z,8)
prism(4,'EMA cross arm B',rrect(-22,-6.5,6.5,2,-45).union(affinity.rotate(box(-10,-6.5,-6.5,6.5),-45,origin=(0,0))),z,8)
through.append('EMA cross bar'); z+=8
z=sleeve(5,z)
def ray(poly,a):
    g=poly.exterior.intersection(LineString([(0,0),(60*math.cos(a),60*math.sin(a))]))
    pts=[g] if g.geom_type=='Point' else list(g.geoms)
    p=max(pts,key=lambda q:q.x*q.x+q.y*q.y); return (p.x,p.y)
sm=Polygon([((16.8+2*math.cos(8*a))*math.cos(a),(16.8+2*math.cos(8*a))*math.sin(a)) for a in [2*math.pi*k/720 for k in range(720)]])
for i,(ins,a,b) in enumerate([(0,1.5,6),(0.6,0.7,1.5),(1.4,0,0.7),(0.5,6,7),(1.3,7,8),(2.6,8,9)]):
    g=sm.buffer(-ins,resolution=8) if ins else sm
    ext(4,'SMA 20 flower',[('spline',[ray(g,2*math.pi*k/32) for k in range(32)],True)],z+a,b-a,op='new' if i==0 else 'join',target='SMA 20 flower',feat='SMA 20 flower' if i==0 else 'SMA 20 flower layer %d'%(i+1))
through.append('SMA 20 flower'); z+=9
z=sleeve(3,z)
cf=Polygon([(16.9*(0.7+0.3*abs(math.cos(2.5*a))**0.5)*math.cos(a),16.9*(0.7+0.3*abs(math.cos(2.5*a))**0.5)*math.sin(a)) for a in [2*math.pi*k/1800 for k in range(1800)]])
for i,(ins,a,b) in enumerate([(0,0.8,4.6),(0.8,0,0.8),(0.6,4.6,5.3),(1.4,5.3,6)]):
    g=cf.buffer(-ins,resolution=8) if ins else cf; segs=[]
    for k in range(5):
        a0=math.radians(36+72*k); segs.append(('spline',[ray(g,a0+math.radians(72)*t) for t in (0,0.03,0.08,0.18,0.32,0.5,0.68,0.82,0.92,0.97,1)]))
    ext(4,'SuperTrend flower',segs,z+a,b-a,op='new' if i==0 else 'join',target='SuperTrend flower',feat='SuperTrend flower' if i==0 else 'SuperTrend flower layer %d'%(i+1))
through.append('SuperTrend flower'); z+=6
ZDM=z; lathe(2,'SuperTrend dome',dome,z); through.append('SuperTrend dome'); z+=hd
z=sleeve(5,z)
lathe(2,'Bollinger upper',donut,z); through.append('Bollinger upper'); z+=2.4
z=sleeve(11.2,z)
prism(4,'High test bar',rrect(-25,25,6.5,2.5,45),z,6); through.append('High test bar'); z+=6
lathe(2,'High finial bowl',bowl(ident),z); through.append('High finial bowl'); z+=HB
ZU=z; lathe(2,'High finial dome',upTop,z); ZTIP=z+hc
lathe(2,'High finial tip',tip,ZTIP)
add(2,'solid.cylinder',radius=2.12,height=4.4,base=[0,0,R4(ZTIP)],operation='cut',targets=['High finial tip'],name='Tip peg hole')
ZS1=ZU+11; ZS0=42.2; PZ=ZPE+4.8
for k in range(18):
    a=2*math.pi*k/18; kw=dict(radius=6.7,center=[R4(36.6*math.sin(a)),R4(36.6*math.cos(a)),R4(PZ)],name='Pearl %d'%(k+1))
    if k==0: kw.update(operation='new',body_name='Avg price pearls')
    else: kw.update(operation='join',targets=['Avg price pearls'])
    add(5,'solid.sphere',**kw)
web=unary_union([Point(0,0).buffer(9,resolution=16)]+[affinity.rotate(box(0,-2,34,2),90+120*k+10,origin=(0,0)) for k in range(3)])
prism(5,'Avg price pearls',web,ZPE,2.4,op='join',target='Avg price pearls',feat='Pearl spokes')
add(5,'solid.box',length=100,width=100,height=10,corner=[-50,-50,R4(ZPE-10)],operation='cut',targets=['Avg price pearls'],name='Pearl flat base')
add(5,'solid.chamfer',edges=[[9.5,0,R4(ZLD+6)]],distance=1.0,body='Low test disc',name='Low disc chamfer')
ast=[affinity.rotate(box(5.6,-0.8,8.0,0.8).buffer(0.3,resolution=3),72*k+18,origin=(0,0)) for k in range(5)]
prism(5,'Low test disc',ast,ZLD+5.4,0.6,op='cut',target='Low test disc',feat='Low disc asterisk')
add(5,'sketch.create',plane={'origin':[0,0,R4(ZDM)],'x_dir':[1,0,0],'y_dir':[0,1,0]},name='Dome rib circles')
for k in range(11):
    a=math.pi*k/11+0.1; add(5,'sketch.circle.center',center=[R4(RD*math.cos(a)),R4(RD*math.sin(a))],radius=0.6)
add(5,'sketch.finish')
for k in range(11):
    a=math.pi*k/11+0.1
    add(5,'solid.revolve',sketch='Dome rib circles',profiles=[{'point':[R4(RD*math.cos(a)),R4(RD*math.sin(a))]}],axis={'origin':[0,0,R4(ZDM)],'dir':[round(-math.sin(a),6),round(math.cos(a),6),0]},operation='cut',targets=['SuperTrend dome'],name='Dome rib %d'%(k+1))
def hexsk(st,name,d):
    add(st,'sketch.create',plane='XY',name=name); add(st,'sketch.polygon.circumscribed',center=[0,0],diameter=d,sides=6,angle=0); add(st,'sketch.finish')
hexsk(6,'Hex bore (slide)','hex_af + hex_slide')
add(6,'solid.extrude',sketch='Hex bore (slide)',start_offset=ZN,distance=R4(ZU-ZN),operation='cut',targets=through,name='Hex bore through stack')
hexsk(6,'Hex socket (press)','hex_af + hex_press')
add(6,'solid.extrude',sketch='Hex socket (press)',start_offset=42,distance=16,operation='cut',targets=['Drive coupler'],name='Coupler hex socket')
add(6,'solid.extrude',sketch='Hex socket (press)',start_offset=R4(ZU-0.2),distance=11.4,operation='cut',targets=['High finial dome'],name='Top finial hex socket')
L=(ZS1-ZS0+30)/2; ZM=ZS1-L
hexsk(6,'Spine hex','hex_af')
add(6,'solid.extrude',sketch='Spine hex',start_offset=ZS0,distance=R4(L),operation='new',name='Spine lower',body_name='Spine lower')
add(6,'solid.extrude',sketch='Spine hex',start_offset=R4(ZM),distance=R4(L),operation='new',name='Spine upper',body_name='Spine upper')
add(6,'solid.box',length=6,width=12,height=30.4,corner=[-0.05,-6,R4(ZM-0.2)],operation='cut',targets=['Spine lower'],name='Spine lower half-lap')
add(6,'solid.box',length=6,width=12,height=30.2,corner=[-5.95,-6,R4(ZM)],operation='cut',targets=['Spine upper'],name='Spine upper half-lap')
paint('#C8202F','Body flare low','Body flare high'); paint('#7A1020',*sleeves,'Spine lower','Spine upper'); paint('#2B2BB8','Low finial dome','Low finial bowl','High finial bowl','High finial dome','SuperTrend dome')
paint('#F0A6E0','Drive coupler','Low test disc','Avg price pearls','High test bar','High finial tip'); paint('#F3E3C3','Bollinger lower','Bollinger upper')
paint('#F2C12E','SuperTrend flower','EMA cross arm A','EMA cross arm B'); paint('#F07A1E','SMA 20 flower','EMA cross bar'); paint('#2A2326','Base ring','Servo plate')
for c,ns in col.items(): add(6,'appearance.assign',bodies=ns,color=c)
for st,cmds in stages.items(): json.dump(cmds,open('%s/%s/stage%d.json'%(T,D,st),'w'))
json.dump(dict(z=dict(ZS0=ZS0,ZS1=ZS1,L=L,ZM=ZM,ZU=ZU,ZTIP=ZTIP,top=ZTIP+19.6,ZPE=ZPE,ZDM=ZDM,ZLD=ZLD),through=through,sleeves=sleeves,col=col,flowR=flowR),open(sys.argv[2],'w'),indent=1)
print({k:len(v) for k,v in sorted(stages.items())}, 'top',round(ZTIP+19.6,2),'ZU',round(ZU,3),'ZM',round(ZM,3),'L',round(L,3))
