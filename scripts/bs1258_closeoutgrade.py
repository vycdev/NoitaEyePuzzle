"""Grade already-sealed k8 outputs after the Stage1 integration stop.

No new plants or fits. Convert numpy scalars only at JSON receipt boundary;
the production scorer had a serialization fault before writing GRADE_k8.
"""
from bs1258_campaign import score,anatomy
from bs1258_soft import *
from bs1258_replay import replay


def main():
    clock('closeout_grade_sealed_k8');seal=read(R/'SEAL_k8.json');grades=[]
    for r in seal['records']:
        for k in ('input','output','tables'):assert pin(ROOT/r[k]['path'])==r[k]
        d=read(ROOT/r['input']['path']);p=d['packet'];kind='control' if r['tag'].endswith('_shuffle') else 'plant'
        ap=G/'answers'/(r['tag'].removesuffix('_shuffle')+'.json');a=read(ap);key=a['key']
        original=dict(p,crib=a['plaintext']);assert verify(original,key)
        z=np.load(ROOT/r['tables']['path']);out=read(ROOT/r['output']['path'])
        if out.get('key'):assert replay(p,out['key'])
        unknown=[j for j,row in enumerate(d['fixed']) if row is None]
        rs=readers(83,27)
        grades.append(dict(tag=r['tag'],kind=kind,seconds=r['seconds'],status=out['status'],
            certified=bool(out.get('key')),accuracy=score(original,key,z['S'],z['H'],unknown),
            anatomy=anatomy(original,key,z['H'],z['S'],unknown),
            shuffled_reset_conflicts=sum(p['q'][ct[0]]!=rs[pt[0]] for pt,ct in zip(p['crib'],p['ciphertext'])),
            converter=dict(via=out.get('via'),trials=out.get('trials'))))
    result=dict(utc=utc(),name='k8',grades=grades,certified_plants=sum(x['certified'] for x in grades if x['kind']=='plant'),
        certified_controls=sum(x['certified'] for x in grades if x['kind']=='control'),
        supplied=dict(whole_text=1027,card_names=True,B=True,unknown_swaps=8,swaps='19other swaps supplied'),budget=300,
        engineering_only=True,ladder_credit=False,reason='Completed before discovery of the failed fitted-table tiny integration check. No later rung is eligible.',
        serialization_correction='Production grade failed on numpy int64 in descriptive entropy counts. Task-owned closeout adapter converts numpy scalars to built-in scalars at JSON boundary; no fit, key or score changes.')
    result=json.loads(json.dumps(result,default=lambda x:x.item() if isinstance(x,np.generic) else None))
    dump('GRADE_k8',result)
    print('ENGINEERING_K8',[(x['tag'],x['accuracy']['moved_correct'],x['accuracy']['moved_rows'],x['certified']) for x in grades],flush=True)


if __name__=='__main__':main()
