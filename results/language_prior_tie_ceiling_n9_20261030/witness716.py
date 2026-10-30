"""Independent physical-position replay of every tied legal witness."""
from common import *
from anatomy716 import deck_gauge,rename
from ideal716 import split

def encrypt_positions(key,text):
    n=key['n'];deck=key.get('deck',list(range(n)));assert sorted(deck)==list(range(n));assert len(set(key['read']))==3
    assert sorted(key['S'])==list(range(n));inverse=[]
    for a,action in enumerate(key['actions']):
        assert sorted(action)==list(range(n));assert key['read'][a] not in [action[r] for r in key['read']]
        pairs=key['pairs'][a];assert len(pairs)==1;x,y=pairs[0];assert x!=y
        predicted=key['S'].copy();predicted[x],predicted[y]=predicted[y],predicted[x];assert predicted==action
        inv=[0]*n
        for site,src in enumerate(action):inv[src]=site
        inverse.append(inv)
    start=[deck.index(card) for card in range(n)];out=[]
    for body in text:
        positions=start.copy();observed=[]
        for a in body:
            observed.append(positions.index(key['read'][a]));positions=[inverse[a][site] for site in positions]
        out.append(observed)
    return out

def run():
    clock('witness_replay_before');auth=read('AUTHENTICATION.json');rivals=read('RIVAL_ROWS.json')['rows'];rows=[];chars=0
    for rec in auth['records']:
        root=REPO/rec['root'];stem=rec['stem'];packet=json.loads((root/f'generated/solver/{stem}.input.json').read_text());out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());answer=json.loads((root/f'generated/evaluator/{stem}.answer.json').read_text());ct=packet['ciphertext'];lens=packet['params']['lengths']
        count=0
        for i in rec['top_indices']:
            row=out['rows'][i];text=split(row['plaintext'],lens);assert encrypt_positions(row['key'],text)==ct;count+=1;chars+=sum(lens)
        assert encrypt_positions(answer['key'],answer['plaintext'])==ct;count+=1;chars+=sum(lens)
        aligned=0
        for rival in (r for r in rivals if r['stem']==stem):
            row=out['rows'][rival['rival_index']];name=rival['best_naming'];key=rename(deck_gauge(row['key']),name);text=split([name[x] for x in row['plaintext']],lens);assert encrypt_positions(key,text)==ct;count+=1;aligned+=1;chars+=sum(lens)
        rows.append(dict(stem=stem,top_witnesses=len(rec['top_indices']),plant_witnesses=1,aligned_rivals=aligned,total=count,all_legal_and_exact_reencryption=True))
    save('WITNESS_REPLAY.json',dict(status='PASS',rows=rows,witnesses=sum(r['total'] for r in rows),characters=chars,aligned_rivals=sum(r['aligned_rivals'] for r in rows),independent_card_position_replay=True,checkpoint=clock('witness_replay_checkpoint')))
    print('Physical re-encryption:',sum(r['total'] for r in rows),'witnesses;',chars,'characters',flush=True)
if __name__=='__main__':run()
