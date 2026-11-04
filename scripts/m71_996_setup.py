"""Pin exact reused sources and inherited public-book inventory without Eye access."""
from m71_996_common import *
def main():
    paths=['scripts/m69_986_sweep.cpp','scripts/m69_986_native.py','scripts/m69c_989_engine.py','scripts/m69_986_source.py','scripts/alph969_source.py','scripts/alph971_source.py','scripts/m69_986_nulls.py','scripts/m69_986_nullcert.py','scripts/m69_986_null_kernel.cpp','scripts/m69_986_null_detect.cpp','scripts/efrt959_nulls.py','scripts/efrt959_frame.py','scripts/c1k1_eye_frame933.py','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json','notes/IDEAS.md','data/research-map.json']
    rows=[]
    for p in paths:
        h=sha(ROOT/p); committed=hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p])).hexdigest()
        assert h==committed, ('UNCOMMITTED_INPUT',p)
        rows.append(dict(path=p,sha256=h))
    fr=read(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json')
    assert fr['label']=='FRAMING_SOUND' and fr['packet_sha256']==PACKET_SHA
    inventory_paths=['results/marathon69_986_20261103/SOURCE_FREEZE.json','results/marathon69_986_20261103/SOURCES.json','results/m69c_989_20261103/SOURCE_FREEZE989.json','results/m69c_989_20261103/SOURCES989.json','results/marathon70_990_20261104/SOURCE_FREEZE990.json','results/marathon70_990_20261104/SOURCES990.json']
    ids=set(); hashes=set(); books=[]
    def walk(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if k in ['book','book_id','bid'] and isinstance(v,int): books.append(v)
                if k in ['excluded_ids','excluded_book_ids'] and isinstance(v,list): ids.update(z for z in v if isinstance(z,int))
                if k in ['gate_books','pilot_books'] and isinstance(v,list): ids.update(z for z in v if isinstance(z,int))
                walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
        elif isinstance(x,str):
            if re.fullmatch('[a-f0-9]{64}',x): hashes.add(x)
            for n in re.findall(r'(?:pg|epub/)(\d+)',x): ids.add(int(n))
    audit=[]
    for p in inventory_paths:
        walk(read(ROOT/p)); audit.append(dict(path=p,sha256=sha(ROOT/p)))
    ids.update(books)
    write(R/'COMMITTED_BOOKS996.json',dict(committed_source_manifests=audit,explicit_books=sorted(set(books)),excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),scope='Inherited transitive source inventories through steps986,989,990. No long-job path opened. Gate sources require exact/collapsed normalization hash and ID disjointness.'))
    write(R/'PINS996.json',dict(label='PASS',head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rows=rows,packet_sha256=PACKET_SHA,packet_read_or_hashed=False,workers_max=2,stage0_book_inventory_sha256=sha(R/'COMMITTED_BOOKS996.json'),owned=['scripts/m71_996_*','results/marathon71_996_20261104/','notes/MARATHON71_20261104.md','notes/pending/step996_IDEAS_ROWS.md'],discovery_qualification='Initial filename-only discovery included the results root before exact allowlists. No private fixture, historical answer or unrelated result content was opened or hashed; subsequent content reads are exact named inputs.'))
    write(R/'START996.json',dict(start_utc=START.isoformat(),awake_limit_seconds=14400,machine_limit_seconds=18000,workers_max=2,eye_search_latest_start_seconds=12900,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),power_or_event_logs_accessed=False))
if __name__=='__main__': stage('stage0',main)
