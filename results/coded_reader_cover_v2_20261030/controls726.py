from common726 import *
import inspect,copy
import consumers726 as C
import analysis726 as A
def mutant(name,old,new):
    src=inspect.getsource(getattr(C,name));assert old in src,(name,old)
    ns=dict(vars(C));exec(src.replace(old,new,1),ns);return ns[name],src.replace(old,new,1)
def main():
    clock('stage2_consumer_controls_before');check=load(D/'CONTROL_CHECKLIST.json');receipts=[]
    def test(item,fn,old,new,args,want):
        good=getattr(C,fn)(*args);assert good==want,(item,'production',good,want)
        bad,source=mutant(fn,old,new);got=bad(*args);assert got!=want,(item,'uncaught',got)
        rec=dict(item=item,consumer=fn,production=want,mutant=got,expected_rejection=check['items'][item]['expected_rejection'],actual_wrong_code=source)
        n='controls/'+fn+'.json';save(n,rec);check['items'][item].update(status='DONE',receipt=pin(D/n));receipts.append(rec)
    test('no-double kill','no_double_kill','any(','all(',([{'doubles':0},{'doubles':1}],),True)
    test('MAP_KILL','map_kill','<-10','<=-10',([-10],),False)
    test('BAND_KILL','band_kill','45<=','45<',([45],),False)
    test('FLOOR_KILL','floor_kill','2*sj<kj','2*sj<=kj',(16,32,2**-16),False)
    test('S2 reducer','s2','[:32]','[:33]',([0]*32+[1]+[0]*31,),0)
    test('occupancy bins','occupancy','lags[a:b]','lags[a:b+1]',([0]*4+[1]+[0]*59,[1]*64),[0,.25,0,0,0])
    test('early-occupancy check','early_check','<=','<',(6/144,),True)
    test('J5','j5','all(','any(',({'a':True,'b':False},),False)
    test('combined corner reducer','corner',"r['joint'] and","r['joint'] or",(dict(joint=True,S2=0,occupancy_1_4=0,occupancy_5_8=0),),False)
    test('E conjunction reducer','event','all(','any(',(dict(group_corner=True,R=363,J=110,M=252),),False)
    test('E with E8 <= .227','event_e8',"r['E'] and ",'',(dict(E=False,E8=.227),),False)
    class Fake:repeat_map=A.BASE.RED.repeat_map
    S=[list(range(3)) for _ in range(3)]
    H=[dict(i=0,j=j,start=0,end=2,other_start=0,other_end=2,length=2) for j in (1,2)]
    # Real faulty R/J/M consumer changes returned M, on the same physical graph.
    fn,source=mutant('rjm','return red.repeat_map(S,H)','R,J,M=red.repeat_map(S,H);return R,J,R')
    good=C.rjm(S,H,A.BASE.RED);bad=fn(S,H,A.BASE.RED);assert good==(6,2,4) and bad==(6,2,6)
    n='controls/rjm.json';save(n,dict(item='R/J/M',production=good,mutant=bad,actual_wrong_code=source));check['items']['R/J/M'].update(status='DONE',receipt=pin(D/n))
    test('exact paired p','paired','sf(w-1,','sf(w,',([True]*3,[False]*3),dict(wins=3,losses=0,ties=0,n=3,p=.125))
    bb={f:dict(q025=v,q975=v) for f,v in C.TARGET.items()};bb['J']['q975']=110
    test('T band','target_band','all(','any(',(bb,),False)
    test('median rise','median_rise','>statistics','>=statistics',([1,2],[1,2]),False)
    test('own-null comparison','null_reaches','count>=1','count>=2',(1,False),True)
    test('13-run census','run_events','t=d+1','t=0',([list(range(20)),list(range(20))],),[])
    test('mask count','mask_count',"'0'*4+'1'*4", "'0'*3+'1'*4",('1'*24+'0'*4+'1'*4+'0'*4+'1'*13,),True)
    boundaries=0
    for n in range(1,129):
        for w in range(n+1):
            want=sum(math.comb(n,j) for j in range(w,n+1))/2**n
            got=C.paired([True]*w+[False]*(n-w),[False]*w+[True]*(n-w))['p'];assert math.isclose(got,want,abs_tol=1e-14);boundaries+=1
    quants=0
    for n in range(1,8193):
        v=range(n)
        for p in (.025,.5,.975):assert C.quant(v,p)==max(0,math.ceil(n*p)-1);quants+=1
    medians=0
    for w in itertools.product((-1,0,1),repeat=8):
        assert C.median_rise([0]*8,w)==(sum(sorted(w)[3:5])>0);medians+=1
    assert all(v['status']=='DONE' for v in check['items'].values())
    check['faulty_consumers_completed_utc']=dt.datetime.now(dt.timezone.utc).isoformat();save('CONTROL_CHECKLIST.json',check)
    save('CONSUMER_CONTROLS.json',dict(status='PASS',items=len(check['items']),all_actual_wrong_code=True,exact_p_boundaries=boundaries,quantile_boundaries=quants,even_median_boundaries=medians))
    clock('stage2_consumer_controls_checkpoint')
if __name__=='__main__':main()
