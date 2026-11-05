"""Only the eight exposed 1065 plants select the frozen core rule."""
from cc1071_rule import *
def main():
    clock('stage1_before');build();plants=[]
    for row in read(R/'PINS1071.json')['development_plants']:
        assert sha(row['path'])==row['sha256'];p=read(row['path']);h=detect(p['ciphertext']);other=independent_detect(p['ciphertext']);assert h==other
        assert [{k:v for k,v in q.items() if k!='original_id'} for q in h]==p['detected']
        plants.append((p,h))
    menu=[]
    # Finite development menu and selector declared in source before evaluation.
    for margin,min_length,min_rich,conflict in itertools.product(range(2,13,2),[12,16,20,24],[0,2,4],['drop_component','longest']):
        rule=dict(margin=margin,min_length=min_length,min_rich=min_rich,conflict=conflict)
        scores=[grade(certify(p['ciphertext'],h,rule)['cores'],p['plaintext']) for p,h in plants]
        total=pooled(scores);menu.append(dict(rule=rule,pooled=total,per_plant=scores))
    eligible=[r for r in menu if r['pooled']['false_position_rate'] is not None and r['pooled']['false_position_rate']<.05 and r['pooled']['retention']>=.4]
    selected=min(eligible,key=lambda r:(-r['pooled']['retention'],r['pooled']['false_position_rate'],r['pooled']['false_windows'],canon(r['rule']))) if eligible else None
    write(G/'development_menu.json',menu)
    out=dict(status='FROZEN' if selected else 'CORES_UNREACHABLE',utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_fresh_plant=True,development_plants=8,menu_size=len(menu),eligible_candidates=len(eligible),selector='Maximum imposed-position retention among candidates with false positions<5% and retention>=40%; then minimum false-position rate, false windows, canonical rule.',selected=selected,menu=pin(G/'development_menu.json'),rule_source=pin(ROOT/'scripts/cc1071_rule.py'),development_source=pin(Path(__file__)),position_counting='Distinct aligned (body_i,body_j,source_clock,target_clock) cells; denominator612imposed pair-positions per plant. Precision tests all certified cells against actual source equality. Duplicate overlapping windows cannot inflate counts.',conflict_scope='Only same-body-pair,same-offset overlapping intervals can require a common relative map. Each connected inconsistent-overlap component drops all members or keeps its longest/richest deterministic member. No consistency alone proves a true copy.',fresh_success=dict(max_false_position_rate=.02,min_plants_without_false_window=10,min_retention=.5,max_null_windows=1),fresh_design=dict(plants=12,groups=['4 RAIL3/SD_SWAP','4 A4 A27','4 AFFINE83/DIHEDRAL83'],nulls=4,source_seed_base=1071100000,key_seed_base=1071200000,null_seed_base=1071300000,stage4_seed_base=1071400000),extension_rule='No extension: fixed symmetric trimming only; no Eye-dependent boundary or threshold adjustment.',blinding='Same-executor procedural output sealing, separate input/answer files; no OS-enforced or independent-human blindness claimed.')
    write(R/'CERTRULE1071.json',out);clock('stage1_complete',status=out['status'],eligible=len(eligible),selected=selected['rule'] if selected else None,score=selected['pooled'] if selected else None)
    checkpoint('Freeze synthetic-developed copy-core rule before fresh plants',['scripts/cc1071_rule.py','scripts/cc1071_develop.py','results/copy_cores_1071_20261105'])
if __name__=='__main__':main()
