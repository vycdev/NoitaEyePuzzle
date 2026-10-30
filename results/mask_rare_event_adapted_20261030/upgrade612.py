"""Before-controls implementation completion; never mutates predecessor files."""
from pathlib import Path
P=Path(__file__).resolve().parent
p=P/'adapted612.cpp';s=p.read_text()
s=s.replace('runticks=0;','runticks=0,e1=-1,e2=-1;')
s=s.replace('if(target==2){int old=phase;', 'if(target==7){stage=3;bool wanted=t<24||!((t-24)<4||((t-24)>=8&&(t-24)<12));return eq==wanted;}if(target==2){if(t==0&&eq)return false;int old=phase;')
s=s.replace('t==0?1:p.edit?2./3:rate;', 'source==4?(t==p.e1||t==p.e2?1:0):source==5?(t==24||t==32?1:0):source==6?((t>=24&&(t<28||(t>=32&&t<36)))?1:0):t==0?1:p.edit?2./3:rate;')
s=s.replace('int order=3,c=p.cy;const double*pr=b.dist(c,order);', 'int order=source==3?0:3,c=source==3?0:p.cy;const double*pr=b.dist(c,order);')
s=s.replace('pl[a]*pe*pr[z]/(mutation?1:den)', 'pl[a]*pe*(source==4?1./(A-1):pr[z]/(mutation?1:den))')
s=s.replace('for(int j=(int)op.size()-3;j<(int)op.size();j++)', 'for(int j=max(0,(int)op.size()-3);j<(int)op.size();j++)')
s=s.replace('vector<Particle>ps(n,p),next(n);double estimate=1;', 'vector<Particle>ps(n,p),next(n);if(source==4)for(auto &x:ps){x.e1=gen()%25;x.e2=gen()%24;if(x.e2>=x.e1)x.e2++;}double estimate=1;')
p.write_text(s)
p=P/'newcontrols612.py';s=p.read_text();s=s.replace("values=[adapted_finite(k,law,4096,612010000+i+(100 if name=='CG8' else 0)) for i in range(16)]", "path=packet(G/'tmp'/'finite.packet',UniformBook(len(k['read'])),k,[])\n        values=[compiled(path,'smc',5 if law=='two' else 6,7,49,4096,612010000+i+(100 if name=='CG8' else 0))['estimate'] for i in range(16)]")
s=s.replace("elif stage=='physical':", "elif stage=='mid':mid_depth(audit())\n    elif stage=='reachable':reachable(audit())\n    elif stage=='physical':")
# Insert before main so methods exist before dispatch.
at=s.index("if __name__=='__main__':")
methods='''def mid_depth(bs):
    clock('controls_mid_start');settings=json.loads((P/'CENSUS_SELECTION.json').read_text())['mid_depth'];rows=[]
    for u in range(64):
        b=bs[u%len(bs)];seed=612040000+u;op,at=b.opening(seed);k=family(make_core(seed,b.A),'K0');other=family(make_core(seed+10000,b.A),'K0')
        path=packet(G/'tmp'/'mid.packet',b,k,op,other)
        ex=compiled(path,'census','S1','NE',4,200000000,20)
        for rep in (0,1):
            z=compiled(path,'smc','S1','NE',4,4096,seed+100000+rep);rows.append(dict(unit=u,replicate=rep,seed=seed,exact_prefix_count_lower=ex['count_by_depth'][-1],exact_prefix_capped=ex['capped'],**z))
    mean=float(np.mean([r['estimate'] for r in rows]));expected=settings['iid_benchmark'];diff=abs(math.log10(mean/expected)) if mean else math.inf
    out=dict(units=64,systems=128,mean=mean,iid_benchmark=expected,difference_decades=diff,prefix_path_count_lower_mean=float(np.mean([r['exact_prefix_count_lower'] for r in rows])),pass_control=diff<=.5)
    save(G/'mid_rows.json',rows);save(P/'CONTROL_MID.json',out);clock('controls_mid_complete',**out);return out

def reachable(bs):
    from controls612 import band,smc as old_smc
    clock('controls_reachable_start');out={};rows=[]
    for lang,hits in [('en',62),('fi',49)]:
        pool=[b for b in bs if b.meta['language']==lang];direct_hits=0;est=[]
        for u in range(512):
            b=pool[u%len(pool)];seed=612050000+(10000 if lang=='fi' else 0)+u;op,at=b.opening(seed);k=family(make_core(seed,b.A),'K0')
            z=old_smc(k,b,op,'CONTROL','ANY13',1,seed,direct=True,control='K0single');direct_hits+=int(z['estimate'])
            if u<16:
                path=packet(G/'tmp'/'reachable.packet',b,k,op)
                for rep in (0,1):
                    v=compiled(path,'smc',3,'ANY13',65,4096,seed+100000+rep);est.append(v['estimate']);rows.append(dict(control='K0single',language=lang,unit=u,replicate=rep,**v))
        mean=float(np.mean(est));historical=band(hits,512);own=band(direct_hits,512)
        out['K0_'+lang]=dict(direct_hits=direct_hits,direct_n=512,smc_mean=mean,historical_expanded_band=historical,direct_expanded_band=own,pass_control=historical[0]<=mean<=historical[1] and own[0]<=mean<=own[1]);clock('controls_reachable_'+lang,**out['K0_'+lang])
    pool=[next(b for b in bs if b.meta['book']==bid) for bid in (1400,11940)];direct_hits=0;est=[]
    for u in range(2000):
        b=pool[u%2];seed=612070000+u;op,at=b.opening(seed);k=family(make_core(seed,b.A),'LF4-CORE8')
        z=old_smc(k,b,op,'CONTROL','ANY13',1,seed,direct=True,control='LF4k2');direct_hits+=int(z['estimate'])
        if u<32:
            path=packet(G/'tmp'/'reachable.packet',b,k,op)
            for rep in (0,1):
                v=compiled(path,'smc',4,'ANY13',25,4096,seed+100000+rep);est.append(v['estimate']);rows.append(dict(control='LF4k2',language=b.meta['language'],unit=u,replicate=rep,**v))
    mean=float(np.mean(est));historical=band(469,2000);own=band(direct_hits,2000)
    out['LF4_CORE8']=dict(direct_hits=direct_hits,direct_n=2000,smc_mean=mean,historical_expanded_band=historical,direct_expanded_band=own,pass_control=historical[0]<=mean<=historical[1] and own[0]<=mean<=own[1]);out['pass_control']=all(v['pass_control'] for v in out.values())
    save(G/'reachable_rows.json',rows);save(P/'CONTROL_REACHABLE.json',out);clock('controls_reachable_complete',pass_control=out['pass_control']);return out

'''
s=s[:at]+methods+s[at:];p.write_text(s)
