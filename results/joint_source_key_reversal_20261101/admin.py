print('JOINT833_ADMIN_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable();signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent;GEN=BASE/'generated';sys.path.insert(0,str(BASE))
for z in ('TMPDIR','TMP','TEMP'):os.environ[z]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
import ast,json,hashlib,datetime,subprocess
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
SOURCES=['PROOF.md','PROTOCOL.md','LIMITS.json','INPUT_PINS.json','recipes.py','algorithms.py','consumer.py','science.py','supervise.py','admin.py']
def counts(m):
    laws=sum(sum(o['alphabet']**(n+int(o['timing']=='boundary')) for n in range(m['maxn']+1)) for o in m['observers'])
    paths=sum(2**n*m['n']*(len(m['keys']) if m['policy']=='persistent' else len(m['keys'])**(n+1)) for n in range(m['maxn']+1))
    return laws,paths
def main():
    mode=sys.argv[1]
    if mode=='prepare':
        for f in SOURCES:
            if f.endswith('.py'):ast.parse((BASE/f).read_text(),filename=f)
        from recipes import core,boundaries
        import copy
        cs=list(core());bs=list(boundaries());cl=sum(counts(m)[0] for m in cs);cp=sum(counts(m)[1] for m in cs)
        # Exact prospective execution itinerary, including every consumer and fault.
        itinerary=[]
        def add(label,m,mult=1):
            l,p=counts(m);itinerary.append(dict(route=label,bundles=mult,law_rows=l*mult,path_rows=p*mult))
        for m in cs:add('four_core_catalogues',m,4)
        for m in bs:add('control_baselines_AB',m,2)
        indices=[4,0,2,2,6,1,2,2,0,2]
        for name,i in zip(('inverse','source_factor','reset','timing','resample','zero','probability','report','suppress','cap'),indices):
            m=copy.deepcopy(bs[i])
            if name=='resample':m['policy']='resampled'
            # Charge full rows for zero omission and cap; this is a safe exact integer upper bound.
            add('fault_'+name,m)
        for i in (7,4,5):add('legal_companion',bs[i])
        for i in (2,6):add('pilot_real_AB_and_false_copy',bs[i],3)
        m=copy.deepcopy(bs[6]);m['policy']='resampled';add('pilot_resampled_real_AB',m,2)
        law=sum(x['law_rows'] for x in itinerary);paths=sum(x['path_rows'] for x in itinerary);bundles=sum(x['bundles'] for x in itinerary)
        rows=4*law+2*paths
        # 4 probability occurrences: producer, full report, parsed report, final
        # reference aggregate; 2 paths: physical producer and consumer parse.
        limit=dict(core_models=len(cs),ordered_pairs={'N3':2,'N4':24},source_kernels=3,observers=2,
                   core_law_rows_per_catalogue=cl,core_physical_paths_per_catalogue=cp,complete_catalogues=4,
                   max_control_attempts=1,max_bundles=bundles,max_persisted_law_rows=law,max_persisted_path_rows=paths,
                   max_inclusive_physical_row_occurrences=rows,physical_row_cap=100000,
                   row_counting='4*law (producer, report, parsed report, consumer aggregate) + 2*path (producer, consumer); zero stream uses one bit per law row, not duplicate probability rows. Ephemeral path arithmetic and byte comparisons are operations.',
                   byte_bound=1024*(4*law+2*paths)+131072*bundles+4000000,
                   byte_derivation='1024 per charged row occurrence + 131072 per bundle metadata/seal/work + 4000000 logs/receipts',
                   fraction_denominator_bound=2**20,max_fraction_print_characters=15,
                   operation_bound=100000000,
                   operation_derivation='<=1000 counted row/metadata/byte-hash/rational units per inclusive row + remaining metadata margin; files <= byte_bound; comparisons <= 2*byte_bound byte operations separately',
                   rational_operation_bound=10000000,byte_operation_bound=4*(1024*(4*law+2*paths)+131072*bundles+4000000),
                   cpu_cap=600,worker_cpu_limit=90,preparation_delivery_cpu_allowance=200,
                   hard_wall_end='2026-11-01T17:36:33Z',science_wall_cutoff='2026-11-01T17:06:33Z',paper_deadline='2026-11-01T15:36:33Z',
                   forecast_rule='2*(200 + measured supervisors/workers + 2 per launch + whole cold pilot with tails + 20) < 600')
        assert len(cs)==78 and cl==2340 and cp==4590
        assert rows<=100000,'BOUNDS_FAIL_STOP_BEFORE_OUTCOMES'
        write(BASE/'LIMITS.json',limit);write(BASE/'ITINERARY.json',itinerary)
        root=BASE.parents[1]
        names=['AGENTS.md','notes/HIDDEN_REVERSIBILITY_PROJECTION_20261101.md','results/hidden_reversibility_projection_20261101/PROOF.md','notes/MARATHON45_20261101.md','notes/IDEAS.md','data/research-map.json','results/prefix_acceptance_normalizer_20261101/boot754.py']
        write(BASE/'INPUT_PINS.json',{name:pin(root/name) for name in names})
        write(BASE/'START.json',dict(start_utc='2026-11-01T14:36:33Z',prepare_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_outcomes_opened=False,synthetic_only=True,proof_status='PAPER_COMPLETE'))
        print(json.dumps(limit),flush=True)
    elif mode=='pinfreeze':
        head=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD'],text=True).strip()
        raw=subprocess.check_output(['git','cat-file','commit',head]);p=GEN/('original_commit_'+head+'.txt');p.write_bytes(raw)
        write(BASE/'FROZEN_PINS.json',dict(original_commit=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={n:pin(BASE/n) for n in SOURCES+['ITINERARY.json']},raw_commit_pin=pin(p)))
        print(head,flush=True)
    elif mode=='verify':
        frozen=json.loads((BASE/'FROZEN_PINS.json').read_bytes())
        assert all(pin(BASE/n)==v for n,v in frozen['files'].items())
        write(BASE/'FROZEN_VERIFICATION.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_commit=frozen['original_commit'],files=len(frozen['files'])))
        print('FROZEN_BYTES_PASS',flush=True)
    elif mode=='manifest':
        ff={str(p.relative_to(BASE)):pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()}
        write(BASE/'GENERATED_MANIFEST.json',dict(files=ff,total_bytes=sum(v['bytes'] for v in ff.values())));print(len(ff),flush=True)
    else:raise ValueError(mode)
if __name__=='__main__':main()
