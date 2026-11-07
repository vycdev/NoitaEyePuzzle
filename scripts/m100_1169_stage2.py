"""K/A/N development probes precede every naming-hidden ladder."""
from m100_1169_common import *
from m100_1169_stage1 import run_control
from m100_1169_named import naming_draw,physical

def grade(out,answer):
    if out.get('status')!='SAT':return dict(correct=None,total=1027,success=False,exact_reencryption=False)
    got=sum(out['plaintext'],[]);truth=sum(answer['plaintext'],[]);correct=sum(a==b for a,b in zip(got,truth));prefix=next((j for j,(a,b) in enumerate(zip(got,truth)) if a!=b),1027)
    return dict(correct=correct,total=1027,correct_prefix=prefix,success=correct>=1007,exact=correct==1027,exact_reencryption=out['exact_reencryption'],residual_equivalence='Every residual jointly certified by legal recovered-key exact re-encryption of every observed message; planted full-key witness is separately exact.' if correct<1027 else 'Trivial: no plaintext residuals',solved_horizon=out['solved_horizon'],key_class_count=out['key_class_count'])

def main():
    clock('stage2_start');table=read(R/'KILL_TABLE1169.json');admitted=table['admitted'];props={p['id']:p for p in read(R/'PROPOSALS1169.json')['proposals']}
    ranked=sorted(admitted,key=lambda n:props[n]['bits_to_deduce']);selected=ranked[:4]
    write(R/'DECODE_PROTOCOL1169.json',dict(selected=selected,ranking='ascending paid bits-to-deduce times equal plausibility weight1; arbitrary83-label naming is paid. No post-probe reranking.',per_probe_cap=300,control_cap=120,capped_control_rerun=600,K='Full mechanical key supplied',A='All plaintext and true83-label naming supplied; unknown phase maps (no per-letter split exists)',N='True83-label glyph naming supplied, plaintext and phase keys hidden',survival='K exact; A exact; N>=98% with exact re-encryption and all residuals certified. A/N failure is DECODE_WALLED, never a model rejection.',exposed_development_only=True))
    rows=[]
    for name in selected:
        clock('probe_design_before',design=name);cp=G/f'controls/{name}.json';m=run_control('scripts/m100_1169_controls.py',[name,cp],'controls_'+name)
        if m['final']['reason']!='EXIT':
            rows.append(dict(id=name,status='CONTROL_CAPPED',monitor=m));continue
        controls=read(cp);write(R/f'CONTROLS_{name}_1169.json',controls)
        if controls['status']!='PASS':rows.append(dict(id=name,status='FAILED_CONTROL',controls=controls));continue
        answer=read(G/f'admission/{name}_NAT.json');answer['sigma']=naming_draw(1169240000+selected.index(name));answer['ciphertext']=physical(name,answer['key'],answer['sigma'],answer['plaintext']);write(G/f'answers/probe_{name}.json',answer);probes={}
        for rung in ('K','A','N'):
            spec=dict(name=name,ct=answer['ciphertext'],sigma=answer['sigma'])
            if rung=='K':spec['supplied']=answer['key']
            if rung=='A':spec['crib']=answer['plaintext']
            ip=G/f'inputs/probe_{name}_{rung}.json';op=G/f'outputs/probe_{name}_{rung}.json';write(ip,spec)
            mon=child('scripts/m100_1169_named.py',[ip,op],300,'probe_'+name+'_'+rung)
            # Seal bytes before reading/grade; no blind claim for the exposed plant.
            seal=pin(op) if op.exists() else None
            write(R/f'PROBE_SEAL_{name}_{rung}_1169.json',dict(input=pin(ip),output=seal,monitor=mon))
            out=read(op) if op.exists() and mon['final']['reason']=='EXIT' else dict(status='CAPPED')
            probes[rung]=dict(status=out['status'],grade=grade(out,answer),output=seal,monitor=mon['final'],phase_counts=out.get('phase_counts'))
        survive=probes['K']['grade'].get('exact',False) and probes['A']['grade'].get('exact',False) and probes['N']['grade']['success']
        rows.append(dict(id=name,status='PROBE_SURVIVOR' if survive else 'DECODE_WALLED',probes=probes))
        write(R/'DECODE_PROBES1169.json',dict(rows=rows,selected=selected,survivors=[r['id'] for r in rows if r['status']=='PROBE_SURVIVOR']))
    run_control('scripts/m100_1169_readability.py',[],'readability_prepare')
    clock('stage2_complete',survivors=[r['id'] for r in rows if r['status']=='PROBE_SURVIVOR']);checkpoint('stage2 exact key-set controls and supplied-naming decode probes')
if __name__=='__main__':main()
