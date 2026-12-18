import re,zipfile,json,numpy as np,trimesh,itertools,math
def load(f):
    t=zipfile.ZipFile(f).read('3D/3dmodel.model').decode(); o={}
    for m in re.finditer(r'<object\b([^>]*)>(.*?)</object>',t,re.S):
        n=re.search(r'name="([^"]*)"',m.group(1)).group(1)
        v=np.array([list(map(float,x)) for x in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',m.group(2))])
        f_=np.array([list(map(int,x)) for x in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',m.group(2))])
        o[n]=trimesh.Trimesh(v,f_,process=True)
    return o
B=load('g/beads.3mf');C=load('g/case.3mf');G=load('g/gauge.3mf');P=json.load(open('g/parts.json'))
for d in (B,C,G):
    for n,m in d.items():
        m.merge_vertices(); k=len(m.split(only_watertight=False)); bad=(not m.is_watertight) or k!=1 or m.volume<=0
        if bad or d is not B: print(('BAD ' if bad else 'ok  ')+n,'watertight',m.is_watertight,'pieces',k,'vol',round(m.volume),'tris',len(m.faces),'bbox',m.bounds.round(2).tolist())
print('beads',len(B),'all listed',set(p['name'] for p in P['parts'])==set(B))
for p in P['parts']:
    b=B[p['name']].bounds
    if abs(b[0][2]-p['z'])>.02 or abs(b[1][2]-p['z']-p['h'])>.02:print('height mismatch',p,b[:,2])
print('max diameters',sorted({round(max(abs(m.bounds[:,:2]).ravel())*2,1) for m in B.values()}))
def iv(a,b):
    try:
        r=trimesh.boolean.intersection([a,b],engine='manifold');return r.volume if len(r.faces) else 0
    except Exception as e:return -1
L=list(B.items())
for (a,x),(b,y) in itertools.combinations(L,2):
    if x.bounds[0][2]<y.bounds[1][2]-.01 and y.bounds[0][2]<x.bounds[1][2]-.01:
        v=iv(x,y)
        if abs(v)>.05:print('OVERLAP',a,b,round(v,2))
cy=lambda r,p,q:trimesh.creation.cylinder(r,segment=[p,q],sections=64)
bx=lambda lo,hi:trimesh.creation.box(bounds=[lo,hi])
K=36
bar=C['Light bar'].copy();v=bar.vertices.copy();bar.vertices=np.c_[v[:,0],v[:,2]-33,v[:,1]-60];bar.invert();
if bar.volume<0: bar.invert()
led=[cy(1.9,[x-2.9+2.9,-24.4,6.5],[x-2.9+2.9,-24.4,13.5]) for x in (-6.9,-2.3,2.3,6.9)]
mocks={'motor body':cy(15,[0,8,35],[0,8,55]),'motor boss':cy(4.5,[0,0,55],[0,0,56.5]),'ears':bx([-21,4.5,54.2],[21,11.5,55]),
 'motor wires':bx([-9,20,36],[9,28.5,54.5]),'driver pcb':bx([-18.4,-30.1,4.9],[12.6,4.9,6.5]),'driver parts':bx([-17,-21,6.5],[11,4,17.5]),'driver jumper plugs':bx([-14,-1,6.5],[8,4.5,27]),'LEDs':trimesh.util.concatenate(led),
 'light bar':bar,'XIAO':bx([-8.75,8.6,18.4],[8.75,29.6,19.6]),'USB-C':bx([-4.5,22.5,19.6],[4.5,31.0,22.8]),'pot body':cy(8.5,[0,-27,K],[0,-17,K]),'pot legs':bx([-21,-25.5,K-7],[-7,-24,K+7]),'pot bushing':cy(3.5,[0,-34,K],[0,-27,K]),'pot nut':cy(5.8,[0,-31.7,K],[0,-29.6,K]),
 'knob':trimesh.boolean.difference([cy(16,[0,-47,K],[0,-34,K]),cy(3.05,[0,-42,K],[0,-33,K])],engine='manifold'),'shaft':cy(3,[0,-42,K],[0,-27,K])}
shaft=trimesh.boolean.union([cy(2.5,[0,0,55],[0,0,59]),trimesh.boolean.intersection([cy(2.5,[0,0,59],[0,0,65]),bx([-3,-1.5,58],[3,1.5,66])],engine='manifold')],engine='manifold');mocks['motor shaft']=shaft
solid=dict(Case=C['Case'],Lid=C['Lid'],Pedestal=B['Pedestal'],**mocks)
ks=list(solid)
for a,b in itertools.combinations(ks,2):
    v=iv(solid[a],solid[b])
    if abs(v)>.05:print('CLASH',a,'/',b,round(v,2))
rod=cy(1.5,[0,0,66.45],[0,0,66.45+P['rod_len']])
for n,m in B.items():
    v=iv(m,rod)
    if v>.01:print('rod hits',n,v)
    s=m.section([0,0,1],[0,0,(m.bounds[0][2]+m.bounds[1][2])/2]) 
for n in ('Spacer bead 3','Body segment 3','Flow 121.06 buy','SMA 20 flower','Pedestal'):
    m=B[n];z=m.bounds[0][2]+.3 if n!='Pedestal' else 72;pts=trimesh.intersections.mesh_plane(m,[0,0,1],[0,0,z]).reshape(-1,3);print('hole dia',n,round(2*np.hypot(pts[:,0],pts[:,1]).min(),3))
print('case solid cm3',C['Case'].volume/1000,'lid',C['Lid'].volume/1000,'beads',sum(m.volume for m in B.values())/1000)
