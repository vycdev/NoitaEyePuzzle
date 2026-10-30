"""Rebuild step638 tables without opening target material or generating new evidence."""
import os,sys
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
import collections,datetime,hashlib,json,pathlib,subprocess
from stats638 import ARMS,select,describe,power,finalizer,markdown
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
def read(p):return json.loads(p.read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def restored_rows():
    index=read(D/'MAIN_ROW_INDEX.json');lookup={}
    for path in index['files']:
        for r in read(D/path):lookup[r['id'],r['trial']]=r
    rows=[lookup[a,t] for a,t in index['order']]
    content=json.dumps(rows,sort_keys=True,indent=2,allow_nan=False)+'\n'
    assert hashlib.sha256(content.encode()).hexdigest()==index['aggregate_sha256']
    return rows,content
def main():
    rows,content=restored_rows();tables=describe(rows);assert canon(tables)==canon(read(D/'MAIN_TABLES.json'))
    gate=power(rows);saved=read(D/'POWER_GATE.json');assert canon(gate)==canon({k:v for k,v in saved.items() if k not in ('utc','no_eye_access')})
    # Saved Eye component COUNTS only. No source target, maps or packet is read.
    final=finalizer(rows,read(D/'EYE.json'));assert canon(final)==canon(read(D/'FINAL.json'))
    text=markdown(final,tables,saved);assert text==(D/'FINAL_TABLE.md').read_text()
    hist={}
    for arm in ARMS:
        hist[arm]={}
        for cls in ('ALL','R0','R1','R2','EN','FI'):
            rr=[r for r in rows if r['id']==arm] if cls=='ALL' else select(rows,arm,cls)
            hist[arm][cls]=dict(n=len(rr),components={t:dict(sorted(collections.Counter(r[t]['component'] for r in rr).items())) for t in ('A','B','F')},S2=dict(sorted(collections.Counter(r['S2'] for r in rr).items())),occupancy_count_opportunity_pairs=[dict(collections.Counter(f"{r['occupancy_counts'][j]}/{r['occupancy_opportunities'][j]}" for r in rr)) for j in (0,1)])
    # JSON object keys are strings. Normalize in-memory integer histogram keys
    # before canonical sorting, as the saved/read object already has been.
    assert canon(json.loads(json.dumps(hist)))==canon(read(D/'MAIN_DISTRIBUTIONS.json'))
    theory=read(D/'THEORY.json');comparison={arm:dict(observed_S2_mean=z['S2_mean'],uniform_common_suffix_counterfactual=36*32*(1-z['mean_fork_uniform_reader_fraction_moved']),difference_observed_minus_counterfactual=z['S2_mean']-36*32*(1-z['mean_fork_uniform_reader_fraction_moved'])) for arm,z in theory['main_decomposition'].items()}
    assert canon(comparison)==canon(read(D/'THEORY_COMPARISON.json')['arms'])
    out=G/'delivery_rebuild';out.mkdir(parents=True,exist_ok=True)
    for name,obj in [('MAIN_TABLES.json',tables),('MAIN_DISTRIBUTIONS.json',hist),('THEORY_COMPARISON.json',comparison),('POWER_GATE.json',gate),('FINAL.json',final)]: (out/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
    (out/'FINAL_TABLE.md').write_text(text)
    if '--restore-bulk-index' in sys.argv:(G/'MAIN_ROWS.json').write_text(content)
    if '--seed-replay' in sys.argv:
        counts={'en':0,'fi':0};trials=[]
        for _,t in read(D/'MAIN_ROW_INDEX.json')['order']:
            lang='en' if t%9<3 else 'fi'
            if t not in trials and counts[lang]<4:trials.append(t);counts[lang]+=1
        dest=G/('regenerate_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S'));dest.mkdir();jobs=[dict(id=a,trial=t,stage='main') for a,t in read(D/'MAIN_ROW_INDEX.json')['order'] if t in trials]
        (dest/'jobs.json').write_text(json.dumps(jobs));env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000')
        (G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True)
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker638.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(datetime.datetime.now(datetime.timezone.utc).timestamp()+3600)],cwd=ROOT,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        from stats638 import score
        from second523 import verify
        lookup={(r['id'],r['trial']):r for r in rows};n=chars=0
        with (dest/'packets.jsonl').open() as f:
            for line in f:
                q=json.loads(line);assert canon(score(q))==canon(lookup[q['id'],q['trial']]);chars+=verify(q);n+=1
        print(json.dumps(dict(seed_packets=n,physical_characters=chars)))
    print('PASS: row aggregate, all tables, eight-fold gate, finalizer and Markdown; zero target reads.')
if __name__=='__main__':main()
