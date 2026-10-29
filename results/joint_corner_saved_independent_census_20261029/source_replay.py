"""Independent replay of S1 optional copies and BE3 source edits from saved bases."""
import copy,hashlib,json
from pathlib import Path
from measures import OPEN
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated')
OUT=Path(__file__).resolve().parent
MASK=(1<<32)-1
class Rng:
    def __init__(self,tags):self.s=int.from_bytes(hashlib.sha256(json.dumps(tags,separators=(',',':')).encode()).digest()[:4],'little')
    def below(self,n):
        self.s=(self.s+0x6D2B79F5)&MASK
        t=((self.s^(self.s>>15))*(self.s|1))&MASK
        t=((t+(((t^(t>>7))*(t|61))&MASK))&MASK)^t
        return (((t^(t>>14))&MASK)*n)//(1<<32)
def tree(words):
    result=[]
    for i,a in enumerate(words):
        for b in words[i+1:]:
            d=0
            while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
            result.append(d)
    return result
def split_tree():
    mat=[[0]*9 for _ in range(9)];p=iter(PREFIX)
    for i in range(9):
        for j in range(i+1,9):mat[i][j]=mat[j][i]=next(p)
    out=[]
    for t in range(25):
        visited=set()
        for i in range(9):
            if i in visited:continue
            parent=[j for j in range(9) if j==i or mat[i][j]>=t];visited.update(parent); grouped=set();children=[]
            for j in parent:
                if j not in grouped:
                    group=[h for h in parent if h==j or mat[j][h]>t];grouped.update(group);children.append(group)
            if len(children)>1:out.append({'fork':t,'parent':parent,'children':children})
    return out
def replay(record,level):
    base=copy.deepcopy(record['base']); trial=record['trial'];pt=base['pt']; events=base['events']; second=0
    if level=='S1':
        random=Rng([236000000,'second-copy-opportunity',trial]);first=events[0]
        for i in range(9):
            if random.below(1000000)<600000:
                second+=1;at=OPEN[i]+1+random.below(len(pt[i])-OPEN[i]-base['original_motif_length'])
                if i not in (1,2):
                    event={'phrase':0,'body':i,'at':at,'source':first['source'],'tokens':first['tokens'],'copy_pass':2};events.append(event)
                    pt[i][at:at+len(event['tokens'])]=event['tokens']
    assert tree(pt)==PREFIX
    snapshot=copy.deepcopy(pt);r=Rng([121000000,'source','TB3',trial]);book=record['book_text'];alphabet=base['alphabet']
    for attempt in range(1,100001):
        pt=copy.deepcopy(snapshot);edits=[]
        for fork in split_tree():
            members=fork['children'][r.below(len(fork['children']))];at=fork['fork']+1;start=r.below(len(book)-2);tokens=[alphabet.index(ch) for ch in book[start:start+3]]
            changed=sum(pt[i][at+k]!=x for i in members for k,x in enumerate(tokens))
            for i in members:pt[i][at:at+3]=tokens
            edits.append({**fork,'members':members,'L':3,'at':at,'start':start,'tokens':tokens,'changed':changed,'masked':0})
        if tree(pt)==PREFIX:break
    else:raise RuntimeError('BE3 attempts exhausted')
    return {'pt':pt,'events':events,'edits':edits,'attempts':attempt,'rejections':attempt-1,'second_optional_count':second}
def main():
    pin=json.loads((OUT/'generated'/'SELECTION.json').read_text());ids={l:min(x['trial'] for x in pin['identities'] if x['language']==l) for l in ('en','fi')}
    base={x['trial']:x for x in map(json.loads,(SRC/'main_base.jsonl').open()) if x['trial'] in ids.values()};done=[]
    for line in (SRC/'main_packets.jsonl').open():
        q=json.loads(line)
        if q['trial'] not in ids.values() or q['mechanism']!='TB3' or q['control']:continue
        actual=replay(base[q['trial']],q['source_level'])
        for k,v in actual.items():assert v==q[k],(q['trial'],q['source_level'],k)
        done.append([q['trial'],q['source_level']])
    assert len(done)==4
    (OUT/'generated'/'source_replays.json').write_text(json.dumps({'status':'PASS','group_ids':ids,'source_levels':done},indent=2)+'\n')
    print('PASS: EN/FI source replay at S0 and S1 including events, edits, rejects and final text')
if __name__=='__main__':main()
