"""Authenticate exact completed inputs and reproduce corner/noncorner examples."""
from common import *
import collections,re,time
import instrument as I
import physical as P
import report as R

OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030')
REF=ROOT/'results/r63_main_book_leverage_redteam_20261030'

def main():
    check('reference_authentication_before');start=time.monotonic();pins=[]
    for item in get(REF/'AUTH.json')['pins']:
        p=pathlib.Path(item['path']);assert p.stat().st_size==item['bytes'] and sha(p)==item['sha256']
        pins.append(item)
    rows=[];chosen={};original={};jobs={}
    for r in lines(OLD/'generated/main/rows.jsonl'):
        if r['id'] not in ARMS:continue
        book=r['book']['id'] if isinstance(r['book'],dict) else r['book']
        jobs[r['trial']]=dict(trial=r['trial'],book=book,language=r['language'])
        z=dict(trial=r['trial'],id=r['id'],book=book,language=r['language'],
               source_hash=f"ARCHIVAL_ROW_TRIAL:{r['trial']}",deck_hash=f"ARCHIVAL_ROW_TRIAL:{r['trial']}",
               core_hash=f"ARCHIVAL_ROW_TRIAL:{r['trial']}",key_hash=f"ARCHIVAL_ROW:{r['trial']}:{r['id']}",
               C5=r['group_corner'],J5=r['joint'],S2=r['S2'],E8=r['E8'],lag_hits=r['lag_counts'],lag_opportunities=r['opportunities'],doubles=r['doubles'],closure_status=r['closure_status'])
        rows.append(z)
        key=r['language'],r['id'],r['group_corner']
        if sum(k[:3]==key for k in chosen)<2:
            chosen[(*key,r['trial'])]=(r['trial'],r['id']);original[r['trial'],r['id']]=r
    assert len(rows)==8192 and len(jobs)==4096 and len(chosen)==16
    identities={f"{r['trial']}:{r['id']}":{k:r[k] for k in ('source_hash','key_hash','deck_hash','core_hash')} for r in rows}
    plan=[jobs[t] for t in sorted(jobs)];tab=R.table(rows,plan,identities,weighted=False)
    assert [tab['full']['arms'][a]['C5'] for a in ARMS]==[758,128]
    assert [tab['full']['arms'][a]['J5'] for a in ARMS]==[2244,1974]
    assert [tab['languages']['en']['arms'][a]['C5'] for a in ARMS]==[365,63]
    assert [tab['languages']['fi']['arms'][a]['C5'] for a in ARMS]==[393,65]
    historic=get(REF/'TABLES.json')
    assert tab['full']['allocation_difference']==historic['contrasts']['K0']['allocation']
    assert tab['full']['equal_language_book_difference']==historic['contrasts']['K0']['equal_book']
    for b,stats in tab['full']['books'].items():
        h=historic['books'][b]
        assert stats['n']==h['n']
        for a in ARMS:
            for metric in ('C5','J5','S2_sum'):assert stats['arms'][a][metric]==h['arms'][a][metric]
    # The reference row identity placeholders above are explicitly archival, not
    # physical source/key hashes. Authenticate actual examples from packet bytes.
    wanted=set(original);checked=[];example_dir=G/'authenticated_examples';example_dir.mkdir()
    fd=(example_dir/'packets.jsonl').open('x')
    with (OLD/'generated/main/packets.jsonl').open() as f:
        for line in f:
            m=re.search(r'"trial":(\d+)',line);a=re.search(r'"id":"([^"]+)"',line)
            if not m or not a or (int(m[1]),a[1]) not in wanted:continue
            q=json.loads(line);key=q['trial'],q['id'];m=I.measure(q);saved=original[key]
            for x,y in [('C5','group_corner'),('J5','joint'),('S2','S2'),('lag_hits','lag_counts'),('lag_opportunities','opportunities'),('passages','passages'),('extras','extras'),('closures','closures'),('closure_status','closure_status'),('noncommuting','noncommuting'),('triangle_agreements','triangle_agreements'),('triangle_failures','triangle_failures'),('max_offsets','max_offsets')]:assert m[x]==saved[y],(key,x,m[x],saved[y])
            assert I.raw_lags(q['S'])==I.raw_lags_audit(q['S'])
            assert I.digest(q['pt'])==q['source_hash'] and I.digest(q['key'])==q['key_hash']
            characters=P.verify(q);fd.write(line)
            checked.append(dict(trial=q['trial'],id=q['id'],language=q['language'],C5=m['C5'],characters=characters));wanted.remove(key)
    fd.close();assert not wanted
    for name,obj in [('rows.json',rows),('plan.json',plan),('identities.json',identities)]:put(G/f'reference_{name}',obj)
    put(D/'REFERENCE_AUTHENTICATION.json',dict(status='PASS',pins=pins,reference_rows=8192,reference_blocks=4096,
        source_key_ancestry='Current old-cohort row recount plus 671 full provenance; physical hashes verified here for16 selected packets. Archival table placeholders are explicitly not physical source/key hashes.',
        counts={scope:{a:tab[scope]['arms'][a]['C5'] for a in ARMS} for scope in ['full']},
        equal_language_book_difference=tab['full']['equal_language_book_difference'],allocation_difference=tab['full']['allocation_difference'],
        examples=checked,example_count=len(checked),physical_characters=sum(x['characters'] for x in checked),seconds=time.monotonic()-start,
        completed671_receipt_pins=[dict(path=str(REF/name),sha256=sha(REF/name),bytes=(REF/name).stat().st_size) for name in ('AUTH.json','TABLES.json','BOOTSTRAP.json','LEVERAGE.json','VALIDATION.json')]))
    stamp('reference_authentication_checkpoint',seconds=time.monotonic()-start);print('reference/examples PASS',len(checked),flush=True)

if __name__=='__main__':main()
