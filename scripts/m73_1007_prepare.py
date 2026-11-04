"""Owned copy setup, fixed public sources and preplant structural screen."""
from m73_1007_common import *
import shutil
def prepare():
    pushed=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
    assert subprocess.run(['git','merge-base','--is-ancestor','33c0dfd50',pushed]).returncode==0
    write(R/'PROPOSALS_PUSHED1007.json',dict(commit='33c0dfd50',remote_commit=pushed,before_any_new_plant=True))
    for suffix in ['source.py','nulls.py','nullcert.py','null_kernel.cpp','null_detect.cpp']:
        src=ROOT/('scripts/m71_996_'+suffix); dst=ROOT/('scripts/m73_1007_'+suffix)
        assert not dst.exists();dst.write_text(src.read_text().replace('from m71_996_common import *','from m73_1007_common import *'))
    old=ROOT/'results/marathon71_996_20261104/generated/books'
    books=[]
    for bid in [4980,2917]:
        p=old/f'A27_{bid}.txt';q=G/'books'/p.name;shutil.copyfile(p,q)
        books.append(dict(book=bid,alphabet='A27',path=str(q.relative_to(ROOT)),sha256=sha(q),characters=len(q.read_text()),role='screen/pilot/train only; not fresh gate'))
    write(R/'SCREEN_SOURCES1007.json',dict(rows=books,books=[4980,2917],normalization='Unchanged996 NFC lower, retain exact a-z/SPACE; literal source windows, joined and conditioned; no invented text.'))
    # Public language table frozen before any new packet. Each row is a
    # smoothed conditional27-way distribution, integer log units.
    counts=[1]*27**3;totals=[27]*27**2
    for bid in [4980,2917]:
        text=(G/'books'/f'A27_{bid}.txt').read_text();nums=[ALPH['A27'].index(c)for c in text]
        for a,b,c in zip(nums,nums[1:],nums[2:]):counts[(a*27+b)*27+c]+=10;totals[a*27+b]+=10
    scores=[round(1000000*math.log(counts[i]/totals[i//27]))for i in range(27**3)]
    (G/'language.bin').write_bytes(__import__('struct').pack('<'+str(len(scores))+'i',*scores))
    write(R/'LANGUAGE1007.json',dict(training_books=books,formula='Integer round(1e6*ln((count_trigram+.1)/(count_context+2.7))); each reset begins two SPACE context symbols; all1027positions scored. Highest complete legal score; tie smallest key. Same table for every model and stage.',sha256=sha(G/'language.bin'),trigrams=len(scores),source_id_or_offset_to_solver=False))
def freeze_screen():
    import m73_1007_models as M
    write(R/'SCREEN_FREEZE1007.json',dict(before_plants=True,models_sha256=sha(ROOT/'scripts/m73_1007_models.py'),source_sha256=sha(ROOT/'scripts/m73_1007_source.py'),proposal_commit='33c0dfd50',books=[4980,2917],source_seeds='1007100000+10*j+i, i=0,1',key_seeds='1007110000+10*j+i',source_only_retries='At most32, actual source seed=base+1000*attempt; retain failure, no encrypted-plant retry.',checks='Both plants: all36forks, no doubles, all83labels, >=16/18shifted equality patterns, Pearson<=159644/1027. E1/W1full49mask report-only.',domain=M.DOMAIN,nominal_bits=math.log2(M.DOMAIN),actual_eye_access=False))
def packet(bid,seed):
    import m73_1007_source as S
    failures=[]
    for attempt in range(32):
        try:
            z=S.packet('A27',bid,seed+1000*attempt);z.update(requested_seed=seed,construction_attempt=attempt,failures=failures);return z
        except AssertionError as e:failures.append(str(e))
    raise RuntimeError(('SOURCE_CONDITIONING_EMPTY',bid,seed,failures))
def screen():
    import m73_1007_models as M
    assert not (R/'SCREEN1007.json').exists()
    f=read(R/'SCREEN_FREEZE1007.json');assert sha(ROOT/'scripts/m73_1007_models.py')==f['models_sha256']
    rows=[]
    for j,ident in enumerate(M.IDS):
        plants=[]
        for i,bid in enumerate([4980,2917]):
            src=packet(bid,1007100000+10*j+i);key=random.Random(1007110000+10*j+i).randrange(M.DOMAIN)
            ct=M.encode(j,key,src['plaintext']);facts=M.facts(ct,src)
            # A supplied-key decoder is part of the mechanism definition.
            inv=M.decode(j,key,ct);facts['supplied_key_inverse']=inv==src['plaintext']
            facts['checks']['invertible_channel']=inv==src['plaintext'];facts['compatible']=all(facts['checks'].values())
            name=f'screen_{j:02d}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j));write(G/'answers'/f'{name}.json',dict(key=key,source=src))
            plants.append(dict(index=i,source_seed=src['seed'],construction_attempt=src['construction_attempt'],source_failures=src['failures'],input_sha256=digest(ct),answer_sha256=sha(G/'answers'/f'{name}.json'),facts=facts))
        fail=sorted({k for p in plants for k,v in p['facts']['checks'].items()if not v})
        row=dict(index=j,id='M73-'+ident,label='MECH_INCOMPATIBLE'if fail else'MECH_COMPATIBLE',failed_properties=fail,plants=plants);rows.append(row)
        write(R/'SCREEN1007.json',dict(rows=rows,compatible=sum(r['label']=='MECH_COMPATIBLE'for r in rows),plants=2*len(rows),e1_w1_mask_report_only=True))
        clock('stage2_mechanism_checkpoint',id=ident,label=row['label'],failed=fail)
if __name__=='__main__':stage('stage2_'+sys.argv[1],{'prepare':prepare,'freeze':freeze_screen,'screen':screen}[sys.argv[1]])
