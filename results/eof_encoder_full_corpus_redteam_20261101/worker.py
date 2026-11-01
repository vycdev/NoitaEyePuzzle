print('STEP837_FIRST_STATEMENT',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
signal.signal(signal.SIGALRM,signal.SIG_DFL)
import os,sys,json,time,hashlib,ast,subprocess,math,runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'),PYTHONPYCACHEPREFIX=str(ROOT/'generated/cache'))
from corpus import corpus,counts
from route import build,canonical
from consumer import check

STREAMS=('OBJECT.json','DECISION.json','REPORT.md','CONSUMER.json')
MINI_FAULTS=('opening','cost','wrong_copy','empty','nochange','zero','report','suppress','cap')
PHYSICAL=('omit_input','omit_output','fixed_reset')

def save(path,obj): path.write_bytes(canonical(obj))
def sha(data): return hashlib.sha256(data).hexdigest()
def run_catalogue(folder,engine='A',mini=False,fault='none',companion='none'):
    assert not folder.exists(), 'storage must be empty; never overwrite outcomes'
    folder.mkdir(parents=True)
    begin=time.process_time(); obj,decision,report=build(engine,mini,fault,companion)
    blobs=dict(zip(STREAMS[:3],(canonical(obj),canonical(decision),report)))
    # All physical, map, inverse, boundary, decision and full report bytes exist first.
    for name,data in blobs.items(): (folder/name).write_bytes(data)
    result=check(report,blobs['OBJECT.json'],blobs['DECISION.json'])
    blobs['CONSUMER.json']=canonical(result); (folder/'CONSUMER.json').write_bytes(blobs['CONSUMER.json'])
    seal={name:dict(bytes=len(data),sha256=sha(data)) for name,data in blobs.items()}
    save(folder/'SEAL.json',seal)
    receipt=dict(engine=engine,mini=mini,fault=fault,companion=companion,
                 cpu=time.process_time()-begin,consumer=result,seal=seal)
    save(folder/'RECEIPT.json',receipt)
    return receipt

def compare(left,right):
    # Both complete seals/consumers must pre-exist before any primary stream is opened.
    for d in (left,right):
        assert (d/'SEAL.json').exists() and (d/'CONSUMER.json').exists()
    streams={}; total=0
    for name in STREAMS:
        a=(left/name).read_bytes(); b=(right/name).read_bytes(); total+=len(a)
        streams[name]=dict(equal=a==b,bytes=len(a),sha256=sha(a))
    return dict(equal=all(s['equal'] for s in streams.values()),compared_bytes=total,streams=streams)

def precheck():
    full=counts(); mini=counts(True)
    assert (full['rows'],full['pairs'],full['blocks'])==(238,4386,165750)
    assert (mini['rows'],mini['pairs'],mini['blocks'])==(14,42,398)
    def label_bound(c):
        return 24*c['deck_entries']+16*c['block_labels']+8*c['prefix_labels']+8*c['boundary_labels']+40*c['source_labels']+4*c['nonempty_blocks']+2*c['source_block_checks']
    fullb=label_bound(full); minib=label_bound(mini)
    # Counts include build, render/parser, final consumer, physical checks and pair aggregation.
    out=dict(schema=1,full=full,mini=mini,lawful_full_catalogues=4,physical_fault_full_catalogues=3,
             mini_catalogues=13,inclusive_labels_bound=7*fullb+13*minib+1500000,
             inclusive_source_law_occurrences_bound=12*(7*full['rows']+13*mini['rows']),
             inclusive_pair_occurrences_bound=4*(7*full['pairs']+13*mini['pairs']),
             inclusive_block_occurrences_bound=4*(7*full['blocks']+13*mini['blocks']),
             catalogue_label_bound=fullb,mini_label_bound=minib,
             inclusive_catalogue_bytes_bound=7*24000000+13*1000000,
             compare_bytes_bound=2*24000000+1000000,
             CPU_allowance=150,forecast='2*(150+measured_CPU+launch_tails+2*max(full_pilot_catalogue_CPU)+20)<600',
             label_bound_terms='24 deck-entry passes including physical encode/decode/reencode, forward representation, cached inverse maps, report/parser and consumer;16 copied-label passes (producer7, consumer9) through fused per-position literal/partition/covariance/fixed-map checks, with NO block slices;8 common-boundary-label passes;8 all-pair boundary-label passes;40 source-label passes;4 nonempty-block references;2 source-block-comparison passes;1500000 preparation/wrong-mini-map/comparison reserve. Pair/block occurrence bound4 includes generation, aggregate, parser, consumer. Canonical byte bounds account for duplicated full report/object and consumer/seals.',
             no_transduction=True)
    save(ROOT/'generated/PRECHECK_latest_attempt.json',out)
    assert out['inclusive_labels_bound']<=25000000 and out['inclusive_source_law_occurrences_bound']<=100000, out
    # A compact JSON integer uses <=3 bytes for all specified labels, sources and indices.
    # A block <=128bytes; row deck data <=32bytes/deck-entry; pair <=4096bytes.
    byte_formula=2*(128*full['blocks']+32*full['deck_entries']+4096*full['pairs'])
    out['loose_byte_formula']=byte_formula
    # Actual prospective 24MB cap is superseded by the independent loose schema bound:
    out['inclusive_catalogue_bytes_bound']=7*byte_formula+13*1000000
    out['compare_bytes_bound']=2*byte_formula+1000000
    out['cost_upper_bounds']=[dict(N=n,A=a,global_naming_bits=(math.factorial(n)-1).bit_length(),
                                 per_body_boundary_bits=(math.factorial(n)-1).bit_length(),
                                 key_and_boundary_are_distinct=True,actual_recovered_bits=0)
                              for n,a in ((7,2),(11,3),(83,27),(83,30))]
    for f in ROOT.glob('*.py'): ast.parse(f.read_text(),filename=str(f))
    save(ROOT/'PRECHECK.json',out); print(json.dumps(out),flush=True)

def controls():
    d=ROOT/'generated/controls'; results={}
    for engine in ('A','B'): results['lawful_'+engine]=run_catalogue(d/('lawful_'+engine),engine,True)
    equality=compare(d/'lawful_A',d/'lawful_B')
    for fault in MINI_FAULTS: results[fault]=run_catalogue(d/fault,'A',True,fault)
    results['naming']=run_catalogue(d/'naming','A',True,companion='naming')
    results['ending']=run_catalogue(d/'ending','A',True,companion='ending')
    passing=all(results[x]['consumer']['accepted'] for x in ('lawful_A','lawful_B','naming','ending'))
    rejecting=all(not results[x]['consumer']['accepted'] and results[x]['consumer']['semantic_completed'] for x in MINI_FAULTS)
    out=dict(passed=passing and rejecting and equality['equal'],rehearsal_equality=equality,
             routes={k:dict(cpu=v['cpu'],accepted=v['consumer']['accepted'],semantic_completed=v['consumer']['semantic_completed'],
                    visited_rows=v['consumer']['visited_rows'],visited_pairs=v['consumer']['visited_pairs'],visited_blocks=v['consumer']['visited_blocks'],
                    errors=v['consumer']['errors'],first_witness=v['consumer']['first_witness']) for k,v in results.items()},
             companions='whole-rule naming and genuine E endings: zero naming-null sensitivity credit',
             categories=dict(mechanism_power='only full-pilot three physical corpora; suppression repeats omitted-output sensitivity',
                             theorem_interface=['opening','cost','wrong_copy'],integrity=['empty','nochange','zero','report','suppress','cap']))
    save(ROOT/'CONTROLS.json',out); assert out['passed'], 'required pre-pilot gate failed'

def pilot_gate():
    d=ROOT/'generated'; expected=counts(); results={}
    for name in ('pilot_A','pilot_B')+tuple('pilot_'+f for f in PHYSICAL):
        results[name]=json.loads((d/name/'RECEIPT.json').read_bytes())
    equality=compare(d/'pilot_A',d/'pilot_B')
    passed=equality['equal']
    for name,r in results.items():
        c=r['consumer']; legal=name in ('pilot_A','pilot_B')
        passed &= c['accepted']==legal and c['semantic_completed'] and c['visited_rows']==expected['rows'] and c['visited_pairs']==expected['pairs'] and c['visited_blocks']==expected['blocks']
    # Truthful same-length suffix intervention from the unchanged tiny source corpus.
    obj=json.loads((d/'pilot_A/OBJECT.json').read_bytes()); witness={}
    for law in ('B','E'):
        outs=[]
        for word in ([0,0],[0,1]):
            outs.append(next(r['wire'] for r in obj['rows'] if r['N']==7 and r['law']==law and r['w']==word))
        witness[law]=outs
    passed &= witness==dict(B=[[0,3],[0,4]],E=[[3,0],[4,1]])
    out=dict(passed=bool(passed),equality=equality,same_length_suffix_intervention=witness,
             routes={k:dict(cpu=v['cpu'],consumer=v['consumer'],seal=v['seal']) for k,v in results.items()},
             physical_faults_completed=3,full_semantic_checks_required=True,disclosed_not_blinded=True)
    save(ROOT/'PILOT.json',out); assert passed,'cold pilot required gate failed; stop without repairs'

def interrupt_child():
    def stop(signum,frame): print('OWN_INTERRUPT_COLLECTABLE',flush=True); raise SystemExit(0)
    signal.signal(signal.SIGINT,stop); print('INTERRUPT_READY',flush=True); signal.pause()

def rehearse_interrupt():
    cmd=['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B',str(ROOT.parent/'prefix_acceptance_normalizer_20261101/boot754.py'),str(ROOT/'worker.py'),'interrupt_child']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy())
    lines=[p.stdout.readline(),p.stdout.readline()]
    assert any('INTERRUPT_READY' in x for x in lines)
    p.send_signal(signal.SIGINT); stdout,stderr=p.communicate(timeout=20)
    out=dict(collected=True,returncode=p.returncode,forwarded_signal='SIGINT',only_new_own_handle=True,stdout=''.join(lines)+stdout,stderr=stderr)
    save(ROOT/'INTERRUPT.json',out); assert p.returncode==0 and 'OWN_INTERRUPT_COLLECTABLE' in stdout

def main():
    action=sys.argv[1]
    if action=='precheck': precheck()
    elif action=='interrupt_child': interrupt_child()
    elif action=='interrupt': rehearse_interrupt()
    elif action=='controls': controls()
    elif action=='catalogue':
        name,engine,fault=sys.argv[2:5]
        r=run_catalogue(ROOT/'generated'/name,engine,False,fault)
        print(json.dumps(dict(name=name,cpu=r['cpu'],accepted=r['consumer']['accepted'],errors=r['consumer']['errors'])),flush=True)
    elif action=='pilot_gate': pilot_gate()
    elif action=='main_compare':
        out=compare(ROOT/'generated/main_A',ROOT/'generated/rebuild_B')
        for name in ('main_A','rebuild_B'): assert json.loads((ROOT/'generated'/name/'CONSUMER.json').read_bytes())['accepted']
        save(ROOT/'MAIN_COMPARE.json',out); assert out['equal']
    elif action=='history': runpy.run_path(str(ROOT/'compare_history.py'),run_name='__main__')
    elif action=='delivery': runpy.run_path(str(ROOT/'finalize.py'),run_name='__main__')
    elif action=='artifact': runpy.run_path(str(ROOT.parents[1]/'scripts/check_artifact_budget.py'),run_name='__main__')
    else: raise ValueError(action)

if __name__=='__main__': main()
