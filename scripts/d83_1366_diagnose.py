"""Conditional fixed-true-move diagnostic using1298's own name proposals."""
from d83_1366_common import *
def physical_prefixes(p,key,answer):
    """Count actual decoder emissions, stopping rather than forcing each crib."""
    n=p['n'];lookup={r:j for j,r in enumerate(p['readers'])}
    pushes=[inverse([(v+1)%n for v in t]) for t in key['T']];rows=[]
    for b,(ct,cr) in enumerate(zip(p['ciphertext'],p['crib'])):
        pos=inverse(key['q']);text=[];reason='END'
        for t,y in enumerate(ct):
            x=lookup.get(pos[y])
            if x is None:reason='NOT_AT_READER';break
            if cr[t] is not None and x!=cr[t]:reason='KNOWN_LETTER_CONFLICT';break
            text.append(x);pos=[pushes[x][v] for v in pos]
        rows.append(dict(body=b,emitted=len(text),correct=sum(x==y for x,y in zip(text,answer['plaintext'][b])),stop=reason))
    return dict(rows=rows,emitted=sum(x['emitted'] for x in rows),correct=sum(x['correct'] for x in rows))
def prefix_conflict(p,key):
    decks=[list(range(p['n'])) for _ in p['ciphertext']];names={};glyphs={};depth=0
    for t in range(max(map(len,p['ciphertext']))):
        for b,ct in enumerate(p['ciphertext']):
            if t>=len(ct):continue
            x=p['crib'][b][t]
            if x is None:return dict(kind='NO_CONTRADICTION_BEFORE_UNKNOWN',depth=depth)
            y=ct[t];card=decks[b][p['readers'][x]];now=dict(body=b,clock=t,card=card,glyph=y)
            if (card in names and names[card]['glyph']!=y) or (y in glyphs and glyphs[y]['card']!=card):
                return dict(kind='NO_NAMING_CAN_SATISFY_FIXED_MOVES',depth=depth,event=now,earlier=names.get(card) if card in names and names[card]['glyph']!=y else glyphs[y],all_positions_supplied=True)
            names[card]=now;glyphs[y]=now;depth+=1
            decks[b]=[decks[b][(v+1)%p['n']] for v in key['T'][x]]
    return dict(kind='COMPLETE',depth=depth)
def main():
    background();clock('diagnosis_before',True);s1=read(R/'STAGE1.json');assert s1['status']=='STOP_NO_GO'
    source=(ROOT/'scripts/tt1298_search.cpp').read_text()
    # Diagnostic only: hold the supplied moves fixed; naming mutations and
    # Hungarian fitnames remain unchanged. All fresh internal resets retain T.
    changed=source.replace('int mode=ri(100);','int mode=ri(35);').replace('ce=evaluate(current);}', 'current.t=bk.t;ce=evaluate(current);}')
    changed=changed.replace('++iterations;\n  double now=elapsed();','++iterations;\n  if(havecert)break;\n  double now=elapsed();')
    assert changed!=source and changed.count('current.t=bk.t;')==1 and changed.count('if(havecert)break;')==1
    (G/'name_search.cpp').write_text(changed)
    dump('DIAGNOSIS_FREEZE',dict(utc=utc(),seconds_ceiling_per_language=300,starting_names='identity, unknown; not original',moves='true supplied and fixed',changes=['mutationmode range100->35:onlyexisting name swaps','internal random-key restart copies retained fixed moves','stop at first internally complete physical certificate, then independently re-encrypt; no truth-based stopping'],source=pin(G/'name_search.cpp'),selection='original certified-key preference; early certificate stop is diagnostic only',reason='No complete physical plaintext reached50%; invalid forced-letter projections do not count as physical recovery'))
    checkpoint('diagnosis_frozen')
    call(['clang++','-O3','-std=c++17',G/'name_search.cpp','-o',G/'name_search'],'compile_name_search',120)
    rows=[]
    for la in ('en','fi'):
        p=read(G/f'inputs/{la}75.json');a=read(G/f'answers/{la}.json');stem=G/f'outputs/diagnosis_{la}'
        key=dict(q=list(range(83)),T=a['key']['T']);native_input(p,str(stem)+'.in');keyfile(str(stem)+'.warm',key)
        took=call([G/'name_search',str(stem)+'.in',G/f'lm_{la}.bin',str(stem)+'.out',300,1366600+(la=='fi'),str(stem)+'.warm'],'name_search_'+la,315)
        out=parse(str(stem)+'.out');out['seconds']=took;assert out['key']['T']==a['key']['T'];write(str(stem)+'.json',out)
        # This entire diagnostic is itself a timed child; certificate calls are
        # bounded by the controller's diagnostic cap.
        rows.append(dict(language=la,**grade(p,a,out),seconds=took,proposals=out['proposals']))
    conflicts=[]
    for row in s1['rows']:
        if row['case']=='null75':continue
        o=read(G/f'outputs/{row["tag"]}.json');p=read(G/f'inputs/{row["case"]}.json')
        a=read(G/f'answers/{row["case"][:2]}.json')
        conflicts.append(dict(tag=row['tag'],**prefix_conflict(p,o['key']),physical_prefixes=physical_prefixes(p,o['key'],a)))
    dump('DIAGNOSIS',dict(status='COMPLETE',rows=rows,pilot_fixed_move_conflicts=conflicts,diagnostic_only=True,no_recovery_gate_credit=True,awake_seconds=clock('diagnosis_complete')))
    checkpoint('diagnosis')
if __name__=='__main__':main()
