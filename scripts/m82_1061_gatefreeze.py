"""Fresh source metadata delta and owner gate freeze before generation."""
from m82_1061_deck import *
def main():
    clock('stage4_gate_freeze_start')
    pilot=read(R/'PILOT1061.json');models=[r['model'] for r in pilot['models'] if r['status']=='PILOT_PASS']
    assert read(R/'INDEPENDENT_BUILD1061.json')['status']=='PASS'
    source=read(R/'SOURCES1061.json');books=source['gate_books'];old=read(G/'reservation_inventory.json')
    assert not set(books)&set(old['used_or_reserved_ids'])
    # Owner's initial reservation audit is refreshed at the permitted committed
    # reservations only. No scientific packet, answer or protected alias is read.
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    deny=['joint_long','jl964','tt1015','tolerant_windows_1015','longjob','long_job','1045','1047','1050']
    spec=[':(glob)results/*/RESERV*.json']+[':(exclude,icase)results/*'+s+'*' for s in deny]
    paths=subprocess.check_output(['git','ls-files','--',*spec],text=True).splitlines()
    paths+=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD','origin/main','--',*spec],text=True).splitlines()
    paths=sorted(set(paths))
    records=[];collisions=[]
    for p in paths:
        if not re.search(r'(?<!\d)(?:1004|10(?:0[6-9]|[1-5][0-9]|60))(?!\d)',p):continue
        raw=subprocess.check_output(['git','show','origin/main:'+p]);doc=json.loads(raw)
        records.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
        actual=set()
        for k in ['reserved_ids','used_ids','pilot_books','gate_books','spare_books']:
            if isinstance(doc.get(k),list):actual.update(x for x in doc[k] if isinstance(x,int))
        for b in doc.get('books',[]):
            if isinstance(b,dict) and isinstance(b.get('book'),int):actual.add(b['book'])
        if actual&set(books):collisions.append(dict(path=p,books=sorted(actual&set(books))))
    assert not collisions,('FRESH_GATE_BOOK_COLLISION',collisions)
    write(R/'FRESH_GATE_DELTA1061.json',dict(status='PASS',records=records,gate_books=books,collisions=collisions,
       initial_full_audit=pin(R/'RESERVATIONS1061.json'),scope='Initial all-lane committed source/hash audit plus origin/main actual reservation fields through1060 refreshed before gate. Conservative inherited forbidden unions are not mistaken for a new source use.'))
    f=read(R/'PILOT_FREEZE1061.json');f.update(models=models,books=books,
       stage='FRESH_OWNER_GATE',before_generation=True,source_seeds='1061400000+100*m+i',key_seeds='1061410000+100*m+i',null_seeds='1061420000+100*m+i',
       pilot=pin(R/'PILOT1061.json'),independent=pin(R/'INDEPENDENT_BUILD1061.json'),freshness=pin(R/'FRESH_GATE_DELTA1061.json'),
       success='>=3/4 fresh recoveries>=98%,every residual certified legal ciphertext-equivalent,exact9-body reencryption. Unique text classes require exact.0null legal emissions,therefore0readable nulls.',
       seal='All16 output packets across both models sealed before any evaluator answer is reopened; solver inputs contain ciphertext only.')
    assert all(sha(ROOT/p['path'])==p['sha256'] for p in f['code'])
    f['code'] += [pin(ROOT/'scripts/m82_1061_check.py'),pin(ROOT/'scripts/m82_1061_independent.cpp')]
    write(R/'GATE_FREEZE1061.json',f)
    clock('stage4_gate_frozen',models=models,books=books)
    checkpoint('freeze fresh owner gates after independent census and source delta')
if __name__=='__main__':main()
