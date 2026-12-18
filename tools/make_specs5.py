"""usage: make_specs5.py BUILD_DIR PROJECT_DIR -> writes pack3 specs for the 120 mm stepper version"""
import json,sys,os
B,R=sys.argv[1:3]; P=json.load(open(B+'/parts.json'))['parts']
FLIP=[[1,0,0],[0,-1,0],[0,0,-1]]
M,SK,LT,GE='Bambu PLA Matte @BBL X2D','Bambu PLA Silk+ @BBL X2D','Bambu PLA Lite @BBL X2D','Generic PLA @BBL X2D'
F=[('#DE4343',M,'Scarlet Red (Bambu Matte)'),('#A9D8C0',GE,'Mint Green (ELEGOO Matte)'),('#0078BF',M,'Marine Blue (Bambu Matte)'),('#F47A20',LT,'Orange (Bambu Lite)'),('#E3D3B4',GE,'Beige (ELEGOO Matte)'),('#D9A83A',SK,'Gold (Bambu Silk+)')]
com=dict(template=R+'/tools/x2d_template',profiles='/Applications/BambuStudio.app/Contents/Resources/profiles/BBL')
def obj(n,plate,ext,flip): 
    o=dict(name=n,plate=plate,parts=[dict(name=n,match=[n],extruder=ext)])
    if flip:o['xform']=FLIP
    return o
def w(n,**k): json.dump({**com,**k},open(R+'/tools/specs/'+n+'.json','w'),indent=1)
fil=lambda L:[dict(colour=c,profile=p) for c,p,_ in L]
col=[f[0] for f in F]
ov={"enable_support":"0","brim_type":"no_brim","wall_generator":"arachne"}
w('beads_120mm_spec',source=B+'/beads.3mf',process='0.12mm High Quality @BBL X2D',title='Candlestick beads 120 mm, 3 mm rod',overrides={**ov,"sparse_infill_density":"20%"},filaments=fil(F),plate_names={str(i+1):f[2] for i,f in enumerate(F)},
  objects=[obj(p['name'],col.index(p['colour'])+1,col.index(p['colour'])+1,p['flip']) for p in P],out=R+'/print/Candlestick_120mm_beads_X2D.3mf')
K=[F[4],('#1B1B1D',LT,'Black (Bambu Lite)'),('#DCE9EE','Bambu PETG Translucent @BBL X2D','Clear PETG Translucent')]
w('case_stepper_spec',source=B+'/case.3mf',process='0.20mm Standard @BBL X2D',title='Candlestick stepper case',overrides={**ov,"sparse_infill_density":"15%"},filaments=fil(K),plate_names={'1':'Case - Beige','2':'Lid + knob parts - Black','3':'Light bar - Clear PETG'},
  objects=[obj('Case',1,1,False),obj('Lid',2,2,True),obj('Slit key',2,2,False),obj('Knob adapter',2,2,False),{**obj('Light bar',3,3,False),'settings':{'sparse_infill_density':'100%','layer_height':'0.2'}}],out=R+'/print/Candlestick_stepper_case_X2D.3mf')
w('fit_gauge_spec',source=B+'/gauge.3mf',process='0.12mm High Quality @BBL X2D',title='Fit gauge',overrides=ov,filaments=fil([F[4]]),plate_names={'1':'Fit gauge'},objects=[obj('Fit gauge',1,1,False)],out=R+'/print/Candlestick_fit_gauge_X2D.3mf')
