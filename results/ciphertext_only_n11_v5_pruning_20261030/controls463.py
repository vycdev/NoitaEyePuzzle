"""Full tiny key catalogues, exact rational posterior and every-witness replay."""
import collections,itertools,json,math,subprocess,time
from fractions import Fraction as Q
import common463 as c
c.install()
from controls349 import exact_domain
from solver270 import parse_witness,legal,physical
from solver_single349 import ball_center

def source_input(p):
    out=[p['motif_min'],p['motif_max'],*p['motif_offsets'],*p['prefix'],len(p['forks'])]
    for t,g,children in p['forks']:
        out.extend([t,len(children)])
        for ch in children:out.extend([len(ch),*ch])
    return ' '.join(map(str,out))+'\n'

def native_input(packet,path):
    p=packet['params']
    path.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in packet['ciphertext'])+'\n'+source_input(p))
    return path

HARNESS=r'''
int main(int argc,char**argv){
 ifstream in(argv[1]);ofstream out(argv[2]);
 in>>n>>a>>f>>m;L=0;for(auto& row:ct){int z;in>>z;L+=z;row.resize(z);for(int& x:row)in>>x;}
 READ_SOURCE
 Vec universe(n);iota(universe.begin(),universe.end(),0);prepare_order(0);
 uint64_t bases=0;map<int,vector<Option>> domains;
 for(int mask=0;mask<(1<<n);mask++){
  if(__builtin_popcount(unsigned(mask))!=a||!(mask&(1<<ct[0][0])))continue;
  read.clear();for(int x:universe)if(mask&(1<<x))read.push_back(x);
  F=read;if(f!=a)throw runtime_error("tiny expects F=read");
  inside.assign(n,false);for(int x:F)inside[x]=true;
  auto it=domains.emplace(mask,make_domain()).first;domain=&it->second;
  S=universe;
  do{
   allowed.assign(a,{});normal.assign(a,0);chosen.assign(a,-1);
   for(int j=0;j<a;j++)for(int k=0;k<int(domain->size());k++){
    const auto& op=(*domain)[k];bool ok=true;for(int r:read)if(S[op.t[r]]==read[j])ok=false;
    if(ok){allowed[j].push_back(k);normal[j]+=op.mass;}
   }
   bool positive=true;for(auto z:normal)if(!(z>0))positive=false;if(!positive)throw runtime_error("zero normal");
   ++bases;local.clear();exact_terms.clear();State st;for(auto& d:st.d)for(int x=0;x<n;x++)d[x]=x;
   extend(st,1);
   for(auto& [text,terms]:exact_terms)for(auto& [v,count]:terms){
    out<<text<<'\t'<<base_repr()<<'\t'<<join(v)<<'\t'<<count;
    for(int j=0;j<a;j++)out<<'\t'<<join((*domain)[v[j]<0?allowed[j].front():v[j]].pairs);
    out<<'\n';
   }
  }while(next_permutation(S.begin(),S.end()));
 }
 cerr<<"{\"bases\":"<<bases<<",\"nodes\":"<<nodes<<",\"leaves\":"<<leaves<<",\"endpoint_tests\":"<<endpoint_tests<<" EXTRA_STATS }\n";
}
'''

def build():
    for version in ('v4','v5'):
        path=c.FROZEN/'search349.cpp' if version=='v4' else c.ROOT/'search463.cpp'
        src=path.read_text().split('int main(')[0]
        harness=HARNESS.replace('READ_SOURCE','read_source463(in);' if version=='v5' else '')
        harness=harness.replace(' EXTRA_STATS','' if version=='v4' else ',\\\"support_tests\\\":\"<<support_tests463<<\",\\\"source_rejections\\\":\"<<support_rejections463<<\"')
        target=c.ROOT/f'generated/tiny_{version}.cpp'
        target.write_text(src+harness)
        subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT','-I',str(c.ROOT),str(target),'-o',str(target.with_suffix(''))],capture_output=True,text=True,check=True)

def base_mass(p,S,read,F):
    n,a,f=p['n'],p['a'],p['f'];g=n-f;region=set(F)
    k=sum(S[x] not in region for x in F);cross=Q(7836693,500000000)
    return Q(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*cross**k*(1-cross)**(min(f,g)-k)/math.comb(n,a)/math.comb(n-a,f-a)

def evaluate(packet,path,version):
    p=packet['params'];target=path.with_suffix(f'.{version}.tsv')
    start=time.monotonic()
    r=subprocess.run([str(c.ROOT/f'generated/tiny_{version}'),str(path),str(target)],capture_output=True,text=True,check=True,timeout=900)
    masses=collections.defaultdict(Q);witnesses={};terms=0;cache={};basecache={}
    for line in target.read_text().splitlines():
        encoded,ss,rr,ff,vv,count,*pairs=line.split('\t')
        S,read,F,vec=[tuple(map(int,x.split(','))) for x in (ss,rr,ff,vv)]
        key=parse_witness([ss,rr,ff,*pairs],p)
        raw=c.history().old.decode(key,packet['ciphertext'])
        assert raw is not None and legal(key) and physical(key,raw)==packet['ciphertext']
        flat=c.canon(x for b in raw for x in b)
        assert ''.join(map(str,flat))==encoded
        if F not in cache:cache[F]=exact_domain(p['n'],p['f'],p['m'],F)
        dom=cache[F];base=(S,read,F)
        if base not in basecache:
            normal=[sum(w for t,w in dom if all(S[t[r]]!=read[j] for r in read)) for j in range(p['a'])]
            basecache[base]=base_mass(p,S,read,F),normal
        bm,normal=basecache[base];w=Q(int(count))*bm
        for j,k in enumerate(vec):
            if k>=0:w*=dom[k][1]/normal[j]
        masses[flat]+=w;witnesses.setdefault(flat,key);terms+=1
    from source_probability import probability
    positive={t:w*probability(p,c.history().split(t,p['lengths'])) for t,w in masses.items()}
    positive={t:w for t,w in positive.items() if w}
    z=sum(positive.values());posterior={t:w/z for t,w in positive.items()} if z else {}
    centre=ball_center(positive,p['a'],sum(p['lengths'])//50) if positive else None
    balls={t:sum(w for u,w in posterior.items() if __import__('solver270').aligned_distance(t,u,p['a'])<=sum(p['lengths'])//50) for t in posterior}
    selected_balls=sorted(t for t in balls if balls[t]==max(balls.values())) if balls else []
    return dict(masses=masses,positive=positive,posterior=posterior,centre=centre,selected_balls=selected_balls),dict(version=version,physical_classes=len(masses),positive_classes=len(positive),leaf_terms=terms,all_witnesses_reencrypted=True,stats=json.loads(r.stderr),sha256=c.digest(target),seconds=time.monotonic()-start)

def main():
    before=c.clock('stage2_before');build();oracle=c.history()
    from campaign349 import null_packet
    rows=[]
    for i in range(12):
        c.clock(f'tiny_{i}_before')
        n=6 if i<10 else 7;p=oracle.parameters(n,1)
        p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
        tag=463000000+i;packet,answer=oracle.old.plant(p,tag)
        packet=dict(tag=tag,params=p,ciphertext=packet['ciphertext'])
        null=i in (8,9)
        if null:packet=null_packet(packet,tag)
        path=native_input(packet,c.ROOT/f'generated/tiny{tag}.native')
        reference,vr=evaluate(packet,path,'v4');found,fr=evaluate(packet,path,'v5')
        assert reference['positive']==found['positive'],('positive mass mismatch',i)
        assert reference['posterior']==found['posterior'],('Fraction posterior mismatch',i)
        assert reference['selected_balls']==found['selected_balls'] and reference['centre']==found['centre'],('ball mismatch',i)
        assert len(found['masses'])==len(found['positive']),('v5 retained zero source class',i)
        row=dict(tag=tag,N=n,null=null,positive_set_match=True,Fraction_posterior_match=True,selected_98_balls_match=True,v4=vr,v5=fr)
        rows.append(row);c.save('TINY_PROGRESS.json',dict(rows=rows,checkpoint=c.clock(f'tiny_{i}_checkpoint')))
        print(json.dumps(row),flush=True)
    assert len(rows)>=12 and sum(r['null'] for r in rows)>=2
    assert any(r['v4']['positive_classes']==0 for r in rows)
    end=c.clock('stage2_checkpoint')
    c.save('TINY_CONTROLS.json',dict(status='PASS',cases=len(rows),nulls=sum(r['null'] for r in rows),empty_positive=sum(r['v4']['positive_classes']==0 for r in rows),rows=rows,stage_seconds=end['awake_seconds']-before['awake_seconds']))
    assert end['awake_seconds']-before['awake_seconds']<=2400

if __name__=='__main__':main()
