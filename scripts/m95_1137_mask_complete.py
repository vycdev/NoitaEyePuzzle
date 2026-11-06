"""Complete the source-context quotient for previously UNKNOWN mask calls."""
from m95_1137_admission import *
def relevant(model,s):
    if model in ['COCHAIN_POLY','COCHAIN_TRIANGLE']:return s[0],s[1]
    if model=='RUN_EDGE':return s[0],s[1],min(4,s[11])
    return s[0],s[1],s[2]
def find_mask(model,k):
    pair=[[0]*24,[0]*24];tested=0
    for start,rest in [(24,3),(32,12)]:
        entry=encode(model,[k,1,0],[pair[0]],switch=99,trace=True)[1][0][-1]
        heads=4 if model in ['COCHAIN_POLY','COCHAIN_TRIANGLE','RUN_EDGE'] else 3
        groups=collections.defaultdict(list);winner=None
        for head in itertools.product(range(27),repeat=heads):
            word=(*head,*([1]*(5-heads)));s=entry;cy=[]
            for t,a in enumerate(word,start):
                p,z=emit(model,k,s,a,t);cy.append(p);s=advance(model,k,s,a,p,z,p,t)
            sig=relevant(model,s)
            for w,out in groups[sig]:
                if cy[4]==out[4] and all(x!=y for x,y in zip(cy[:4],out[:4])):winner=(list(w),list(word));break
            tested+=1
            if winner:break
            groups[sig].append((word,cy))
        if winner is None:return dict(status='CAPPED',reason='Fixed quotient-witness domain exhausted; general49-clock source search UNKNOWN.',tested=tested)
        for b in range(2):pair[b]+=winner[b]+[0]*rest
    ct=literal(model,[k,1,0],pair,switch=99);assert encode(model,[k,1,0],pair,switch=99)==ct and [x==y for x,y in zip(*ct)]==MASK
    return dict(status='SAT',k=k,plaintext=pair,ciphertext=ct,tested=tested,relevant_state_only=True,independent_literal49clock_check=True)
def main():
    clock('stage2_mask_completion_before');old=read(R/'ADMISSION_FINAL1137.json');todo=[r['id'] for r in old['rows'] if r['status']=='CAPPED_MASK']
    write(R/'MASK_COMPLETION_PROTOCOL1137.json',dict(before_calls=True,models=todo,original=pin(R/'ADMISSION_FINAL1137.json'),reason='The original fixed witness subdomain used three varying source letters and two equal tails. For a one-predecessor increment chart, equality at the second equal tail forces equality one clock too early. The cap is preserved as UNKNOWN, never regraded as an exclusion or failed recovery.',new_domain='For one-predecessor charts vary four source letters and share only the fifth; retain exactly q,b (plus capped run length where used). Other charts keep the two-predecessor quotient.',calls='All four k, no selected mechanical value; full literal49mask verifies every SATwitness.',recovery_or_gate_runs=0))
    checkpoint('stage2 freeze exact context quotient for unresolved projected masks')
    rows=copy.deepcopy(old['rows'])
    for r in rows:
        if r['id'] not in todo:continue
        r['original_mask_status']='CAPPED_MASK';r['completion_mask']=[find_mask(r['id'],k) for k in range(4)]
        if any(x['status']=='SAT' for x in r['completion_mask']):r['status']='ADMITTED';r['stages'].append('MASKSAT_LITERAL_COMPLETION_SAT')
    write(R/'ADMISSION_COMPLETE1137.json',dict(rows=rows,admitted=[r['id'] for r in rows if r['status']=='ADMITTED'],unresolved=[r['id'] for r in rows if r['status'].startswith('CAPPED')],proposals=24,new=12,Eye_reads=0))
    clock('stage2_mask_completion_complete',models=todo);checkpoint('stage2 finish projected masks without transferring cap exclusion')
if __name__=='__main__':main()
