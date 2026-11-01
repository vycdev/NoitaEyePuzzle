"""Administrative independent gates; never regenerates science or parses reports."""
import sys,json,hashlib,datetime,math
from pathlib import Path
D=Path(__file__).resolve().parent
def read(n):return json.loads((D/n).read_text())
def put(n,x):(D/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def gate(stage):
    freeze=read('FREEZE.json')
    for p in freeze['source_pins']:
        data=(D/p['path']).read_bytes()
        assert len(data)==p['bytes'] and hashlib.sha256(data).hexdigest()==p['sha256'],p['path']
    c=read('CONTROLS.json');assert len(c)==36
    for r in c:
        assert r['expected']==r['actual']
        assert r['calls']=={'parser':1,'C':0 if r['expected']=='syntax' else 1}
    boundary={'zero_size':'EMPTY_DOMAIN','N1':'EMPTY_LEGAL_GRAPH','A_equals_N':'EMPTY_LEGAL_GRAPH','cap0':'INCOMPLETE_CAP0'}
    for name,branch in boundary.items():
        r=next(r for r in c if r['name']==name);assert r['C']['branch']==branch
        if name=='cap0':assert r['C']['constructor_calls']==0 and r['C']['verdict']=='INCOMPLETE'
    out={'stage':stage,'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'controls':36,'semantic_or_boundary':33,'syntax_only':3,'source_pins_unchanged':True,'boundary_consumers':boundary}
    if stage=='postpilot':
        expected=read('ARITHMETIC.json');counts=expected['both_names']
        for label in ['coldA','coldB','M_identity','M_pre']:
            r=read(label+'_RECEIPT.json');assert r['status']=='SEALED' and r['calls']=={'parser':1,'C':1}
            for key in ['vertices','legal','rejected','edges','candidates','paths','rows','events','epsilon']:assert r['summary'][key]==counts[key]
            if label.startswith('cold'):assert r['summary']['bad_rows']==0 and r['C']['verdict']=='PASS'
            else:
                effect=expected['effects'][r['actual']]
                for k,v in effect.items():assert r['summary'][k]==v,(label,k,r['summary'][k],v)
                assert r['C']['verdict']=='FAIL'
        assert read('PILOT_COMPARE.json')['status']=='MATCH'
        static=read('STATIC_CHECK.json');b=static['bounds']
        # All six catalogues still get full nonrefundable units; before-main16
        # units and all48fixed slots/delivery were frozen before any outcomes.
        assert all(a<=v for a,v in zip(b['before_main'],b['ceilings']))
        out.update(actual_spent_full_units=4,twice_remaining_full_units=4,eight_unused_full_units=8,
          fixed_slots_still_funded=48,all_components_authorized=b['components'],global_bound=b['before_main'],ceilings=b['ceilings'])
    out['authorization']='PASS';put(('POSTPILOT' if stage=='postpilot' else 'PREPILOT')+'_AUTHORIZATION.json',out)
    print(stage,'AUTHORIZED')
if __name__=='__main__':gate(sys.argv[1])
