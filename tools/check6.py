"""usage: check6.py CASE.3mf BEADS.3mf  -> fit checks for the wave case (component sizes: user-measured motor and driver, typical pot)"""
import sys, itertools, numpy as np, trimesh, re, zipfile
def load(f):
    t=zipfile.ZipFile(f).read('3D/3dmodel.model').decode(); o={}
    for m in re.finditer(r'<object\b([^>]*)>(.*?)</object>',t,re.S):
        v=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',m.group(2)),float);f_=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',m.group(2)),int)
        o[re.search(r'name="([^"]*)"',m.group(1)).group(1)]=trimesh.Trimesh(v,f_,process=True)
    return o
C=load(sys.argv[1]);B=load(sys.argv[2])
cy=lambda r,p,q:trimesh.creation.cylinder(r,segment=[p,q],sections=64);bx=lambda lo,hi:trimesh.creation.box(bounds=[lo,hi]);K=36
def vol(a,b):
    r=trimesh.boolean.intersection([a,b],engine='manifold');return r.volume if len(r.faces) else 0
def place(m,f):
    m=m.copy();m.vertices=f(m.vertices)
    if m.volume<0:m.invert()
    return m
bar=place(C['Light bar'],lambda v:np.c_[v[:,0],v[:,2]-33-.8,v[:,1]-60])
marks=place(C['Speed marks'],lambda v:np.c_[v[:,0]-140,-33+.6-v[:,2],v[:,1]-40])
knob=lambda n,x:place(C[n],lambda v:np.c_[v[:,0]-x,-34.7-10.5+v[:,2],v[:,1]+K])
S={'Case':C['Case'],'Lid':C['Lid'],'Pedestal':B['Pedestal'],'light bar':bar,'speed marks':marks,'knob':knob('Knob 6 mm spare',115),'keyed knob':knob('Knob 5.5 mm',80),
'motor body':cy(14.5,[0,8,35],[0,8,55]),'motor ears':trimesh.boolean.difference([bx([-21,4.5,54.2],[21,11.5,55]),cy(2,[-17.5,8,50],[-17.5,8,60]),cy(2,[17.5,8,50],[17.5,8,60])],engine='manifold'),**{'screw%d'%i:place(C['Motor screw 1'],lambda v,x=x:np.c_[v[:,0]-80+x,v[:,1]-60+8,v[:,2]-2+54.2]) for i,x in enumerate((-17.5,17.5))},'motor wires':bx([-9,20,36],[9,28.5,54.5]),'driver pcb':bx([-18.4,-31.8,4.9],[12.6,3.2,6.5]),'driver parts':bx([-17,-22.7,6.5],[11,2.3,17.5]),'driver plugs':bx([-14,-2.7,6.5],[8,2.8,27]),
**{'LED%d'%i:cy(1.9,[x,-26.1,6.5],[x,-26.1,13.5]) for i,x in enumerate((-6.9,-2.3,2.3,6.9))},
'XIAO':bx([-8.75,8.6,18.4],[8.75,29.6,19.6]),'USB-C':bx([-4.5,22.5,19.6],[4.5,31,22.8]),'pot body':cy(8.5,[0,-27,K],[0,-17,K]),'pot legs':bx([-21,-25.5,K-7],[-7,-24,K+7]),'pot bushing':cy(3.5,[0,-33.5,K],[0,-27,K]),'pot nut':cy(6.6,[0,-31.8,K],[0,-29.6,K]),'pot shaft':trimesh.boolean.difference([cy(2.75,[0,-42,K],[0,-33.5,K]),bx([-4,-43,K-.8],[4,-38.5,K+.8])],engine='manifold')}
def turn(m,x,deg,dz=0):
    m=m.copy();m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg),[0,0,1],[x,8,0]));m.apply_translation([0,0,dz]);return m
for i,x in enumerate((-17.5,17.5)):      # screw seated: find the rotation where the threads mesh, then check it can also unscrew
    o=[(vol(C['Lid'],turn(S['screw%d'%i],x,d)),d) for d in range(0,360,15)];best=min(o);S['screw%d'%i]=turn(S['screw%d'%i],x,best[1])
    back=[round(vol(C['Lid'],turn(S['screw%d'%i],x,-a,-1.4*a/360)),3) for a in (90,180,360,720)]
    pull=round(vol(C['Lid'],turn(S['screw%d'%i],x,0,-.6)),2)
    print('screw',i,'overlap seated',round(best[0],3),'worst angle',round(max(o)[0],2),'| while unscrewing',back,'| pulled straight down .6 mm (should bite)',pull)
fam=[{'pot bushing','pot nut','pot body','pot legs','pot shaft'},{'driver pcb','driver parts','driver plugs','LED0','LED1','LED2','LED3'},{'motor body','motor ears','motor wires'},{'XIAO','USB-C'},{'knob','keyed knob'}];bad=0
for a,b in itertools.combinations(S,2):
    if any(a in f and b in f for f in fam):continue
    v=vol(S[a],S[b])
    if v>.05:bad+=1;print('CLASH',a,'/',b,round(v,2))
print('clashes',bad)
c=C['Case']
for z in (20,30,45,53):     # thinnest side wall: outer surface to cavity at sample rays
    seg=trimesh.intersections.mesh_plane(c,[0,0,1],[0,0,z]).reshape(-1,3)[:,:2];seg=seg[seg[:,1]>-18]
    from shapely.geometry import box,Point
    cav=box(-19,-19,19,19).buffer(10.6,quad_segs=24);dd=np.array([cav.exterior.distance(Point(p)) if not cav.buffer(.05).contains(Point(p)) else 99 for p in seg[::3]]);print('z',z,'thinnest ribbed wall',round(dd.min(),2),'thickest',round(dd[dd<90].max(),2))
