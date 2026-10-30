#!/Users/vycdev/eyeloop/venv/bin/python
import json, pathlib
from instruments711 import graph,lag,passage_edges
from science711 import FLOORS,predicates,mapcounts,score
from slow711 import audit
OUT=pathlib.Path(__file__).resolve().parent/'generated'

def render(rows,arms):
    counts={a:{'n':0,'Q':0,'corner':0,'E':0,'E8low':0} for a in arms}
    for r in rows:
        x=counts[r['id']];x['n']+=1
        for k in ('Q','corner','E'):x[k]+=bool(r[k])
        x['E8low']+=bool(r['E'] and r['E8'] is not None and r['E8']<=.227)
    lines=['|Arm|n|Q|corner|E|E8 low|','|---|---:|---:|---:|---:|---:|']
    for a,x in sorted(counts.items()):lines.append('|'+a+'|'+'|'.join(str(x[k]) for k in ('n','Q','corner','E','E8low'))+'|')
    return counts,'\n'.join(lines)+'\n'

def run():
    a,b,c=(0,0),(0,1),(1,0)
    assert graph([])[:3]==(0,0,0) and graph([(a,b)])[:3]==(2,1,1)
    assert graph([(a,b),(b,c)])[:3]==(3,1,2) and graph([(a,b),(a,b)])[:3]==(2,1,1)
    assert graph([(a,a)])[:3]==(0,0,0)
    p=[{'i':0,'j':1,'start':0,'other_start':0,'length':3},{'i':0,'j':1,'start':1,'other_start':1,'length':3}]
    assert graph(passage_edges(p))[:3]==(8,4,4)
    edges=[]; v=0
    for size in [4]*70+[3]+[2]*40:
        edges.extend((v,v+i) for i in range(1,size));v+=size
    R,J,M,groups=graph(edges);assert (R,J,M)==(363,111,252)
    valid={k:t for k,t in FLOORS.items()}; valid['triangle_failures']=0
    hits=[0]*64;opp=[36]*64;hits[4]=8;hits[8]=37
    floors,co,q,e=predicates(valid,hits,opp,R,J,M);assert all(floors.values()) and co and q and e
    boundaries={}
    for name,threshold in FLOORS.items():
        for offset in (-1,0,1):
            x=valid.copy();x[name]=threshold+offset
            f,*_=predicates(x,hits,opp,R,J,M);assert f[name]==(offset>=0)
        boundaries[name]='below false, at/above true'
    x=valid.copy();x['triangle_failures']=1;assert not predicates(x,hits,opp,R,J,M)[0]['triangle_agreements']
    for n in (44,45,95,96):
        h=[0]*64;h[4]=8;h[8]=n-8
        assert predicates(valid,h,opp,R,J,M)[1]==(45<=n<=95)
    for n in (5,6,7):
        h=[0]*64;h[0]=n;h[4]=8;h[8]=45-n-8
        assert predicates(valid,h,opp,R,J,M)[1]==(n<=6)
    for n in (7,8,9):
        h=[0]*64;h[4]=n;h[8]=45-n
        assert predicates(valid,h,opp,R,J,M)[1]==(n>=8)
    for r,j,m,want in [(362,111,252,False),(363,110,252,False),(363,111,251,False),(363,111,252,True),(364,112,253,True)]:assert predicates(valid,hits,opp,r,j,m)[2]==want
    # First mismatch at f=1: explicit hits at lags 1, 8, 9, 32, 33.
    aa=[4]+[1]*35;bb=[4,2]+[3]*34
    for d in (1,8,9,32,33):bb[1+d]=aa[1+d]
    lh,lo,s2,e8=lag([aa,bb]);assert [i+1 for i,x in enumerate(lh) if x]==[1,8,9,32,33] and s2==4 and e8==.5
    assert lag([[1,2],[9,2]])[2:]==(0,None) and lag([[1,2],[1,2]])[2:]==(0,None)
    assert lag([[1,2,3],[1,9]])[1][0]==0
    # Map composition: two distinct transpositions do not commute.
    f={0:1,1:0,2:2};g={0:0,1:2,2:1};ident={0:0,1:1,2:2}
    def comm(x,y):return sum(x[y[k]]!=y[x[k]] for k in x if k in y and y[k] in x and x[k] in y)
    assert comm(f,g)==3 and comm(f,ident)==0
    def ph(i,j,perm):return {'i':i,'j':j,'start':0,'end':5,'other_start':0,'other_end':5,'offset':0,'length':5,'arrows':list(enumerate(perm))}
    toy=[[0,1,2,3,4] for _ in range(3)]
    consistent=[ph(0,1,[0,1,2,3,4]),ph(1,2,[0,1,2,3,4]),ph(0,2,[0,1,2,3,4])]
    conflict=[ph(0,1,[1,0,2,3,4]),ph(1,2,[0,2,1,3,4]),ph(0,2,[0,1,2,3,4])]
    good=mapcounts(toy,consistent);bad=mapcounts(toy,conflict)
    assert good==audit(toy,consistent) and bad==audit(toy,conflict)
    assert (good['closures'],good['triangle_agreements'],good['triangle_failures'],good['noncommuting'])==(1,5,0,0)
    assert (bad['closures'],bad['triangle_agreements'],bad['triangle_failures'],bad['noncommuting'])==(1,0,18,3)
    # Actual deliberately faulty routes and their fixed witnesses.
    faults={}
    # Each mutation is executed against the same fixed input and must differ from truth.
    correct_index={(1,'A'):{'value':7}}
    faulty_lookup=lambda trial,arm:correct_index.get((arm,trial))
    faults['tuple_key_swap']=faulty_lookup(1,'A')!=correct_index[(1,'A')]
    baseline=graph([((0,4),(1,4))])[:3]
    def added_opening(es):return graph(es+[((0,0),(1,0))])[:3]
    def added_label(es):return graph(es+[((0,7),(2,7))])[:3]
    faults['opening_edges']=added_opening([((0,4),(1,4))])!=baseline
    faults['label_edges']=added_label([((0,4),(1,4))])!=baseline
    def singleton_mutant(es,all_nodes):
        r,j,m,gs=graph(es); single=len(set(all_nodes)-set().union(*gs));return r+single,j+single,m
    faults['singleton_count']=singleton_mutant([(a,b)],[a,b,c])!=(2,1,1)
    def rank_mutant(es):
        r,j,m,gs=graph(es);return r,j,r+j
    faults['graph_rank']=rank_mutant(edges)!=(R,J,M)
    def wrong_composition(x,y):return sum(x[y[k]]!=x[y[k]] for k in x if k in y and y[k] in x and x[k] in y)
    faults['composition_direction']=wrong_composition(f,g)!=comm(f,g)
    def shifted_lag(x,y):
        fork=0
        while fork<min(len(x),len(y)) and x[fork]==y[fork]:fork+=1
        return [int(fork+d-1<min(len(x),len(y)) and x[fork+d-1]==y[fork+d-1]) for d in range(1,65)]
    faults['lag_shift']=shifted_lag(aa,bb)!=lh
    def reversed_early(h,o):return sum(h[:4])*144>=6*sum(o[:4])
    early5=[0]*64;early5[0]=5;early5[4]=8;early5[8]=32
    faults['inequality_direction']=predicates(valid,early5,opp,R,J,M)[1] and not reversed_early(early5,opp)
    assert all(faults.values())
    # The actual serialized consumer distinguishes Q, E and the narrower E8 event.
    rows=[{'id':'A','Q':True,'corner':False,'E':False,'E8':.1}, {'id':'A','Q':True,'corner':True,'E':True,'E8':.5}, {'id':'B','Q':True,'corner':True,'E':True,'E8':.2}]
    rows += [{'id':f'661_{i}','Q':False,'corner':False,'E':False,'E8':None} for i in range(5)] + [{'id':f'680_{i}','Q':False,'corner':False,'E':False,'E8':None} for i in range(9)]
    arms=['A','B','EMPTY']+[f'661_{i}' for i in range(5)]+[f'680_{i}' for i in range(9)]
    rows=json.loads(json.dumps(rows)); counts,md=render(rows,arms); assert counts['A']=={'n':2,'Q':2,'corner':1,'E':1,'E8low':0} and counts['B']['E8low']==1 and counts['EMPTY']['n']==0
    assert render(list(reversed(rows)),list(reversed(arms)))==(counts,md)
    empty,blank=render([],['A']); assert empty['A']['n']==0 and '|A|0|0|0|0|0|' in blank
    # Complete allocation: 256 distinct blocks in each cohort and every role.
    selection=json.loads((OUT/'SELECTION.json').read_text()); allocation=[]; expected={}
    for cohort in ('661','680'):
        roles=selection[cohort]['roles']
        for index,block in enumerate(selection[cohort]['selected']):
            for ri,role in enumerate(roles):
                # Three deliberate cases distinguish Q alone, E with high E8, and E with low E8.
                q=index<3 and ri==0; co=index in (1,2) and ri==0; event=q and co
                allocation.append({'id':cohort+'/'+role,'trial':block['trial'],'Q':q,'corner':co,'E':event,'E8':(.5 if index==1 else .2) if event else None})
        expected[cohort+'/'+roles[0]]={'n':256,'Q':3,'corner':2,'E':2,'E8low':1}
        for role in roles[1:]:expected[cohort+'/'+role]={'n':256,'Q':0,'corner':0,'E':0,'E8low':0}
    allocation=json.loads(json.dumps(allocation)); assert len(allocation)==3584
    observed,allocation_md=render(allocation,sorted(expected));assert observed==expected
    assert render(allocation[::-1],sorted(expected))==(expected,allocation_md)
    (OUT/'ALLOCATION_FIXTURE.json').write_text(json.dumps({'rows':allocation,'expected':expected},sort_keys=True)+'\n')
    result={'status':'PASS','floor_boundaries':boundaries,'faults_detected':faults,'graph_fixture':[R,J,M],'lag_hit_lags':[1,8,9,32,33],'empty_report':blank,'allocation_report':md,'full_allocation_rows':len(allocation),'full_allocation_expected':expected,'limits':'The synthetic floor boundary tests exercise predicates; maps and cycles also require pilot and independent slow comparison.'}
    (OUT/'CONTROLS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result))
if __name__=='__main__':run()
