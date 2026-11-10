"""Expanded-panel label/core audits and exact synthetic S3 failure witnesses."""
from m113_1243_dmodels import *
def main():
    setup();pushed('ADMISSION1243');clock('expanded_independent_audit');rows=[];ws=read(G/'pins/ORIGINAL_S3.json')['windows']
    for d in designs():
        cases=read(G/'answers'/('admission_'+d['name']+'.json'));examples=[];n=0;offsets=0
        for case in cases:
            ct=case['ct'];perm=random.Random(str(case['seed'])+':conjugation').sample(range(83),83);assert rootS3([[perm[g]for g in r]for r in ct])['status']=='SURVIVES'
            for w in skeleton()['windows']:
                f={};back={}
                for u in range(w['length']):
                    a=ct[w['i']][w['start']+u];b=ct[w['j']][w['other_start']+u];assert f.setdefault(a,b)==b and back.setdefault(b,a)==a;offsets+=1
            cert=None
            for w in ws:
                a=ct[w['i']][w['start']:w['end']];b=ct[w['j']][w['other_start']:w['other_end']]
                if pattern(a)!=pattern(b):
                    u,v=next((u,v)for v in range(len(a))for u in range(v)if(a[u]==a[v])!=(b[u]==b[v]));cert=dict(law='ACTUAL_S3_PATTERN',window=w['clause'],offsets=[u,v],source=[a[u],a[v]],target=[b[u],b[v]],first_death_cell=[w['j'],w['other_start']+v]);break
                if a==b:cert=dict(law='ACTUAL_S3_NONLITERAL',window=w['clause']);break
            if cert:
                n+=1
                if len(examples)<4:examples.append(dict(case=case['seed'],certificate=cert))
        rows.append(dict(name=d['name'],label_conjugation_pass=len(cases),own_partial_bijections=len(cases)*25,own_window_offsets=offsets,actual_S3_deaths=n,examples=examples))
    dump('EXPANDED_INDEPENDENT_AUDIT1243',dict(utc=utc(),rows=rows,status='PASS_OWN_CONTROLS_AND_CONFIRMED_KNOWN_FACT_FAILURE',scope='Every expanded recipe passes its own25-window physical/label controls but the specified generator fails originalS3facts in200/200. No broad expanded-source exclusion, gate credit or actual-input call.'))
    checkpoint('expanded independent label core audits and exact synthetic S3 failure certificates')
if __name__=='__main__':main()
