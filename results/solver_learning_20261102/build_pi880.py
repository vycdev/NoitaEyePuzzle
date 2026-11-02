from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'P.cpp').read_text().replace('#include <tuple>','#include <tuple>\n#include <memory>\n#include <map>')
s=s.replace('struct Solver {','''struct Context { vector<Mask> edge,wild; vector<vector<int>> acts; vector<vector<Mask>> obs; };
struct Cache { vector<Mask> f,v; shared_ptr<Context> ctx; };
struct Solver {
 vector<shared_ptr<Cache>> caches;
 vector<pair<int,shared_ptr<Cache>>> cachetrail;
 uint64_t forward_updates=0,backward_updates=0,skipped_updates=0;
 void undocache(size_t mark){while(cachetrail.size()>mark){auto x=cachetrail.back();cachetrail.pop_back();caches[x.first]=x.second;}}
''')
a=s.index(' bool paths(){');b=s.index('  // Reciprocal domains',a)
s=s[:a]+''' bool paths(){
  pathpasses++;if(!infer())return false;
  auto ctx=make_shared<Context>();ctx->edge.resize(A*N);ctx->wild.assign(N,0);
  auto &edge=ctx->edge;auto &wild=ctx->wild;
  for(int a=0;a<A;a++)for(int p=0;p<N;p++){edge[a*N+p]=image(a,p);if(!edge[a*N+p])return false;wild[p]|=edge[a*N+p];}
  auto advance=[&](Mask m,int a){
   m=(m>>1)|((m&1)<<(N-1));if(a==-2)return m;
   Mask special=pmask[0]|pmask[1],out=m&~special;m&=special;
   while(m){int p=first(m);m&=m-1;out|=a<0?wild[p]:edge[a*N+p];}return out;
  };
  auto back=[&](Mask m,int a){
   Mask out=0;if(a==-2)out=m;else{Mask special=pmask[0]|pmask[1];out=m&~special;m&=special;
   while(m){int q=first(m);m&=m-1;out|=a<0?wild[q]:edge[a*N+q];}}
   return ((out<<1)&allmask)|(out>>(N-1));
  };
  ctx->acts.resize(B);ctx->obs.resize(B);
  for(int b=0;b<B;b++){
   int len=cipher[b].size();auto &acts=ctx->acts[b];acts.assign(len,-2);for(int t=3;t<len;t++)acts[t]=inferred[b][t-3];
   auto &obs=ctx->obs[b];obs.assign(len,bankmask);for(int t=0;t<len;t++){
    int shift=0;bool known=inferred[b][t]>=0;for(int j=max(0,t-3);j<t;j++){known&=inferred[b][j]>=0;shift+=inferred[b][j]+1;}
    if(known)obs[t]=bit(bank[(inferred[b][t]+shift)%A]);
   }
  }
  if(caches.empty())caches.resize(B*N);
  map<Context*,vector<Mask>> changes;
  for(int b=0;b<B;b++){
   int len=cipher[b].size();auto &acts=ctx->acts[b];auto &obs=ctx->obs[b];
   vector<vector<int>> seen(N);for(int t=0;t<len;t++)seen[cipher[b][t]].push_back(t);
   for(int c=0;c<N;c++)if(!seen[c].empty()){
    int id=b*N+c;auto old=caches[id];auto cur=make_shared<Cache>();cur->ctx=ctx;
    cur->f=old?old->f:vector<Mask>(len);cur->v=old?old->v:vector<Mask>(len);
    auto &f=cur->f;auto &v=cur->v;vector<Mask> *dirty=nullptr;
    if(old){auto key=old->ctx.get();if(!changes.count(key)){
     vector<Mask> z(A+1,0);for(int a=0;a<A;a++)for(int p=0;p<N;p++)if(edge[a*N+p]!=key->edge[a*N+p])z[a]|=bit(p);
     for(int p=0;p<N;p++)if(wild[p]!=key->wild[p])z[A]|=bit(p);changes[key]=move(z);
    }dirty=&changes[key];}
    auto edgechanged=[&](int t,Mask pre,bool reverse){
     if(!old)return true;int a=acts[t],oa=old->ctx->acts[b][t];if(a!=oa)return true;if(a==-2)return false;
     Mask m=reverse?pre:((pre>>1)|((pre&1)<<(N-1)));return bool(m&(*dirty)[a<0?A:a]);
    };
    int init=find(deck.begin(),deck.end(),c)-deck.begin();Mask m=bit(init);size_t oi=0;
    for(int t=0;t<len;t++){
     if(t){Mask prev=f[t-1];if(!old||prev!=old->f[t-1]||edgechanged(t-1,prev,false)){m=advance(prev,acts[t-1]);forward_updates++;}else{m=old->f[t];skipped_updates++;}}
     bool observed=oi<seen[c].size()&&seen[c][oi]==t;
     // A changed observation can expand a cached filtered mask: regenerate incoming.
     if(observed&&old&&obs[t]!=old->ctx->obs[b][t])m=t?advance(f[t-1],acts[t-1]):bit(init);
     if(observed){m&=obs[t];oi++;}
     if(!m){conflicts++;return false;}f[t]=m;
    }
    v[len-1]=f[len-1];for(int t=len-2;t>=0;t--){
     if(!old||f[t]!=old->f[t]||v[t+1]!=old->v[t+1]||edgechanged(t,v[t+1],true)){v[t]=f[t]&back(v[t+1],acts[t]);backward_updates++;}else{v[t]=old->v[t];skipped_updates++;}
     if(!v[t]){conflicts++;return false;}
    }
    for(int t=0;t+1<len;t++)if(acts[t]>=0){
     int a=acts[t];Mask rotated=((v[t]>>1)|((v[t]&1)<<(N-1)));
     if(one(rotated)){int p=first(rotated);if(!cut(a,p,v[t+1]))return false;}
     if(one(v[t+1])){int q=first(v[t+1]);if(!cut(a,q,rotated))return false;}
    }
    cachetrail.push_back({id,old});caches[id]=cur;
   }
  }
'''+s[b:]
s=s.replace('size_t mark=trail.size(),eventmark=events.size(),dm=domtrail.size();','size_t mark=trail.size(),eventmark=events.size(),dm=domtrail.size(),cm=cachetrail.size();')
s=s.replace('undo(mark,eventmark);while(domtrail.size()>dm)','undo(mark,eventmark);undocache(cm);while(domtrail.size()>dm)')
s=s.replace('<<",\\"path_passes\\":"<<pathpasses','<<",\\"forward_updates\\":"<<forward_updates<<",\\"backward_updates\\":"<<backward_updates<<",\\"skipped_updates\\":"<<skipped_updates<<",\\"path_passes\\":"<<pathpasses')
(D/'PI.cpp').write_text(s)
