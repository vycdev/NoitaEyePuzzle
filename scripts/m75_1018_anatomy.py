"""Post-seal supplied-truth diagnostics; no recovery or gate credit."""
from m75_1018_common import *
from m75_1018_models import pull,readers
def main():
    clock('stage5_anatomy_before');assert(R/'PILOT_OUTPUT_SEAL1018.json').exists()
    jobs=read(G/'PILOT_JOBS1018.json');rows=read(G/'PILOT_ROWS1018.json');out=[];seen=set()
    for i,j in enumerate(jobs):
        if j['tag']!='truth':continue
        key=(j['proposal'],j['plant'],j['shape'])
        if key in seen:continue
        seen.add(key);ans=read(ROOT/j['answer']);A=j['A'];w=ans['w'];rs=readers(A);P=[pull('M61_A4',tuple(w),a,A)for a in range(A)];bad=[list(x)for x in j['ties']if ans['text'][x[0]][x[1]]!=ans['text'][x[2]][x[3]]]
        q=[-1]*83;owner={};at=[0]*9;decks=[list(range(83))for _ in range(9)]
        if j['proposal']=='ANCHOR8':
            for y in range(8):q[y]=y;owner[y]=y
        literal={(b,t):a for b,k in enumerate(j['known'])for t,a in enumerate(k)if a>=0};parent=list(range(1027))
        def root(x):
            while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
            return x
        for b,t,c,u in j['ties']:parent[root(OFF[c]+u)]=root(OFF[b]+t)
        names={};conflict=False
        for (b,t),a in literal.items():
            x=root(OFF[b]+t)
            if x in names and names[x]!=a:conflict=True
            names[x]=a
        changed=True
        while changed and not conflict:
            changed=False
            for b in range(9):
                while at[b]<L[b]:
                    t=at[b];y=j['ct'][b][t];x=root(OFF[b]+t);a=names.get(x)
                    if a is not None:
                        p=decks[b][rs[a]]
                        if(q[y]>=0 and q[y]!=p)or(p in owner and owner[p]!=y):conflict=True;break
                        q[y]=p;owner[p]=y
                    elif q[y]>=0:
                        a=next((a for a,r in enumerate(rs)if decks[b][r]==q[y]),None)
                        if a is None:conflict=True;break
                    else:break
                    if x in names and names[x]!=a:conflict=True;break
                    names[x]=a;decks[b]=[decks[b][p]for p in P[a]];at[b]+=1;changed=True
                if conflict:break
        actual=next((r for r in rows if r.get('kind')=='proposal'and r.get('job')==i),None)
        candidates=[]
        for b in range(9):
            if at[b]>=L[b]:candidates.append(0);continue
            t=at[b];x=root(OFF[b]+t);allowed=[a for a,r in enumerate(rs)if decks[b][r]not in owner and(x not in names or names[x]==a)];candidates.append(len(allowed))
        profile=actual.get('word_nodes',[])if actual else[];dominant=max(range(len(profile)),key=profile.__getitem__)if profile else None
        out.append(dict(proposal=j['proposal'],plant=j['plant'],A=A,shape=j['shape'],searched=actual is not None,source_predicate_false_pairs=len(bad),false_pair_examples=bad[:12],literal_root_conflict=conflict,truth_keyword=w[:2],forced_bound_names=sum(p>=0 for p in q),forced_frontiers=at,unfiltered_reader_counts_at_root=candidates,native_nodes=actual['nodes']if actual else None,native_truth_keyword_nodes=profile[w[0]*A+w[1]]if profile else None,native_dominant_keyword=[dominant//A,dominant%A]if dominant is not None else None,native_dominant_keyword_nodes=profile[dominant]if dominant is not None else None,native_last_keyword=actual.get('last_keyword')if actual else None,native_extra_prunes={k:actual.get(k,0)for k in ['tie_rejects','prior_rejects','ac_removed']}if actual else None))
    write(R/'ANATOMY_SUPPLIED_TRUTH1018.json',dict(cells=out,post_seal_only=True,new_key_searches=0,warning='These use the revealed synthetic keyword solely to replay forced root bindings. They are not recovery runs, fresh validation, or evidence that a capped subtree is empty. Candidate counts are the raw reader-bank relaxation, before the extra order/affine/RELAC filters.'))
    clock('stage5_anatomy_done',cells=len(out))
if __name__=='__main__':main()
