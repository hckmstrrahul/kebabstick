import sys,json,numpy as np,trimesh;sys.argv=['x'];src=open('check.py').read().split("B=load(")[0];exec(src)
from trimesh.creation import cylinder,box
B=load('g/web_beads.3mf');C=load('/Users/rcb/Documents/dev-personal/kebabstick/models/source/Candlestick_wave_case_parts.3mf');P=json.load(open('g/parts.json'))
sc=trimesh.Scene();col={p['name']:p['colour'] for p in P['parts']};col.update({'Case':'#66717A','Lid':'#66717A'})
def add(m,n,c,metal=0.0,rough=.6):
    rgb=[int(c[i:i+2],16) for i in (1,3,5)];m=m.copy();m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=c,baseColorFactor=rgb+[255],metallicFactor=metal,roughnessFactor=rough));sc.add_geometry(m,node_name=n,geom_name=n)
for n,m in {**B,**{k:C[k] for k in ('Case','Lid')}}.items(): add(m,n.replace(' ','_'),col[n],.35 if col[n]=='#D9A83A' else 0,.35 if col[n]=='#D9A83A' else .65)
cy=lambda r,p,q:cylinder(r,segment=[p,q],sections=48);bx=lambda lo,hi:box(bounds=[lo,hi])
U=lambda *a:trimesh.boolean.union(list(a),engine='manifold')
D=lambda a,*b:trimesh.boolean.difference([a]+list(b),engine='manifold')
add(D(U(cy(15,[0,8,39],[0,8,55]),cy(14,[0,8,35],[0,8,39.5]),cy(4.5,[0,0,54],[0,0,56.5]),cy(3.5,[-17.5,8,54.2],[-17.5,8,55]),cy(3.5,[17.5,8,54.2],[17.5,8,55]),bx([-17.5,4.5,54.2],[17.5,11.5,55])),cy(2.1,[-17.5,8,50],[-17.5,8,60]),cy(2.1,[17.5,8,50],[17.5,8,60])),'motor__body','#B9C0C6',.6,.35)
add(bx([-7.5,18,37],[7.5,26,54]),'motor__box','#2F7FD0')
add(U(cy(2.5,[0,0,55],[0,0,59]),trimesh.boolean.intersection([cy(2.5,[0,0,58.9],[0,0,65]),bx([-3,-1.5,58],[3,1.5,66])],engine='manifold')),'motor__shaft','#D8B25A',.7,.3)
add(bx([-18.4,-31.8,4.9],[12.6,3.2,6.5]),'driver__pcb','#1F8A4C');add(bx([-13,-12.7,6.5],[8,-5.7,10.5]),'driver__chip','#16181B');add(bx([-9,-22.7,6.5],[6,-16.7,13.5]),'driver__plug','#F2F2EC');add(bx([-9,-.7,6.5],[9,1.8,15]),'driver__pins','#2B2D31')
for k,x in enumerate((-6.9,-2.3,2.3,6.9)): add(U(cy(1.5,[x,-26.1,6.5],[x,-26.1,12]),trimesh.creation.icosphere(subdivisions=3,radius=1.5).apply_translation([x,-26.1,12])),'led__%d'%k,'#FF5A3C')
b=C['Light bar'].copy();v=b.vertices.copy();b.vertices=np.c_[v[:,0],v[:,2]-33.8,v[:,1]-60]
if b.volume<0:b.invert()
add(b,'bar__bar','#DCE9EE',0,.25)
add(bx([-8.75,8.6,18.4],[8.75,29.6,19.6]),'xiao__pcb','#17191C');add(bx([-6.2,10.5,19.6],[6.2,21.5,21.6]),'xiao__can','#C3CAD0',.6,.35);add(bx([-4.5,23.2,19.6],[4.5,31,22.8]),'xiao__usb','#C3CAD0',.7,.3)
add(U(cy(8.5,[0,-26.9,36],[0,-18,36]),bx([-19,-25.5,29],[-7,-24,43])),'pot__body','#C9752B');add(cy(3.5,[0,-33.5,36],[0,-26.9,36]),'pot__bush','#C3CAD0',.7,.35);add(D(cy(3,[0,-42,36],[0,-33.4,36]),bx([-.5,-43,30],[.5,-35,42])),'pot__shaft','#D5DADE',.7,.35)
add(cylinder(5.8,segment=[[0,-31.6,36],[0,-29.65,36]],sections=6),'nut__nut','#AEB6BD',.8,.3)
def put(n,node,c,f):
    m=C[n].copy();m.vertices=f(m.vertices)
    if m.volume<0:m.invert()
    add(m,node,c)
q=np.radians(-45);rot=lambda x,z:(x*np.cos(q)-z*np.sin(q),x*np.sin(q)+z*np.cos(q))
def kn(x0,y0,ytop):
    def f(v):
        x,z=rot(v[:,0]-x0,v[:,1]-y0);return np.c_[x,ytop+v[:,2],z+36]
    return f
put('Knob 5.5 mm','knob__knob','#F47A20',kn(80,0,-45.2));put('Marker dot','knob__pointer','#EFE9DB',lambda v:(lambda x,z:np.c_[x,-45.2-v[:,2],z+36])(*rot(v[:,0]-80,v[:,1]-40+7.6)))
for k,x in enumerate((-17.5,17.5)): put('Motor screw 1','screws__%d'%k,'#F47A20',lambda v,x=x:np.c_[v[:,0]-80+x,v[:,1]-60+8,v[:,2]-2+54.2])
put('Speed marks','marks__marks','#EFE9DB',lambda v:np.c_[v[:,0]-140,-32.4-v[:,2],v[:,1]-40+0])
add(cy(1.5,[0,0,66.45],[0,0,66.45+P['rod_len']]),'rod__rod','#D8A94A',.8,.25)
sc.export('/Users/rcb/Documents/dev-personal/kebabstick/docs/model.glb');json.dump(P,open('/Users/rcb/Documents/dev-personal/kebabstick/docs/parts.json','w'))
