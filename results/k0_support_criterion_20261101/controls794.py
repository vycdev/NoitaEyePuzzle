print('794_CONTROLS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
import copy
import criterion794 as C
import pipeline794 as P
from validator794 import validate
from observer794 import observe

STATE=dict(controls_pass=True,input_complete=True,stages_complete=True,pilot_pass=True,
           proof_complete=True,exhaustive_agreement=True,actual_generator_complete=False)
def fixture(id,S,R,F,WF,WN):
    return dict(id=id,S=S,read=R,regionF=F,regionN=[p for p in range(len(S)) if p not in F],
                WF=WF,WN=WN,steps=8,cap=100000)
def fixtures():
    return [
      fixture('legal_identity',[0,1,2,3,4,5],[0,1],[0,1,2],[0,1],[3,4]),
      fixture('composition_inverse',[1,2,0,4,5,3],[0,1],[0,1,2],[0,1],[3,4]),
      fixture('fixed_preimage',[0,1,2,3],[0],[0,1],[1],[2,3]),
      fixture('parity',[0,1],[0],[0],[0],[1]),
      fixture('no_escape',[0,1,2],[0,1],[0,1],[0,1],[]),
      fixture('already_outside_read',[2,3,0,1],[0,1],[0,1],[0,1],[]),
      fixture('empty_support',[1,0],[0],[0],[],[]),
      fixture('singleton_support',[1,0],[0],[0],[0],[]),
      fixture('empty_read',[1,0],[],[0],[0],[1]),
      fixture('empty_universe',[],[],[],[],[]),
      fixture('shared_support_all_letters',[0,1,2,3,4],[0,1,2],[0,1,2],[0,1,2],[3,4]),
    ]
def validate_row(x,row,state=STATE):
    row=json.loads(json.dumps(row,allow_nan=False))
    f=P.finalize(state)
    text=P.report(row,f)
    parsed=P.parse_report(text)
    validate(x,row,parsed)
    return text
def rejected(name,fn):
    try:fn()
    except (ValueError,AssertionError,KeyError,TypeError):return dict(name=name,rejected=True)
    raise AssertionError('CONTROL_MUTATION_NOT_REJECTED: '+name)

def run(outdir=None):
    outdir=D if outdir is None else Path(outdir)
    outdir.mkdir(parents=True,exist_ok=True)
    checkpoint('stage0_controls_before')
    expected=[True,True,False,False,False,True,False,False,True,True,True]
    rehearsals=[];jobs=[];by={}
    for x,want in zip(fixtures(),expected,strict=True):
        a,row,f,text,parsed=P.chain(canonical(x),STATE)
        assert row['proposal_language_possible']==want
        validate(a,row,parsed)
        write(outdir/'generated'/'controls'/f"{x['id']}.json",dict(input=a,row=row,final=f))
        (outdir/'generated'/'controls'/f"{x['id']}.md").write_text(text)
        by[x['id']]=(a,row)
        for v in row['letters']:
            if v['possible']:
                _,U=C.replay(a,v['tape'])
                assert U==observe(a['S'],v['tape'])['action']
                jobs.append(dict(kind='replay',id=x['id']+'_'+str(v['letter']),S=a['S'],read=a['read'],letter=v['letter'],tape=v['tape']))
        rehearsals.append(dict(id=x['id'],expected=want,observed=row['proposal_language_possible'],all_chain_stages=True))
    mutations=[]
    x,row=by['composition_inverse']
    bad=copy.deepcopy(row)
    v=bad['letters'][1];T,U=C.replay(x,v['tape'])
    v['action']=[T[p] for p in x['S']]
    assert v['action']!=U
    mutations.append(rejected('S_T_order_reversal',lambda:validate_row(x,bad)))
    bad=copy.deepcopy(row);bad['letters'][1]['inverse']=bad['letters'][1]['action'][:]
    assert bad['letters'][1]['inverse']!=row['letters'][1]['inverse']
    mutations.append(rejected('omitted_inverse',lambda:validate_row(x,bad)))
    bad=copy.deepcopy(row);bad['letters'][0]['preimage']=x['S'][x['read'][0]]
    mutations.append(rejected('forward_image_used_for_preimage',lambda:validate_row(x,bad)))
    x,row=by['legal_identity'];bad=copy.deepcopy(row);bad['letters'][0]['tape'][0]=[0,5]
    mutations.append(rejected('unrestricted_swaps',lambda:validate_row(x,bad)))
    x,row=by['parity'];bad=copy.deepcopy(row)
    v=bad['letters'][0];v.update(possible=True,certificate=None,tape=[[0,1]]+[[0,0]]*7,escape_site=1,
                               action=[1,0],inverse=[1,0])
    bad['proposal_language_possible']=True
    mutations.append(rejected('unadmitted_self_swap_parity_padding',lambda:validate_row(x,bad)))
    x,row=by['fixed_preimage'];bad=copy.deepcopy(row);bad['letters'][0]['certificate']='CAP_EXHAUSTED'
    mutations.append(rejected('cap_as_proof',lambda:validate_row(x,bad)))
    x,row=by['legal_identity'];bad=copy.deepcopy(row);bad['cap_success_probability']='LIKELY'
    mutations.append(rejected('existential_as_likely',lambda:validate_row(x,bad)))
    mutations.append(rejected('missing_as_zero',lambda:C.parse(canonical({k:v for k,v in x.items() if k!='WN'}))))
    text=validate_row(x,row)
    mutations.append(rejected('rendered_missing_probability_as_zero',lambda:validate(x,row,P.parse_report(text.replace('NOT_MEASURED','0',1)))))
    mutations.append(rejected('rendered_credits',lambda:validate(x,row,P.parse_report(text.replace('RECOVERY_CREDIT: 0','RECOVERY_CREDIT: 1')))))
    mutations.append(rejected('missing_finalizer_state',lambda:P.finalize({})))
    # Rehearse EVERY first-match label through real serialization, render and parser.
    states=[dict(STATE,controls_pass=False,input_complete=False,pilot_pass=False),
            dict(STATE,input_complete=False,stages_complete=False,pilot_pass=False),
            dict(STATE,stages_complete=False,pilot_pass=False),dict(STATE,pilot_pass=False),
            dict(STATE,actual_generator_complete=True),STATE]
    labelrows=[]
    for s,want in zip(states,P.LABELS,strict=True):
        a,row,f,text,parsed=P.chain(canonical(fixtures()[0]),s)
        assert f['label']==want==parsed['label']
        validate(a,row,parsed)
        labelrows.append(dict(state=s,final=f,parsed=parsed))
    # A supplied N83 base through the ACTUAL RA12 constructor and K0 adapter.
    n=83;S=[(i+1)%n for i in range(n)];base=dict(deck=list(range(n)),read=[0,1,2],S=S,
                                            regionF=list(range(41)),regionN=list(range(41,83)))
    jobs.append(dict(kind='supplied_base',id='actual_RA12_K0',base=base,trial=794000000))
    native_in=outdir/'generated/controls/native_input.json';native_out=outdir/'generated/controls/native_output.json'
    write(native_in,jobs)
    node(D/'native794.cjs',[native_in,native_out],timeout=60)
    native=read(native_out)
    for q,z in zip(jobs,native,strict=True):
        if q['kind']=='replay':
            phys=observe(q['S'],q['tape'])
            assert z['U']==phys['action'] and z['accepted']
        else:
            assert z['H']==0 and len(z['tapes'])==3
            for a,tape in enumerate(z['tapes']):
                assert len(tape)==8 and all(p!=q for p,q in tape)
                phys=observe(z['S'],tape)
                assert phys['action']==z['actions'][a]
                assert all(phys['action'][p]!=z['read'][a] for p in z['read'])
    assert all(p.poll() is not None for p in CHILDREN)
    receipt=dict(status='PASS',rehearsals=rehearsals,mutations=mutations,
       labels=labelrows,native_replays=len(jobs)-1,actual_constructor_supplied_bases=1,
       controls_before_enumeration=True,children_collected=True,
       independent_observer_before_constructor_sha=(D/'OBSERVER_BEFORE_CONSTRUCTOR.sha256').read_text().strip())
    write(outdir/'CONTROLS.json',receipt)
    seal={p.name:sha(p) for p in [D/'PROTOCOL.json',D/'criterion794.py',D/'pipeline794.py',
           D/'validator794.py',D/'observer794.py',D/'controls794.py',D/'native794.cjs']}
    write(outdir/'CONTROL_SEAL.json',dict(status='PASS',hashes=seal,
          control_receipt_sha256=sha(outdir/'CONTROLS.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    checkpoint('stage0_controls_complete',rehearsals=len(rehearsals),mutations=len(mutations),labels=len(labelrows))
if __name__=='__main__':
    try:run(Path(sys.argv[1]) if len(sys.argv)>1 else None)
    except BaseException as e:
        write(D/'FAILED_CONTROL.json',dict(stage='stage0',error=repr(e)))
        raise
