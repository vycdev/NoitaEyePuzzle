// Full arbitrary-initial-labeling search; separate from946's search machinery.
#include "naming951_independent.cpp"
#include <chrono>
#include <random>
#include <cstring>
using Clock951=std::chrono::steady_clock;
struct Free951 {
 int rule,A,domain,N,B;const int*ct;int len[9],off[9],w[6],q[83],occup[83],loc[9][83],pt[1027],bank[83];
 bool dom[83][83];uint64_t nodes=0,leaves=0,maxnodes;bool capped=false;double cap;Clock951::time_point start;
 int depth[9]={},bestw[6],bestq[83],bestpt[1027];bool stop;
 unsigned need(int a){if(rule==2)return 63;unsigned m=1u<<(a%6);if(rule==0||rule==5)m|=1u<<((a+1)%6);if(rule==4)m|=1;if(A!=27)return 63;return m;}
 bool augment(int c,int*match,bool*seen){for(int p=0;p<83;p++)if(dom[c][p]&&occup[p]<0&&!seen[p]){seen[p]=1;if(match[p]<0||augment(match[p],match,seen)){match[p]=c;return true;}}return false;}
 bool matching(bool finish=false){int match[83];fill(match,match+83,-1);for(int c=0;c<83;c++)if(q[c]<0){bool seen[83]={};if(!augment(c,match,seen))return false;}if(finish)for(int p=0;p<83;p++)if(match[p]>=0)q[match[p]]=p;return true;}
 bool tick(){nodes++;if(nodes>maxnodes||((nodes&255)==0&&std::chrono::duration<double>(Clock951::now()-start).count()>=cap)){capped=true;return false;}return true;}
 void event(int t,int b,unsigned bound){
  if(capped||(stop&&leaves)||!tick())return;
  while(t<136&&(b>=B||t>=len[b])){if(++b>=B){b=0;t++;}}
  if(t>=136){if(!matching())return;leaves++;copy(w,w+6,bestw);copy(q,q+83,bestq);copy(pt,pt+N,bestpt);if(stop){matching(true);copy(q,q+83,bestq);}return;}
  int c=ct[off[b]+t];
  auto use=[&](int site){int index=bank[loc[b][site]];if(index<0)return;int shift=0;for(int s=std::max(0,t-3);s<t;s++)shift+=pt[off[b]+s]+1;int a=positive(index-shift,A);pt[off[b]+t]=a;depth[b]=std::max(depth[b],t+1);
   int delayed=t<3?-1:pt[off[b]+t-3];unsigned req=delayed<0?0:need(delayed);
   std::function<void(unsigned)>act=[&](unsigned mask){if(capped||(stop&&leaves))return;unsigned missing=req&~mask;
    if(missing){int j=__builtin_ctz(missing);for(int x=0;x<domain;x++){w[j]=x;if(!tick())return;act(mask|(1u<<j));}w[j]=0;return;}
    int old[83],maps[30][83];copy(loc[b],loc[b]+83,old);if(delayed>=0)pairmap(A,rule,w,maps);
    for(int i=0;i<83;i++){int p=positive(old[i]-1,83);loc[b][i]=delayed<0?p:maps[delayed][p];}
    int nextb=b+1,nextt=t;if(nextb==B){nextb=0;nextt++;}event(nextt,nextb,mask);copy(old,old+83,loc[b]);
   };act(bound);
  };
  if(q[c]>=0){use(q[c]);return;}
  for(int site=0;site<83&&!capped&&!(stop&&leaves);site++)if(dom[c][site]&&occup[site]<0&&bank[loc[b][site]]>=0){q[c]=site;occup[site]=c;if(matching())use(site);if(!(stop&&leaves)){q[c]=-1;occup[site]=-1;}}
 }
};
extern "C" int warm951(int A,int B,const int*l,const int*ct){
 Free951 s;s.A=A;s.B=B;s.ct=ct;fill(s.bank,s.bank+83,-1);for(int a=0;a<A;a++)s.bank[83*a/A]=a;
 fill(s.q,s.q+83,-1);fill(s.occup,s.occup+83,-1);for(int c=0;c<83;c++)for(int p=0;p<83;p++)s.dom[c][p]=true;
 int off=0;for(int b=0;b<B;b++){for(int t=0;t<l[b];t++){if(t&&ct[off+t]==ct[off+t-1])return 0;if(t<4){int c=ct[off+t];for(int p=0;p<83;p++)s.dom[c][p]&=s.bank[positive(p-t,83)]>=0;}}off+=l[b];}return s.matching();
}
// status0 = exhaustive EMPTY;1 = witness LEGAL;2 = capped UNKNOWN. Enumeration uses stop=0.
extern "C" int free951(int rule,int A,int domain,int B,const int*l,const int*ct,const int*allowed,double cap,uint64_t maxnodes,int stop,int*outw,int*outq,int*outpt,uint64_t*stats,int*depth){
 Free951 s;s.rule=rule;s.A=A;s.domain=domain;s.B=B;s.ct=ct;s.N=0;s.cap=cap;s.maxnodes=maxnodes;s.start=Clock951::now();s.stop=stop;
 fill(s.w,s.w+6,0);fill(s.q,s.q+83,-1);fill(s.occup,s.occup+83,-1);fill(s.bank,s.bank+83,-1);for(int a=0;a<A;a++)s.bank[83*a/A]=a;
 for(int c=0;c<83;c++)for(int p=0;p<83;p++)s.dom[c][p]=!allowed||allowed[c*83+p];
 bool possible=true;for(int b=0;b<B;b++){s.off[b]=s.N;s.len[b]=l[b];s.N+=l[b];iota(s.loc[b],s.loc[b]+83,0);for(int t=0;t<l[b];t++){int c=ct[s.off[b]+t];if(t&&c==ct[s.off[b]+t-1])possible=false;if(t<4)for(int p=0;p<83;p++)s.dom[c][p]&=s.bank[positive(p-t,83)]>=0;}}
 fill(s.pt,s.pt+s.N,-1);if(possible&&s.matching())s.event(0,0,0);
 stats[0]=s.nodes;stats[1]=s.leaves;stats[2]=s.capped;copy(s.depth,s.depth+B,depth);
 if(s.leaves){copy(s.bestw,s.bestw+6,outw);copy(s.bestq,s.bestq+83,outq);copy(s.bestpt,s.bestpt+s.N,outpt);}return s.capped?2:s.leaves?1:0;
}
extern "C" int invariants951(int rule,int cases,uint64_t seed,uint64_t*out){
 std::mt19937_64 rng(seed);uint64_t chars=0,pairs=0,warm=0;
 for(int rep=0;rep<cases;rep++){
  int k[8],p[1027],c[1027],h[83];for(int j=0;j<6;j++)k[j]=rng()%27;k[6]=1;k[7]=0;iota(h,h+83,0);shuffle(h,h+83,rng);
  for(int j=0;j<1027;j++)p[j]=rng()%27;
  // Random shared prefixes, including full copies and distinct first letters.
  for(int b=1;b<9;b++){int share=rng()%31;copy(p,p+share,p+offsets[b]);}
  encrypt949(27,rule,p,k,c);for(int i=0;i<1027;i++)c[i]=h[c[i]];
  for(int b=0;b<9;b++)for(int t=1;t<lengths[b];t++)if(c[offsets[b]+t]==c[offsets[b]+t-1])return 10;
  if(!warm951(27,9,lengths,c))return 11;
  for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){int d=0,e=0,n=min(lengths[i],lengths[j]);while(d<n&&p[offsets[i]+d]==p[offsets[j]+d])d++;while(e<n&&c[offsets[i]+e]==c[offsets[j]+e])e++;if(d!=e)return 12;pairs++;}
  warm+=36;chars+=1027;
 }
 out[0]=cases;out[1]=chars;out[2]=pairs;out[3]=warm;return 0;
}
