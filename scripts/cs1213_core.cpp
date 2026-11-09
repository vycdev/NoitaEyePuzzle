// CHARTSPLIT necessary filters only; no puzzle plaintext/key search.
#define M106_LIBRARY
#include "cs1213_corelib.h"
#include <map>
struct Split:Clock{
 array<array<int,83>,400> invrank{};array<array<int,83>,9> invchart{};
 void inverses(){for(int h=0;h<400;h++)for(int x=0;x<83;x++)invrank[h][ranks[h][x]]=x;for(int b=0;b<9;b++)for(int x=0;x<83;x++)invchart[b][charts[b][x]]=x;}
 array<array<array<Bits,24>,24>,9> eq{};array<array<array<bool,24>,24>,9> eqseen{};int eqp=-1,eqk=-1;
 Bits sameSite(int b,int j,int k){if(!eqseen[b][j][k]){Bits m=0;for(int x=0;x<83;x++)if(invrank[j+key.P*key.k][invchart[b][x]]==invrank[k+key.P*key.k][invchart[b][x]])m|=Bits(1)<<x;eq[b][j][k]=m;eqseen[b][j][k]=true;}return eq[b][j][k];}
 int mode=0,changes=-1,stop=1027;long count=0;int deadAt=0;
 array<array<vector<int>,83>,9> preq,postq;
 void prepare(){
  int z=0;for(int b=0;b<(int)ct.size();b++)for(int t=0;t<(int)ct[b].size();t++){
   ++z;if(t<24||z>stop)continue;
   auto &v=t<49?preq[b][ct[b][t]]:postq[b][ct[b][t]];
   int j=mod(t<49?t:t-align[b],key.P);
   if(t>=49&&changes>=0)v.push_back(j);else if(find(v.begin(),v.end(),j)==v.end())v.push_back(j);
  }
 }
 Bits projected(int b,int g,int v,int o,Bits m){
  for(int j:preq[b][g]){m&=qmask(mod(j+steps[v],key.P));if(!m)return 0;}
  if(mode==128)return m;
  auto &ps=postq[b][g];if(ps.empty())return m;
  if(changes>=0){
   if(changes==99){for(int j:ps){Bits any=0;for(int w=0;w<C;w++)any|=qpost(b,mod(j+o+steps[w],key.P));m&=any;if(!m)return 0;}return m;}
   array<array<Bits,7>,5> dp{},nd{};dp[0][v]=m;
   for(int j:ps){nd={};for(int c=0;c<=changes;c++){Bits from=0;if(c)for(int w=0;w<C;w++)from|=dp[c-1][w];for(int w=0;w<C;w++)nd[c][w]=(dp[c][w]|from)&qpost(b,mod(j+o+steps[w],key.P));}dp=nd;}
   Bits any=0;for(int c=0;c<=changes;c++)for(int w=0;w<C;w++)any|=dp[c][w];return any;
  }
  if(mode==32768||mode==65536){
   // Existential one-extra-site projection for each glyph. Every true body
   // witness has the same extra site for all glyphs, hence is retained.
   for(int jj=0;jj<(int)ps.size();jj++)for(int kk=jj+1;kk<(int)ps.size();kk++){int j=mod(ps[jj]+o+steps[v],key.P),k=mod(ps[kk]+o+steps[v],key.P);m&=qpost(b,j)|qpost(b,k)|sameSite(b,j,k);if(!m)return 0;}return m;
  }
  for(int j:ps){int sh=(mode==1024?0:steps[v]);m&=qpost(b,mod(j+o+sh,key.P));if(!m)return 0;}return m;
 }
 bool filter(){
  if(eqp!=key.P||eqk!=key.k){for(auto&a:eqseen)for(auto&b:a)b.fill(false);eqp=key.P;eqk=key.k;}
  Bits site=0;for(int a=0;a<27;a++)site|=Bits(1)<<sites[a];for(int ch=0;ch<12;ch++)chunks[ch]=(unsigned)(site>>(7*ch))&127;
  quickSeen.fill(false);for(auto&v:quickPostSeen)v.fill(false);
  Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;
  array<vector<Option>,9>opts;vector<int>order;for(int b=0;b<(int)ct.size();b++)if(ct[b].size()>24)order.push_back(b);
  stable_sort(order.begin(),order.end(),[&](int a,int b){return offsets[a].size()<offsets[b].size()||(offsets[a].size()==offsets[b].size()&&ct[a].size()>ct[b].size());});
  for(int b:order){
   vector<int>oo=(mode==256||mode==512||mode==1024)?allShifts():supplied?vector<int>{held.o[b]}:offsets[b];
   vector<int>gs;for(int g=0;g<83;g++)if(!preq[b][g].empty()||!postq[b][g].empty())gs.push_back(g);
   stable_sort(gs.begin(),gs.end(),[&](int a,int c){return preq[b][a].size()+postq[b][a].size()>preq[b][c].size()+postq[b][c].size();});
   for(int v=0;v<C;v++)for(int o:oo){
    if(mode==1024&&v==0&&find(offsets[b].begin(),offsets[b].end(),o)==offsets[b].end())continue;
    Option op{v,o,d};bool ok=true;Dom pd;pd.fill(ALL83);
    for(int g:gs){Bits m;
     if(mode==2048){m=op.d[g];for(int j:preq[b][g])m&=qmask(mod(j+steps[v],key.P));Bits pm=ALL83;for(int j:postq[b][g])pm&=qmask(mod(j+o+steps[v],key.P));pd[g]=pm;if(!pm){ok=false;break;}}
     else m=projected(b,g,v,o,op.d[g]);
     if(!m){ok=false;break;}op.d[g]=m;
    }
    array<int,83>qm;if(ok&&mode==2048&&!match(pd,qm))ok=false;
    if(ok)opts[b].push_back(std::move(op));
   }
   if(opts[b].empty())return false;
   Dom any;any.fill(0);for(auto&o:opts[b])for(int g=0;g<83;g++)any[g]|=o.d[g];for(int g=0;g<83;g++){d[g]&=any[g];if(!d[g])return false;}
  }
  for(int pass=0;pass<8;pass++){
   bool changed=false;array<unsigned,9>poss{};for(int b:order)for(auto&o:opts[b])poss[b]|=1u<<o.v;
   for(int b:order)for(int j:order)if(b!=j&&ct[b].size()>=24&&ct[j].size()>=24&&equal(ct[b].begin(),ct[b].begin()+24,ct[j].begin()))poss[b]&=poss[j];
   for(int b:order){auto&os=opts[b];auto end=remove_if(os.begin(),os.end(),[&](const Option&o){if(!(poss[b]>>o.v&1))return true;for(int g=0;g<83;g++)if(!(d[g]&o.d[g]))return true;return false;});changed|=end!=os.end();os.erase(end,os.end());if(os.empty())return false;Dom any;any.fill(0);for(auto&o:os)for(int g=0;g<83;g++)any[g]|=o.d[g];for(int g=0;g<83;g++){Bits m=d[g]&any[g];if(!m)return false;changed|=m!=d[g];d[g]=m;}}
   if(!changed)break;
  }
  array<int,83>qm;return match(d,qm);
 }
};
void load(istream&in,Split&en){double sec;int fd;in>>sec>>fd;readclock(in,en);en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);en.ct=readrows(in);en.crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)en.heldtau=readvec(in);en.deadline=chrono::steady_clock::now()+chrono::milliseconds((long)(sec*1000));}
void solve(istream&in,ostream&out,int mode,int maxTuple,int horizon){Split en;en.mode=mode;en.changes=mode==4096?1:mode==8192?2:mode==16384?4:mode==32?99:-1;en.stop=horizon;load(in,en);en.init();en.inverses();en.initFrozen();auto start=chrono::steady_clock::now();long n=0,surv=0;bool cap=false;int pp=-1;vector<int>first;
 try{for(int P:(en.supplied?vector<int>{en.held.P}:en.periods))for(int k:(en.supplied?vector<int>{en.held.k}:en.ks))for(int u:(en.supplied?vector<int>{en.held.u}:en.us))for(int e:(en.supplied?vector<int>{en.held.e}:en.es))for(int c:(en.supplied?vector<int>{en.held.c}:en.cs)){
  if(maxTuple&&n>=maxTuple)throw runtime_error("LIMIT");if((n&63)==0)en.check();n++;en.key.P=P;en.key.k=k;en.key.u=u;en.key.e=e;en.key.c=c;en.resetmaps();if(P!=pp){for(auto&a:en.preq)for(auto&v:a)v.clear();for(auto&a:en.postq)for(auto&v:a)v.clear();en.prepare();pp=P;}
  if(en.filter()){surv++;if(first.empty())first={P,k,u,e,c};}
 }}catch(runtime_error&){cap=true;}
 out.precision(15);out<<"{\"mode\":"<<mode<<",\"status\":\""<<(cap?"CAPPED":surv?"SURVIVES":"REJECTS_ALL")<<"\",\"tuples_tested\":"<<n<<",\"surviving_tuples\":"<<surv<<",\"horizon\":"<<horizon<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"first_surviving_AF\":";arrayjson(out,first);out<<"}\n";
}
int main(int argc,char**argv){if(argc<4)return 2;ifstream in(argv[1]);ofstream out(argv[2]);int mode=atoi(argv[3]);int mx=argc>4?atoi(argv[4]):0,hor=argc>5?atoi(argv[5]):1027;if(mode==-1){int n;in>>n;for(int i=0;i<n;i++){int m;in>>m;solve(in,out,m,1,hor);}}else solve(in,out,mode,mx,hor);}
