"""Frozen row order, validation adapters, finalizer and Markdown consumer."""
from common725 import *
VERDICTS=['FAILED_CONTROL','SOLVER_INCOMPLETE','BUDGET_EXCEEDED','NULL_ACCEPTS','GATE_FAIL','GATE_PASS']
ORDER=['gate_en_1','gate_en_2','gate_fi_1','gate_fi_2']
def language_score(pt):
    # Report-only null detector. No score enters the exhaustive search.
    alph='ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
    common=set('TH HE IN ER AN RE ON AT EN ND TI ES OR TE OF ED IS IT AL AR ST TO NT NG SE HA AS OU IO LE VE CO ME DE HI RI RO IC NE EA RA CE LI CH LL BE MA SI OM UR IL TA LA ET SA JA AA AI EI KA N  A  I  T  E  S  O  H  K  M '.split())
    pairs=good=spaces=n=0
    for s in pt:
        text=''.join(alph[a] if a<len(alph) else '?' for a in s)
        # EN's index26 and FI's index29 are the published source spaces.
        space=29 if max(s,default=0)>26 else 26
        text=''.join(' ' if a==space else alph[a] if a<29 else '?' for a in s)
        spaces+=text.count(' ');n+=len(text)
        for a,b in zip(text,text[1:]):pairs+=1;good+=(a+b in common or (a==' ' and b.isalpha()) or (b==' ' and a.isalpha()))
    share=good/pairs if pairs else 0;sp=spaces/n if n else 0
    return {'common_bigram_share':share,'space_share':sp,'readable':share>=.55 and .05<=sp<=.30}
def validate_rows(rows):
    assert [r['id'] for r in rows]==ORDER
    for r in rows:
        assert 0<=r['correct_share']<=1 and r['nodes']>=0 and r['seconds']>=0
        assert isinstance(r['complete'],bool) and isinstance(r['certified'],bool)
        assert r['key_cubes']>=0 and r['legal_keys']>=r['key_cubes']
        if r['success']:assert r['complete'] and r['certified'] and r['correct_share']>=.98 and r['key_cubes']>0
    return rows
def finalize(rows,controls,nulls,cap):
    validate_rows(rows)
    if not controls['soundness'] or controls['failed_control']:verdict='FAILED_CONTROL'
    elif not controls['completeness']:verdict='SOLVER_INCOMPLETE'
    elif sum(r['complete'] and r['seconds']<=cap for r in rows)<3:verdict='BUDGET_EXCEEDED'
    elif nulls['readable'] or nulls['accepted_keys']>nulls['accepted_margin']:verdict='NULL_ACCEPTS'
    elif sum(r['success'] for r in rows)<3 or nulls.get('complete',48)!=48:verdict='GATE_FAIL'
    else:verdict='GATE_PASS'
    return {'verdict':verdict,'gate':rows,'successes':sum(r['success'] for r in rows),'nulls':nulls,'scoreboard_weight':0,'Eye_bits_removed':0}
def render(z):
    lines=['|Case|Correct share|Key cubes / legal completions|Seconds|Nodes|Success|','|---|---:|---:|---:|---:|---|']
    for r in z['gate']:lines.append(f"|{r['id']}|{r['correct_share']:.6%}|{r['key_cubes']} / {r['legal_keys']}|{r['seconds']:.6f}|{r['nodes']}|{r['success']}|")
    return '\n'.join(lines)+f"\n\nVerdict: **{z['verdict']}**. {z['successes']}/4 passes. Scoreboard weight and Eye bits removed: zero.\n"
def from_files(rowfile,controlfile,nullfile,outdir,cap):
    dest=pathlib.Path(outdir);dest.mkdir(parents=True,exist_ok=True)
    z=finalize(read(pathlib.Path(rowfile)),read(pathlib.Path(controlfile)),read(pathlib.Path(nullfile)),cap)
    save(dest/'SUMMARY.json',z);(dest/'TABLE.md').write_text(render(z));return z
if __name__=='__main__':
    import sys
    from_files(*sys.argv[1:5],float(sys.argv[5]))
