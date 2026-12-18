"""Sets the as-built colours (Dec 2026 photos) in the print specs, docs/model.glb and docs/parts.json.
Run from the project root: python3 tools/recolour.py, then pack3.py for each spec."""
import json, struct, re
BRONZE, ORANGE, RED, BLUE, YELLOW = '#8F5E3A', '#FF6A13', '#D12A2A', '#1F5FD0', '#F5B800'
MGREEN, MGOLD, GALAXY, SILVER, CLEAR = '#2E6B4C', '#C9A27C', '#3B665E', '#A6A9AA', '#DCE9EE'
GEN, BASIC = 'Generic PLA @BBL X2D', 'Bambu PLA Basic @BBL X2D 0.4 nozzle'

def bead(n):  # name -> (plate, colour)
    if n.startswith('Body segment') or n == 'High finial tip': return 1, BRONZE
    if n.startswith('Body flare'): return 2, ORANGE
    if n.endswith(' sell') or n in ('Low finial dome', 'SuperTrend dome', 'High finial bowl'): return 3, RED
    if n in ('Low test disc', 'EMA 21 bar', 'SMA 20 flower', 'High test bar'): return 4, BLUE
    if n.startswith('Spacer') or n.startswith('Bollinger'): return 5, YELLOW
    if n.startswith('Pedestal ring'): return 7, MGOLD
    return 6, MGREEN  # buy halves, pedestal, pearls, EMA 9 bar, SuperTrend flower, finial bowl and dome

p = 'tools/specs/beads_120mm_spec.json'; d = json.load(open(p))
d['filaments'] = [{'colour': c, 'profile': f} for c, f in [(BRONZE, GEN), (ORANGE, BASIC), (RED, BASIC), (BLUE, BASIC), (YELLOW, BASIC), (MGREEN, GEN), (MGOLD, GEN)]]
d['plate_names'] = {'1': 'Bronze (PLA Metallic)', '2': 'Orange (PLA Basic)', '3': 'Red (PLA Basic)', '4': 'Blue (PLA Basic)', '5': 'Yellow (PLA Basic)', '6': 'Metallic Green (PLA Metallic)', '7': 'Pedestal cover rings - Metallic Gold'}
for o in d['objects']:
    pl, _ = bead(o['name']); o['plate'] = pl; o.pop('pos', None)
    for q in o['parts']: q['extruder'] = pl
json.dump(d, open(p, 'w'), indent=1)

p = 'tools/specs/case_stepper_spec.json'; d = json.load(open(p))
d['filaments'] = [{'colour': GALAXY, 'profile': 'Bambu PLA Galaxy @BBL X2D'}, {'colour': SILVER, 'profile': GEN}, {'colour': MGREEN, 'profile': GEN}, {'colour': CLEAR, 'profile': 'Bambu PETG Translucent @BBL X2D'}, {'colour': MGOLD, 'profile': GEN}]
d['plate_names'] = {'1': 'Case + lid - Galaxy Green', '2': 'Knobs + motor screws - Silver', '3': 'Speed marks + marker dots - Metallic Green', '4': 'Light bar - Clear PETG', '5': 'Jacket - Metallic Gold', '6': 'Groove filler - Galaxy Green'}
for o in d['objects']:
    if o['name'].startswith('Jacket'):
        for q in o['parts']: q['extruder'] = 5
json.dump(d, open(p, 'w'), indent=1)

p = 'tools/specs/nameplate_spec.json'; d = json.load(open(p))
d['filaments'] = [{'colour': BRONZE, 'profile': GEN}, {'colour': BRONZE, 'profile': GEN}]
d['plate_names'] = {'1': 'Nameplate - Bronze, one colour'}
json.dump(d, open(p, 'w'), indent=1)

# web model
clean = lambda s: s.replace(' ', '_').replace('.', '')
p = 'docs/parts.json'; info = json.load(open(p)); col = {}
for q in info['parts']:
    q['colour'] = bead(q['name'])[1]; col[clean(q['name'])] = q['colour']
json.dump(info, open(p, 'w'))
col.update({'Case': GALAXY, 'Lid': GALAXY, 'knob__knob': SILVER, 'knob__pointer': MGREEN, 'screws__0': SILVER, 'screws__1': SILVER, 'marks__marks': MGREEN})
b = open('docs/model.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); rest = b[20 + n:]
lin = lambda h: [round(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) / 255 > .04045 else int(h[i:i + 2], 16) / 255 / 12.92, 5) for i in (1, 3, 5)] + [1]
mats = {m['name'][:7].upper(): i for i, m in enumerate(j['materials'])}
def mat(h):
    if h not in mats:
        j['materials'].append({'name': h, 'pbrMetallicRoughness': {'baseColorFactor': lin(h), 'metallicFactor': 0, 'roughnessFactor': .6}, 'doubleSided': True}); mats[h] = len(j['materials']) - 1
    return mats[h]
k = 0
for nd in j['nodes']:
    h = col.get(clean(nd.get('name', '')))
    if h and 'mesh' in nd:
        for pr in j['meshes'][nd['mesh']]['primitives']: pr['material'] = mat(h)
        k += 1
s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
open('docs/model.glb', 'wb').write(b[:8] + struct.pack('<I', 12 + 8 + len(s) + len(rest)) + struct.pack('<I', len(s)) + b'JSON' + s + rest)
print('recoloured', k, 'nodes')
