"""Pin earlier statistic receipts as opaque bytes; never parse them here."""
import json, shutil, subprocess, sys
from pathlib import Path
from cr1197_common import *

def main():
    clock('stage0')
    for name in ['books','tmp','logs','inputs','outputs','answers']:
        (BULK/name).mkdir(parents=True, exist_ok=True)
    (BULK/'.gitignore').write_text('*\n')
    fixed = [
        'results/coldecay_1186_20261108/'+x+'.json' for x in
        ['EYE_PROFILE1186','PROFILE_BANDS1186','PAIR_BANDS1186','DECODER_FREEZE1186']]
    fixed += [str(x) for x in (ROOT/'results/colbeam_1183_20261107').glob('COLUMN*.json')]
    fixed += ['generated/cd1186/cd1186_solver', 'generated/cd1186/cd1186_solver_v2',
              'scripts/cd1186_solver.cpp','scripts/cd1186_model.py','scripts/cd1186_afhost.cpp',
              'scripts/cd1186_common.py','scripts/cd1186_sources.py',
              'results/famdiv2_1148_20261106/OPENINGTREE1148.json']
    fixed += [str(x) for x in (BULK.parent/'mg1189/inputs').glob('packet_ladder_*.json')]
    fixed += ['generated/mg1189/answers/ladder_0.json','generated/mg1189/answers/ladder_1.json']
    dump('PINS1197', dict(utc=utc(), start_utc=START, hard_deadline_utc='2026-11-08T12:48:05+00:00',
         packet_sha_metadata='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',
         packet_read=False, earlier_column_receipts_parsed=False,
         pins=[pin(ROOT/p) for p in fixed]))
    reservations=[];excluded=set()
    def walk(v, in_books=False):
        if isinstance(v,dict):
            for k,x in v.items():
                if k in ['prior_metadata','prior_sources','source_metadata']: continue
                walk(x, in_books or 'book' in k.lower())
        elif isinstance(v,list):
            for x in v:walk(x,in_books)
        elif in_books and isinstance(v,int):excluded.add(v)
    for p in (ROOT/'results').glob('*/RESERVATIONS*.json'):
        if any(str(i) in p.name for i in range(1180,1197)):
            reservations.append(pin(p));walk(json.loads(p.read_text()))
    # Public books chosen before any band draw or source-profile examination.
    chosen=[(174,'EN','prose'),(64317,'EN','prose'),(35,'EN','prose'),(36,'EN','prose'),
            (10492,'FI','prose'),(14569,'FI','prose'),(13023,'FI','prose'),(26559,'FI','prose'),
            (4650,'FR','diagnostic'),(2229,'DE','diagnostic'),(1322,'EN','verse')]
    collision=[i for i,_,_ in chosen if i in excluded]
    assert not collision, collision
    dump('RESERVATIONS1197',dict(utc=utc(),books=[dict(book=i,language=l,role=r) for i,l,r in chosen],
         band_seeds=[1197100000,1197499999], control_seeds=[1197500000,1197599999],
         fresh_solver_seeds=[1197600000,1197699999],
         reservations_pinned=reservations,excluded_book_ids=sorted(excluded),collisions=collision,
         source_scope='Disjoint from explicit book fields of accessible committed 1180–1196 reservation metadata; no historical-corpus independence claim.',
         forbidden_lanes='1195/1196 only RESERVATIONS metadata read; no PHASEPROP/PM engine'))
    # Copy only the administrative own-child supervisor, not statistic code.
    shutil.copyfile(ROOT/'scripts/mg1189_limit.py',ROOT/'scripts/cr1197_limit.py')
    dummy=BULK/'tmp/dummy.py'
    dummy.write_text('import sys,time\nif sys.argv[1]=="memory": x=bytearray(100*1024*1024)\ntime.sleep(float(sys.argv[2]))\n')
    rows=[]
    for mode,cap,mem,seconds in [('exit',3,6*1024**3,.7),('time',.6,6*1024**3,10),('memory',3,64*1024**2,10)]:
        receipt=OUT/('SUPERVISOR_'+mode+'1197.json')
        cp=subprocess.run([PYTHON,str(ROOT/'scripts/cr1197_limit.py'),'--cap',str(cap),'--memory',str(mem),'--mode','libproc','--receipt',str(receipt),'--',str(dummy),mode,str(seconds)], env=os.environ)
        row=json.loads(receipt.read_text());rows.append(row)
        assert row['reaped'] and row['successful_libproc_samples']>0
        assert row['reason']=={'exit':'EXIT','time':'TIME','memory':'MEMORY'}[mode],row
    dump('STAGE01197',dict(utc=utc(),supervisor_preflight='PASS',one_worker=True,library_threads=1,solver_memory_bytes=6*1024**3,
         python=PYTHON,python_path_deviation='python shell alias absent; venv absolute interpreter used',
         longjob_status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True),
         statistic_receipts_opaque=True))
    clock('stage0_complete')
if __name__=='__main__':main()
