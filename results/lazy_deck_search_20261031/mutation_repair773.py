print('773_MUTATION_BOUND_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
p=ROOT/'lazy773.cpp';s=p.read_text();start=s.index('Key mutate(');end=s.index('\nvoid pack(',start)
s=s[:start]+'''bool mutationMoved=true;
Key mutate(const Key&k,RNG&r,int kind){
 mutationMoved=true;
 auto rebuild=[&](Key&t){for(int j=0;j<k.a;j++){t.U[j]=t.S;for(int q=0;q<k.m;q++)swap(t.U[j][t.P[j][2*q]],t.U[j][t.P[j][2*q+1]]);}};
 auto reader=[&](int j,int y){Key t=k;t.R[j]=y;vector<int>f;for(int i=0;i<k.a;i++)f.push_back(t.R[i]);for(int x=0;(int)f.size()<k.f;x++)if(find(f.begin(),f.end(),x)==f.end())f.push_back(x);copy(f.begin(),f.end(),t.F.begin());return t;};
 if(kind==2){vector<pair<int,int>>v;for(int j=0;j<k.a;j++)for(int y=0;y<k.n;y++){bool used=false;for(int i=0;i<k.a;i++)if(k.R[i]==y)used=true;if(!used){Key t=reader(j,y);if(legal(t))v.emplace_back(j,y);}}if(v.empty()){mutationMoved=false;return k;}auto z=v[r.below(v.size())];return reader(z.first,z.second);}
 for(;;){Key t=k;if(kind==0){int j=r.below(k.a),q=r.below(k.m),x=r.below(k.n),y;do{y=r.below(k.n);}while(y==x);int ox=k.P[j][2*q],oy=k.P[j][2*q+1];if((x==ox&&y==oy)||(x==oy&&y==ox))continue;t.P[j][2*q]=x;t.P[j][2*q+1]=y;}else{int x=r.below(k.n),y;do{y=r.below(k.n);}while(y==x);swap(t.S[x],t.S[y]);}rebuild(t);if(legal(t))return t;}
}''' +s[end:]
s=s.replace('extern "C" void mutate773(', 'extern "C" int mutate773(')
s=s.replace('k=mutate(k,r,typ);}pack(k,out);}', 'Key next=mutate(k,r,typ);if(!mutationMoved){if(kind>=0){pack(k,out);return d;}d--;continue;}k=next;}pack(k,out);return dose;}')
p.write_text(s)
p=ROOT/'native773.py';s=p.read_text();s=s.replace('seed,dose,kind,out);return unkey(out,p)','seed,dose,kind,out);return unkey(out,p)')
s=s.replace('out=(I*size(p))();lib.mutate773(', 'out=(I*size(p))();done=lib.mutate773(')
s=s.replace('seed,dose,kind,out);return unkey(out,p)',"seed,dose,kind,out)\n if done!=dose:raise ValueError('IMMOBILE_READER_UNIT')\n return unkey(out,p)")
p.write_text(s)
r=read('REPAIRS.json');r.append(dict(kind='no_value',number=1,values_unchanged=True,description='Before any mutation measurement, bounded reader moves by enumerating the exact finite legal neighbors; a reader stratum with none is explicitly IMMOBILE. Disallow replacing a pair by the identical unordered pair. Random-key cohort and decoder values unchanged.'));save('REPAIRS.json',r)
clock('mutation_bound_checkpoint')
p=ROOT/'lazy773.cpp';s=p.read_text();s=s.replace('Key cand=mutate(t.k,t.r,typ);Decoder', 'Key cand=t.schedule==3?randomkey(t.k.n,t.k.a,t.k.m,t.k.f,t.r):mutate(t.k,t.r,typ);if(t.schedule==3)t.restarts++;Decoder');p.write_text(s)
