"""Independent final consumer. No production/search/encoder/source imports.

Synthetic sources are rebuilt directly from public-book provenance. Mathematical
definitions and the pinned native null detector are shared, not authorship.
"""
from c1k1_eye_common933 import *
import itertools
import ctypes as C
import numpy as np
def physical(model,key,texts):
    m,h=key[-2:];assert 1<=m<83 and 0<=h<83
    matrices=[q for q in itertools.product(range(3),repeat=4) if (q[0]*q[3]-q[1]*q[2])%3==1]
    out=[]
    for body in texts:
        previous=82;wire=[]
        if model=='C1':
            u,v,carry=key[:3];assert u in range(1,27) and u%3 and 0<=v<27 and 0<=carry<27
        elif model=='K1':
            assert 0<=key[0]<19683
            board=[[(key[0]//3**(3*r+c))%3 for c in range(3)] for r in range(3)]
        elif model=='M1':
            assert key[0] in range(24) and key[1] in range(3)
            A,B,C0,D=matrices[key[0]];H=key[1]
        else:
            p,q=key[:2];assert 0<=p<29 and 0<=q<29 and (p,q)!=(0,0)
        for a in body:
            assert 0<=a<27
            if model=='C1':
                carry,d=divmod(u*a+v+carry,27);previous=(previous+d+1)%83
            else:
                if model=='K1':
                    trit=[a%3,a//3%3,a//9]
                    b=sum(((trit[j]+board[0][j])%3)*3**j for j in range(3))
                    tag=(board[1][0]+2*board[1][1]+board[1][2])%3
                    rotate=board[2][0]+3*board[2][1]+9*board[2][2]
                elif model=='M1':
                    x,y,z=a%3,a//3%3,a//9
                    b=(A*x+B*y)%3+3*((C0*x+D*y)%3)+9*((z+H)%3)
                    tag=(A+D)%3;rotate=A+3*B+9*C0+27*D
                else:b=(a+(p+q)%27)%27;tag=p%3;rotate=q
                rank=(3*b+tag+rotate)%82
                previous=[v0 for v0 in range(83) if v0!=previous][rank]
                if model=='K1':
                    for j in range(3):board[j][j]=(board[j][j]+trit[j])%3
                    shear=((1,1,0),(0,1,1),(1,1,1))
                    board=[[sum(shear[r][j]*board[c][j] for j in range(3))%3 for c in range(3)] for r in range(3)]
                elif model=='M1':
                    N=((1+x*y,x),(y,1));old=((A,B),(C0,D))
                    changed=[[sum(N[r][j]*old[j][c] for j in range(2))%3 for c in range(2)] for r in range(2)]
                    A,B=changed[0];C0,D=changed[1];H=(H+z)%3
                else:p,q=q,(p+(a+1)*q)%29
            wire.append((m*previous+h)%83)
        out.append(wire)
    return out
def canonical(a):
    return [len(set(a[:t])) if x not in a[:t] else next(j for j,y in enumerate(dict.fromkeys(a[:t])) if y==x) for t,x in enumerate(a)]
def report_metrics(ct):
    def ioc(a):
        n=len(a);return 83*sum(v*(v-1) for v in collections.Counter(a).values())/(n*(n-1))
    flat=sum(ct,[]);n=len(flat)
    return dict(labels=len(set(flat)),entropy=-math.fsum(v/n*math.log2(v/n) for v in collections.Counter(flat).values()),
        pooled_normalized_ioc=ioc(flat),body_normalized_ioc=[ioc(b) for b in ct],
        max_frequency=max(collections.Counter(flat).values())/n)
def main():
    checkpoint('stage5_before_independent_decision_recount');start=time.monotonic()
    # Eye decisions are already independently re-enumerated in Stage3. This stage
    # consumes hashes, numeric counts and labels, never reopens the Eye arrays.
    eye=read(R/'EYE_RECOUNT.json');assert eye['pass_recount']
    result=read(R/'EYE_RESULT.json')['result']
    assert eye['labels']=={m:result['summaries'][m]['label'] for m in ['C1','K1']}
    for row in eye['rows']:
        assert row['C1_legal']==row['K1']['complete_legal']==row['K1']['cap']==0
        assert row['C1_best_slope']['violations']>0
        assert sum(row['K1'][k] for k in ['first_code_81_failures','first_wrong_tag_failures','first_equal_label_failures'])==133962498
    synthetic=[]
    for model in ['C1','K1']:
        folder=G/f'standin_v2_{model}';out=read(folder/f'{model}_PARENT.json');seal=read(folder/'OUTPUT_SEAL.json')
        for row in seal['rows']:assert sha(folder/(row['label']+'.json'))==row['sha256']
        parent_hash=read(folder/'INPUT_COMMITMENT.json')['parent_sha256'];cipher=None
        for j in out['accepted_indices']:
            c=out['candidates'][j];ct=physical(model,c['key'],c['plaintext']);assert digest(ct)==parent_hash
            if cipher is None:cipher=ct
        assert cipher is not None
        row=dict(model=model,standin_admitted_keys_physically_reencrypted=len(out['accepted_indices']))
        if model=='K1':
            # Nonempty control for the newly derived code/tag-table census.
            a=np.ascontiguousarray(sum(cipher,[]),dtype=np.int32);sizes=np.asarray(L,np.int32)
            receipt=np.zeros(6,np.uint64);depth=np.zeros(1028,np.uint64)
            lib=C.CDLL(str(G/'recount933.dylib'));lib.recount933.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_double]
            assert lib.recount933(a.ctypes.data,sizes.ctypes.data,9,receipt.ctypes.data,depth.ctypes.data,120.0)==0
            assert receipt[0]==133962498 and receipt[4]==out['stats']['full_legal'] and not receipt[5]
            row.update(independent_full_domain_positive_control=True,legal=int(receipt[4]))
        synthetic.append(row)
    screen=read(R/'STAGE4_SCREEN.json');detail=read(G/'stage4_screen_details.json')
    assert sha(G/'stage4_screen_details.json')==screen['details_sha256']
    books={98:(G/'books/text98.txt').read_text()};recounts=[]
    for model in detail['rows']:
        total_rich=total_equal=total_doubles=0
        for row in model['rows']:
            texts=[['?']*n for n in L]
            provenance=row['source_provenance']
            for w in provenance['base']:
                texts[w['body']][w['target_start']:w['target_start']+w['length']]=books[w['book']][w['offset']:w['offset']+w['length']]
            for w in provenance['overwritten_repeat_windows']:
                texts[w['body']][w['target_start']:w['target_start']+w['length']]=books[w['book']][w['offset']:w['offset']+w['length']]
            assert all('?' not in b for b in texts)
            pt=[[ABC.index(c) for c in b] for b in texts];assert digest(pt)==row['plaintext_sha256']
            ct=physical(model['model'],row['key'],pt);assert digest(ct)==row['ciphertext_sha256']
            metrics=report_metrics(ct)
            for k,v in metrics.items():
                expected=row['metrics'][k]
                if isinstance(v,list):assert max(abs(x-y) for x,y in zip(v,expected))<1e-10
                else:assert abs(v-expected)<1e-10
            doubles=sum(x==y for b in ct for x,y in zip(b,b[1:]));assert doubles==row['doubles'];total_doubles+=doubles
            rich=equal=0
            for p in row['passages']:
                b,c=p['body_pair'];s,t=p['starts'];good=False;strong=False
                for n in range(25,35):
                    for offset in range(35-n):
                        x=ct[b][s+offset:s+offset+n];y=ct[c][t+offset:t+offset+n]
                        if canonical(x)==canonical(y):
                            good=True
                            if n-len(set(x))>=3 and 4*sum(u==v for u,v in zip(x,y))<=n:strong=True
                assert good==p['equality_isomorph'] and strong==p['strong_isomorph']
                equal+=good;rich+=strong
            assert rich==row['strong_pairs'] and equal==row['equality_pairs']
            total_rich+=rich;total_equal+=equal
        label='MAP_POOR' if total_doubles or total_rich==0 else 'SCREEN_SURVIVES'
        assert label==model['label'] and total_rich==model['strong_pair_hits'] and total_equal==model['equality_pair_hits']
        assert model['random_keys']==16 and model['repeated_passage_pair_trials']==288
        recounts.append(dict(model=model['model'],label=label,keys_reencrypted=16,pairs_recounted=288,
            rich_pairs=total_rich,equality_pairs=total_equal,doubles=total_doubles,metrics_recounted=True))
    assert all(r['label']=='MAP_POOR' for r in recounts)
    write(R/'FINAL_RECOUNT.json',dict(pass_recount=True,eye_labels=eye['labels'],synthetic_positive_controls=synthetic,
        stage4=recounts,pilots_run=0,pilot_decisions='Not admitted: both MAP_POOR under the pre-measurement rule.',
        whole_domain_stage4_cost_calls=0,stage4c_cost='NOT_APPLICABLE_MAP_POOR',stage4d='NOT_APPLICABLE_NO_PILOT_RECOVERS',
        readable_eye_text=False,seconds=time.monotonic()-start,eye_array_access=False,
        independence='No production imports. Public sources reconstructed by provenance; new literal forward matrix implementation; independently computed equality patterns, IoC/entropy, counts and labels. Same executor and model definitions.'))
    charge('stage5_independent_positive_controls_synthetic_reconstruction_recount',time.monotonic()-start)
    checkpoint('stage5_complete',eye_labels=eye['labels'],stage4=recounts)
if __name__=='__main__':main()
