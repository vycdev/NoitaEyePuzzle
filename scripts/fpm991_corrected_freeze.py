"""Correct the extra census condition using wholly fresh owner-gate cases.

This is a preregistered replacement cohort, not a regrade of the original cases.
The owner requires a recovered legal text within budget, not exhaustive enumeration
of every alternative naming after a complete physical witness has been emitted.
"""
from fpm991_common import *
from fpm991_setup import inventory
import urllib.request,unicodedata

def freshness(close=False):
    clock('v2_freshness_close_before'if close else'v2_freshness_before')
    ids,hashes,rows=inventory();write(G/('source_inventory_v2_close.json'if close else'source_inventory_v2.json'),rows)
    if close:
        selected=read(R/'FRESHNESS991_V2.json')['gate_books'];bad=[x['book']for x in selected if x['book']in ids or x['normalized_sha256']in hashes or x['collapsed_sha256']in hashes]
        write(R/'FRESHNESS_CLOSE991_V2.json',dict(collision_books=bad,credited=not bad,source_lists=len(rows)));clock('v2_freshness_close_checkpoint',collisions=bad);return
    previous=read(R/'FRESHNESS991.json')['chosen']
    ids.update(x['book']for x in previous)
    hashes.update(x[k]for x in previous for k in ['normalized_sha256','collapsed_sha256'])
    chosen=[];rejected=[]
    for bid in range(41009,41200):
        if bid in ids:rejected.append(dict(book=bid,reason='Committed958-990metadata union or original991book'));continue
        try:
            p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
            raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
            assert start and end and lang and lang[1].strip()=='English','language/header'
            body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ABC);assert len(text)>30000,'short'
            norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^a-z]+',' ',body).split()).encode()).hexdigest()
            assert norm not in hashes and collapsed not in hashes,'hash collision'
            (G/'books'/f'A27_{bid}.txt').write_text(text)
            chosen.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)))
        except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
        if len(chosen)==4:break
    assert len(chosen)==4
    write(R/'FRESHNESS991_V2.json',dict(chosen=chosen,gate_books=chosen,rejected=rejected,source_lists=len(rows),inventory_sha256=sha(G/'source_inventory_v2.json'),rule='Conservative958-990committed source union plus all eight original991books, IDs and normalized/collapsed hashes. Four new English books >30000characters. No old case is regraded.'))
    clock('v2_freshness_checkpoint',books=[x['book']for x in chosen])

def main():
    if '--close'in sys.argv:freshness(True);return
    assert (R/'GATE991_RESULT.json').exists(),'Original cohort must finish and remain preserved'
    freshness();f=read(R/'FREEZE991.json')
    original=read(R/'GATE991_RESULT.json')
    affected=[x['model']for x in original['rows']if not x['passed']and sum(bool(v['correct'])and v['correct'][0]>=1007 for v in x.get('rows',[]))>=3 and all(v['wrong_keys']==v['null_keys']==v['control_caps']==0 for v in x.get('rows',[]))]
    assert affected==['M61_A4'],'Only the extra-condition-affected prior receives a replacement; no retry of genuine failed recoveries'
    f['priors']=[x for x in f['priors']if x['model']in affected]
    correction=dict(reason='Original freeze copied an extra exhaustive-positive-census condition from984. The owner rule specifies recovery accuracy, legal equivalence and physical replay within budget; it does not require the enumeration of all alternatives to finish after a valid selected witness is returned.',original_freeze_commit=read(R/'FREEZE_PUSHED991.json')['commit'],original_freeze_sha256=sha(R/'FREEZE991.json'),original_result_sha256=sha(R/'GATE991_RESULT.json'),original_cohort_regraded=False,affected=affected,not_retried=['M61_A1:two original cases returned no witness; genuine2/4failure remains'],replacement='Four new M61_A4plants, four additional disjoint books, new seeds; all settings/source law/search/menu/caps unchanged; complete new output grid sealed before evaluator answers.',original_results=original)
    write(R/'CORRECTION991_V2.json',correction)
    f['correction']=correction;f['source_books']=read(R/'FRESHNESS991_V2.json')['gate_books']
    f['seeds'].update(hidden='991600000+1000j+i',source_key='991610000+1000j+i; key seed+1000',gate_menu='991620000+1000j+i',null='991700000+1000j+4i+k',null_menu='991710000+1000j+4i+k')
    f['success']='At least3of4selected complete physical witnesses emitted within the frozen60s call recover>=1007/1027characters. Selected means lexicographically minimum(keyword,naming)among returned complete witnesses, whether or not the census finishes. Every remaining difference must have a legal-key ciphertext-equivalence certificate; planted and recovered texts re-encrypt all1027values with Stage1independent encrypter. A uniqueplaintext requires exacttext. All called wrong-entry and null controls must exhaust with zero keys. A capped positive census does not invalidate a valid selected recovery; a capped no-witness plant fails recovery and remains UNKNOWN for absence. No claim of exhaustive keys or uniqueness is made from a capped census.'
    f['selection']='Lexicographic(keyword,naming)among complete returned witnesses within60seconds; no corpus/LM score; all outputs globally sealed before answers.'
    f['scripts']={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('fpm991_*'))if p.is_file()}
    write(R/'FREEZE991_V2.json',f)
    for name,title in [('GATE991_V2.md','Corrected owner gate991 — fresh replacement cohort'),('EYE_RUN991_V2.md','Single conditional Eye menu991 — unchanged action/search/menu settings')]:
        (R/name).write_text('# '+title+'\n\n'+json.dumps(f,indent=2)+'\n')
    clock('v2_freeze_checkpoint',original_regraded=False,priors=len(f['priors']))

if __name__=='__main__':main()
