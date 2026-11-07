"""Fresh public prose reservations, inherited pins, and own-child preflights."""
from pg1178_common import *
import shutil, urllib.request, unicodedata

def main():
    clock('stage0_start')
    # Inventory filenames first, then read only committed administrative files.
    paths=subprocess.check_output(['git','ls-files','results'],text=True).splitlines()
    paths=[p for p in paths if len(Path(p).parts)==3 and Path(p).suffix=='.json'
           and ('reserv' in Path(p).name.lower())
           and not any(s in p.lower() for s in ('tc1177','toffree_1177','pw1176','phasewide_1176'))]
    prior=set();inventory=[]
    def collect(x,k=''):
        if isinstance(x,dict):
            for a,v in x.items():collect(v,a.lower())
        elif isinstance(x,list):
            if any(v in k for v in ('book','used_ids','reserved_ids','candidate_ids','source_ids')):
                prior.update(v for v in x if isinstance(v,int))
            for v in x:collect(v,k)
        elif isinstance(x,int) and k in ('book','bid','book_id','gutenberg_id'):prior.add(x)
        elif isinstance(x,str):prior.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
    for p in paths:
        try:collect(read(ROOT/p))
        except ValueError:continue
        inventory.append(pin(ROOT/p))
    write(G/'reservation_inventory.json',dict(files=inventory,ids=sorted(prior)))
    books=[];attempts=[]
    for bid in range(41000,44000):
        if len(books)==8:break
        assert remaining(900)>60,'Stage0 time limit'
        if bid in prior:continue
        try:
            url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
            raw=urllib.request.urlopen(url,timeout=15).read();s=raw.decode('utf-8-sig')
            lang=re.search(r'^Language:\s*(.+)$',s,re.M);title=re.search(r'^Title:\s*(.+)$',s,re.M)
            if not lang or lang.group(1).strip()!='English':continue
            a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
            if not(a and z):continue
            text=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode()
            text=re.sub('[^a-z]+',' ',text).strip()
            if len(text)<200000:continue
            rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(text)
            try:a=source.continuous(bid,1178200100)
            except ValueError:
                attempts.append(dict(book=bid,status='NO_NATURAL_TREE'));continue
            books.append(dict(book=bid,title=title.group(1).strip() if title else '?',url=url,raw=pin(rp),normalized=pin(np),preflight_windows=a['windows']))
            print('ACCEPT_BOOK',bid,books[-1]['title'],flush=True)
        except Exception as e:
            attempts.append(dict(book=bid,error=str(e)))
    assert len(books)==8
    write(R/'SOURCES1178.json',dict(books=books,attempts=attempts,selection='Fresh unreserved public English books; >=200000 normalized characters and complete continuous-prose opening-tree feasibility only, before keys/ciphertexts/recovery outcomes; no joins'))
    write(R/'RESERVATIONS1178.json',dict(books=[b['book'] for b in books],plants=[1178100000,1178100001],nulls=[1178150000,1178150001],gate=list(range(1178400000,1178400004)),gate_null=list(range(1178450000,1178450004)),parent_null=list(range(1178300000,1178300004)),random_conditioned=[1178600000,1178600001],random_iid=[1178650000,1178650001],inventory=pin(G/'reservation_inventory.json'),scope='All committed reservation-named JSON administrative metadata; explicitly forbidden concurrent1176/1177 paths excluded; uncommitted reservations unknown'))
    rows=[]
    for mode,cap,mem,expect in [('small',20,1024**3,'EXIT'),('large',20,1024**3,'MEMORY'),('sleep',3,1024**3,'TIME')]:
        x=child('scripts/np1174_dummy.py',[mode],cap,'preflight_'+mode,mem)
        rows.append(dict(mode=mode,expected=expect,observed=x['reason'],passed=x['reason']==expect,receipt=x))
    write(R/'PREFLIGHT1178.json',rows);assert all(x['passed'] for x in rows)
    old=ROOT/'generated/np1174'
    for p in old.glob('catalog_POLEFIX17.*'):shutil.copy2(p,G/p.name)
    shutil.copy2(old/'np1174_native',G/'np1174_native')
    reuse=['np1174_common.py','np1174_models.py','np1174_solver.py','np1174_native.cpp','np1174_limit.py','np1174_dummy.py','np1174_source.py','np1174_nulls.py','np1174_independent.py']
    files=[ROOT/'scripts'/n for n in reuse]
    files += [ROOT/'scripts'/n for n in ('m97_1149_models.py','sd1151_common.py','rt1065_screen.py','m86_1084_nulls.py')]
    files += [ROOT/'results/nameprop_1174_20261107/DECODER_FREEZE1174.json',ROOT/'results/nameprop_1174_20261107/CONTROLS1174.json',ROOT/'results/nameprop_1174_20261107/PHYSICAL_FAULTS1174.json']
    menudir=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/tf1172/menu')
    files += [menudir/n for n in ('FULL_MENU4096.json','FULL_DECOYS4096.json','NULL_MENU64.json')]
    files += [Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/toffcrib_1172_20261107/MENU1172.json')]
    files += list(G.glob('catalog_POLEFIX17.*'))+[G/'np1174_native']
    write(R/'PINS1178.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=[pin(p) for p in files],owned=['scripts/pg1178_*','generated/pg1178','results/polegate_1178_20261107','notes/POLEGATE_20261107.md','notes/pending/step1178_IDEAS_ROWS.md'],decoder='Unmodified1174 source and native binary; runtime path relocation only',numerical_workers=2,threads_per_worker=1,child_rss_cap=6*1024**3,Eye_reads=0))
    (ROOT/'notes/POLEGATE_20261107.md').write_text('# POLEGATE — step1178, lane2\n\nStart2026-11-07T15:24:55Z; hard awake deadline18:54:55Z. Stage0 synthetic-only pins, fresh prose source preflight, reservations and own-child libproc preflight. At most two numerical workers, one library thread each;6GiB per child. Unchanged1174 decoder, with generated output paths relocated.\n')
    clock('stage0_complete',books=[b['book'] for b in books])
    checkpoint('stage0 fresh sources pins reservations and libproc preflights')
if __name__=='__main__':main()
