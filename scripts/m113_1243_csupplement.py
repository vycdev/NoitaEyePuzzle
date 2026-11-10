"""Independent equality-map and common-label-conjugation admission audits."""
from m113_1243_cmodels import *
def main():
    setup();pushed('ADMISSION1243');clock('admission_invariant_audit');rows=[]
    for d in designs():
        cases=read(G/'answers'/('admission_'+d['name']+'.json'));checked=0;offsets=0
        for c in cases:
            ct=c['ct'];perm=random.Random(str(c['seed'])+':common_relabel').sample(range(83),83);rel=[[perm[g]for g in row]for row in ct]
            assert rootR(ct)['status']==rootR(rel)['status']=='SURVIVES'and rootS3(ct)['status']==rootS3(rel)['status']=='SURVIVES'
            for w in skeleton()['windows']:
                f={};back={}
                for u in range(w['length']):
                    a=ct[w['i']][w['start']+u];b=ct[w['j']][w['other_start']+u]
                    assert f.setdefault(a,b)==b and back.setdefault(b,a)==a;offsets+=1
                assert len(f)==len(back)
            assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
            checked+=1
        rows.append(dict(name=d['name'],packets=checked,all_label_conjugates_pass=True,independent_partial_bijections=checked*18,independent_window_offsets=offsets,exact_mask_witnesses=checked))
    dump('LABEL_CORE_MASK_AUDIT1243',dict(utc=utc(),rows=rows,status='PASS',scope='Structural R/S3 adapters are labelling invariant. The finite keyed numeric reader subset intentionally is not closed under arbitrary naming; this audit never claims it is. Stronger full known-key channel witnesses are in ADMISSION1243.'))
    checkpoint('independent label conjugation core maps and exact mask audits')
if __name__=='__main__':main()
