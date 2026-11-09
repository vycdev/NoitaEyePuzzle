"""Frozen synthetic component checks to locate the TC/K0 decoding wall."""
from tk1231_decoder import *
def freeze():
    clock('stage3_component_freeze',True);d=read(R/'DECODE_PILOT_FREEZE1231.json');assert not read(R/'DECODE_PILOT1231.json')['POWERED']
    dump('COMPONENT_FREEZE1231',dict(utc=utc(),code=[pin(ROOT/'scripts/tk1231_components.py'),pin(ROOT/'scripts/tk1231_decoder.py')],skeleton=d['skeleton'],windows=d['windows'],releases=d['releases'],source=pin(R/'SOURCES1231.json'),seed_base=4231304000,panels=['actions_supplied','naming_supplied','plaintext_supplied'],languages=['EN','FI'],caps=dict(actions_supplied=60,naming_supplied=960,plaintext_supplied=960),workers=2,selection='First complete legal key; all outputs sealed before answers read; exact physical/pull replay. Synthetic diagnostic only, no gate credit, no original pilot regrading.',purpose='Use the main decoder stage to distinguish action search, naming search and full known-plaintext feasibility after the ciphertext-only pilot wall. No Eye or parent byte.'))
    checkpoint('stage3 synthetic component-wall diagnostic freeze')
def run():
    pushed('COMPONENT_FREEZE1231');clock('stage3_components',True);f=read(R/'COMPONENT_FREEZE1231.json');ws=f['windows'];V=list(map(tuple,f['releases']));cs=source_windows(ws,V)+extra_windows();outputs=[]
    for pi,panel in enumerate(f['panels']):
        tasks=[]
        for li,lang in enumerate(f['languages']):
            seed=f['seed_base']+pi*100+li;ct,a,_=decoder_plant(lang,seed,ws,V);tag=f'component_{panel}_{lang}';write(G/f'answers/{tag}.json',a);p=dict(ciphertext=ct)
            if panel=='actions_supplied':p['fixed_T']=a['T']
            elif panel=='naming_supplied':p['fixed_q']=a['q']
            else:p['crib']=a['plaintext']
            tasks.append((tag,p,cs,'joint',f['caps'][panel]))
        with ThreadPoolExecutor(max_workers=2) as ex:outputs.extend(x.result() for x in [ex.submit(call,*task) for task in tasks])
    dump('COMPONENT_SEAL1231',dict(utc=utc(),rows=[r for o,r in outputs],before_answer_reveal=True));checkpoint('stage3 all component outputs sealed')
    rows=[]
    for out,row in outputs:
        a=read(G/f'answers/{row["tag"]}.json')
        for key in out['keys']:
            if 'actions_supplied' in row['tag']:assert key['T']==a['T']
            elif 'naming_supplied' in row['tag']:assert key['q']==a['q']
            else:assert key['plaintext']==a['plaintext']
        correct=sum(x==y for rr,ss in zip(out['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(rr,ss)) if out['keys'] else None
        rows.append(row|dict(correct=correct,total=1027,exact=correct==1027))
    dump('COMPONENT1231',dict(rows=rows,owner_gate_credit=0));checkpoint('stage3 component diagnostic and main-stage checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
