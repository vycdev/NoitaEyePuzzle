"""Affine puzzle legality power controls before any Eye input."""
from rj1130_sources import *
from rj1130_rejoin import ACTIVE

def soundness():
    (R/'SOUNDNESS1130.md').write_text('''# SOUNDNESS1130 — before Eye access

Legality of a paid tuple means that every observed glyph lies under one of the27 distinct readers at its exact clock in every independently reset933 body. Reading that unique reader gives the only plaintext for this tuple, then the public letter action pulls the full83-card deck. The consumer enumerates all4*82*83=27,224 tuples; no plaintext, copied-source or language premise prunes this domain. Affine DEAD is confined to this paid domain, not unrestricted83! naming. The original1126 model, actions and consumer are pinned; owned copies run in step1130 storage.

Production simulates glyph-at-site decks. The independent checker simulates each glyph's physical position using separately inverted PUSH tables. Every returned key must reproduce every observed glyph. Reduced exhaustive controls compare full key/text sets. Supplied-key natural-prose plants test that the true tuple survives; first49joins use REJOIN1130 synthetic witnesses and are disclosed. They are legality controls, not a recovery gate. Nulls follow the strict1084block law with every detected span and border locked, first49/opening forks/histograms/no doubles preserved, at least30 changed cells, no common renaming, at most10,000 deterministic attempts. Infeasible nulls fail without seed or parent redraw.

A cap never proves exclusion. Deletion-minimal killing cores retain original clocks: any omitted observation is a latent plaintext letter and still advances the deck. Independent literal checks must allow every such latent letter. Removing an entire body is vacuous, not a clock skip. A27 v3 reports only on complete legal texts. No readable text is claimed without exact physical re-encryption and the owner gate when fitted free naming is involved.
''')

def main():
    clock('stage2_before');soundness();build();books=fresh_sources();language()
    controls=[];nulls=[];red=[]
    for d,m in enumerate(ACTIVE):
        clock('stage2_operator_before',model=m)
        for c in range(4):
            p=plant(m,c,1130100000+c);path=G/f'answers/control_{m}_{c}.json';write(path,p)
            o,rec=census(m,p['ciphertext'],f'control_{m}_{c}')
            true=any(w['key']==p['key']and w['text']==p['plaintext']for w in o.get('witnesses',[]));valid=all(literal_encode(m,w['key'],w['text'])==p['ciphertext']for w in o.get('witnesses',[]))
            good=o['status']=='COMPLETE'and true and valid
            controls.append(dict(model=m,case=c,seed=p['seed'],status='PASS'if good else 'FAILED_CONTROL',tuple_kept=true,keys=o.get('keys'),all_keys_reencrypt=valid,artifact=pin(path),call=rec))
            try:
                nc,nrec=strict_null(p['ciphertext'],1130150000+c);np=G/f'inputs/control_null_{m}_{c}.json';write(np,dict(ciphertext=nc,provenance=nrec));no,ncall=census(m,nc,f'control_null_{m}_{c}')
                nulls.append(dict(model=m,case=c,seed=1130150000+c,status=no['status'],keys=no.get('keys'),artifact=pin(np),call=ncall))
            except (ValueError,RuntimeError)as e:nulls.append(dict(model=m,case=c,seed=1130150000+c,status='NULL_LAW_INFEASIBLE',failure=True,reason=str(e),no_redraw=True))
            write(R/'AFFINE_CONTROLS1130.json',dict(status='RUNNING',plants=controls,nulls=nulls))
        # Independent full affine set comparison in a reduced puzzle.
        rng=random.Random(1130110000+d);pt=[[rng.randrange(2)for _ in range(7)],[rng.randrange(2)for _ in range(8)]];ct=encode(m,[d%4,2,1],pt,5,2)
        expected={(tuple([k,u,v]),tuple(map(tuple,pp)))for k in range(4)for u in range(1,5)for v in range(5)if(pp:=literal(m,[k,u,v],ct,5,2))is not None}
        o,rec=census(m,ct,f'affine_reduced_{m}',5,2);actual={(tuple(w['key']),tuple(map(tuple,w['text'])))for w in o['witnesses']};assert actual==expected and o['status']=='COMPLETE'
        red.append(dict(model=m,all80tuples=True,sets_equal=True,keys=len(actual),call=rec))
    failed=sorted({r['model']for r in controls if r['status']!='PASS'})
    write(R/'AFFINE_CONTROLS1130.json',dict(status='PASS'if not failed else 'FAILED_CONTROL',failed_operators=failed,plants=controls,nulls=nulls,reduced=red,plant_count=len(controls),true_tuple_kept=sum(x['tuple_kept']for x in controls),null_law_failures=sum(x['status']=='NULL_LAW_INFEASIBLE'for x in nulls)))
    clock('stage2_complete');checkpoint('stage2 soundness and supplied-key affine power controls')
if __name__=='__main__':main()
