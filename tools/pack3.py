import sys,re,os,json,zipfile
spec=json.load(open(sys.argv[1]))
tmpl,prof=spec['template'],spec['profiles']
t=zipfile.ZipFile(spec['source']).read('3D/3dmodel.model').decode('utf-8')
bodies=[]
for m in re.finditer(r'<object\b([^>]*)>(.*?)</object>',t,re.S):
    name=re.search(r'name="([^"]*)"',m.group(1)).group(1)
    vs=[tuple(map(float,v)) for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',m.group(2))]
    ts=[tuple(map(int,x)) for x in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',m.group(2))]
    bodies.append((name,vs,ts))
ex=spec.get('exclude',[])
bodies=[b for b in bodies if not any(b[0]==q or (q.endswith('*') and b[0].startswith(q[:-1])) for q in ex)]
for src in spec.get('extra_sources',[]):
    t2=zipfile.ZipFile(src).read('3D/3dmodel.model').decode('utf-8')
    for m in re.finditer(r'<object\b([^>]*)>(.*?)</object>',t2,re.S):
        name=re.search(r'name="([^"]*)"',m.group(1)).group(1)
        vs=[tuple(map(float,v)) for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',m.group(2))]
        ts=[tuple(map(int,x)) for x in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',m.group(2))]
        bodies.append((name,vs,ts))
print('source bodies',len(bodies))
def stats(P,ts):
    s=0
    for a,b,c in ts:
        A,B,C=P[a],P[b],P[c]
        s+=A[0]*(B[1]*C[2]-B[2]*C[1])-A[1]*(B[0]*C[2]-B[2]*C[0])+A[2]*(B[0]*C[1]-B[1]*C[0])
    key={}; ids=[key.setdefault(v,len(key)) for v in P]; e={}
    for a,b,c in ts:
        for u,w in ((a,b),(b,c),(c,a)): e[(ids[u],ids[w])]=e.get((ids[u],ids[w]),0)+1
    op=sum(1 for (u,w),n in e.items() if e.get((w,u),0)!=n)
    lo=[round(min(p[i] for p in P),3) for i in range(3)]; hi=[round(max(p[i] for p in P),3) for i in range(3)]
    return lo,hi,round(s/6,2),op
c=json.load(open(os.path.join(tmpl,'Metadata/project_settings.config')))
bed=max(float(p.split('x')[0]) for p in c['printable_area']); stride=bed*1.2
used=set(); meshes=[]; objs=[]; pid=0
for o in spec['objects']:
    parts=[]; xs=[];ys=[];zs=[]
    for p in o['parts']:
        vs=[];ts=[]
        for bi,(name,bv,bt) in enumerate(bodies):
            if bi in used: continue
            if any(name==q or (q.endswith('*') and name.startswith(q[:-1])) for q in p['match']):
                used.add(bi); off=len(vs); M=o.get('xform'); vs+=([(M[0][0]*x+M[0][1]*y+M[0][2]*z,M[1][0]*x+M[1][1]*y+M[1][2]*z,M[2][0]*x+M[2][1]*y+M[2][2]*z) for x,y,z in bv] if M else bv); ts+=[(a+off,b+off,c2+off) for a,b,c2 in bt]
        pid+=1; lo,hi,v,op=stats(vs,ts)
        print(o['name'],'/',p['name'],'verts',len(vs),'tris',len(ts),'bbox',lo,hi,'vol',v,'open edges',op)
        xs+=[lo[0],hi[0]]; ys+=[lo[1],hi[1]]; zs.append(lo[2]); parts.append([pid,p,vs,ts])
    cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    zm=min(zs); o['_size']=(max(xs)-min(xs),max(ys)-min(ys))
    for q in parts: q[2]=[(x-cx,y-cy,z-zm) for x,y,z in q[2]]; meshes.append((q[0],q[2],q[3]))
    objs.append((o,parts))
byp={}
for o,parts in objs: byp.setdefault(o.get('plate',1),[]).append(o)
for pl,os_ in byp.items():
    todo=sorted([o for o in os_ if 'pos' not in o],key=lambda o:-o['_size'][1]); x=y=20.0; rowh=0
    for o in todo:
        w,d=o['_size']
        xmax=145 if (pl in spec.get('tower_plates',[]) and y+d>185) else bed-18
        if x+w>xmax: x=20.0; y+=rowh+5; rowh=0
        o['pos']=[x+w/2,y+d/2]; x+=w+5; rowh=max(rowh,d)
        if y+d>bed-12: print('PLATE OVERFLOW',pl,o['name'])
print('unused bodies',[bodies[i][0] for i in range(len(bodies)) if i not in used][:5])
NS='xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
objmodel='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" %s><resources>'%NS
for i,vs,ts in meshes:
    objmodel+='<object id="%d" type="model"><mesh><vertices>'%i+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%v for v in vs)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%x for x in ts)+'</triangles></mesh></object>'
objmodel+='</resources><build/></model>'
import math
npl=max(o.get('plate',1) for o,_ in objs); ncol=int(math.ceil(math.sqrt(npl)))
res='';items='';ms='<?xml version="1.0" encoding="UTF-8"?>\n<config>\n';plates={}
for k,(o,parts) in enumerate(objs):
    oid=100+k; pl=o.get('plate',1); px,py=o.get('pos',[bed/2,bed/2])
    res+='  <object id="%d" p:UUID="%08d-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <components>\n'%(oid,oid)
    for q in parts: res+='    <component p:path="/3D/Objects/object_1.model" objectid="%d" p:UUID="%04d0000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'%(q[0],q[0])
    res+='   </components>\n  </object>\n'
    items+='  <item objectid="%d" p:UUID="%08d-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 %.4f %.4f 0" printable="1"/>\n'%(oid,oid,px+((pl-1)%ncol)*stride,py-((pl-1)//ncol)*stride)
    ms+='  <object id="%d">\n    <metadata key="name" value="%s"/>\n    <metadata key="extruder" value="%d"/>\n'%(oid,o['name'],parts[0][1]['extruder'])
    for kk,vv in o.get('settings',{}).items(): ms+='    <metadata key="%s" value="%s"/>\n'%(kk,vv)
    for q in parts:
        ms+='    <part id="%d" subtype="normal_part">\n      <metadata key="name" value="%s"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="%d"/>\n    </part>\n'%(q[0],q[1]['name'],q[1]['extruder'])
    ms+='  </object>\n'
    plates.setdefault(pl,[]).append('    <model_instance>\n      <metadata key="object_id" value="%d"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="%d"/>\n    </model_instance>\n'%(oid,500+k))
names=spec.get('plate_names',{})
for pl in sorted(plates): ms+='  <plate>\n    <metadata key="plater_id" value="%d"/>\n    <metadata key="plater_name" value="%s"/>\n    <metadata key="locked" value="false"/>\n'%(pl,names.get(str(pl),''))+''.join(plates[pl])+'  </plate>\n'
ms+='</config>\n'
root='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" %s>\n <metadata name="Application">BambuStudio-02.03.00.70</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">%s</metadata>\n <resources>\n%s </resources>\n <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n%s </build>\n</model>\n'%(NS,spec['title'],res,items)
def load(kind,name):
    d=json.load(open(os.path.join(prof,kind,name+'.json'))); o={}
    if d.get('inherits'): o.update(load(kind,d['inherits']))
    o.update(d); return o
skip={'name','inherits','from','setting_id','instantiation','type','compatible_printers','description','filament_id','include'}
for k,v in load('process',spec['process']).items():
    if k in skip: continue
    if k in c and isinstance(c[k],list) and not isinstance(v,list): v=[v]
    if k in c and not isinstance(c[k],list) and isinstance(v,list) and len(v)==1: v=v[0]
    c[k]=v
c['print_settings_id']=spec['process']
diff=[]
for k,v in spec.get('overrides',{}).items(): c[k]=v; diff.append(k)
for k,v in spec.get('raw',{}).items(): c[k]=v
fils=spec['filaments']; n=len(fils)
base=load('filament',c['filament_settings_id'][0]); fk=set(base.keys())
keep={'filament_nozzle_map','filament_volume_map'}
per={k:list(v) for k,v in c.items() if isinstance(v,list) and v and k not in keep and (k in fk or k.startswith('filament_'))}
for k,v in per.items():
    m=len(v); out=[]
    for f in fils:
        seg=list(v)
        if f.get('profile'):
            P=load('filament',f['profile'])
            if k in P and k not in skip:
                pv=P[k]
                if not isinstance(pv,list): pv=[pv]
                seg=pv if len(pv)==m else ([pv[0]]*m if len(pv)==1 else seg)
                if k=='filament_extruder_variant': seg=list(v)
            if k=='filament_settings_id': seg=[f['profile']]
            if k=='filament_ids': seg=[P.get('filament_id',v[0])]
        out+=seg
    c[k]=out
for k in keep:
    if k in c and isinstance(c[k],list) and len(c[k])<n: c[k]=list(c[k])+[c[k][-1]]*(n-len(c[k]))
m=len(per['filament_self_index'])
c['filament_self_index']=[str(i+1) for i in range(n) for _ in range(m)]
ne=len(c.get('nozzle_diameter',['0.4']))
c['flush_volumes_matrix']=[('0' if i==j else '300') for _ in range(ne) for i in range(n) for j in range(n)]
c['flush_volumes_vector']=['140']*(2*n)
cols=[f['colour'] for f in fils]
c['filament_colour']=cols
if 'filament_multi_colour' in c: c['filament_multi_colour']=cols
c['different_settings_to_system']=[';'.join(diff)]+['']*(n+1)
print('process',c['print_settings_id'],'layer',c['layer_height'],{k:c[k] for k in diff})
print('filaments',c['filament_settings_id'],c['filament_type'],c['filament_ids'],'nozzle temps',c['nozzle_temperature'][::m] if len(c['nozzle_temperature'])==n*m else c['nozzle_temperature'],'textured bed',c.get('textured_plate_temp'))
out=spec['out']
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml',open(os.path.join(tmpl,'[Content_Types].xml'),'rb').read())
    z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model',root)
    z.writestr('3D/_rels/3dmodel.model.rels','<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/Objects/object_1.model',objmodel)
    z.writestr('Metadata/model_settings.config',ms)
    z.writestr('Metadata/project_settings.config',json.dumps(c,indent=4))
print('wrote',out,os.path.getsize(out))
