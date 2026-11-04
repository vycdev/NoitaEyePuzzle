// Sound necessary-condition probes. Abandoning a probe returns MAYBE, never NO.
#ifndef PRUNE_R
#define PRUNE_R 0
#endif
#ifndef PRUNE_J
#define PRUNE_J 0
#endif
uint64_t rchecks=0,rprunes=0,jchecks=0,jprunes=0,jstates=0,junknown=0,jreuses=0,jstored=0;
int upto(int b){return min((int)ct[b].size(),max((int)crib[b].size(),b<2?relation_t+1:0));}
// R: force literal readers in a temporary partial naming, decoding already bound
// free readers. This is unit propagation, not a guessed free letter. The original
// path state is untouched; any completion must extend every temporary binding.
bool reader_bound(const State&root){
 rchecks++;State s=root;bool changed=true;
 while(changed){changed=false;
  for(int b=0;b<B;b++)while(s.t[b]<upto(b)){
   int t=s.t[b],y=ct[b][t],a=t<(int)crib[b].size()?crib[b][t]:-1;
   if(a<0){if(s.q[y]<0)break;int p=0;while(p<N&&s.d[b][p]!=s.q[y])p++;if(p==N||readletter[p]<0){rprunes++;return false;}a=readletter[p];}
   if(!bind(s,y,int(s.d[b][readsite[a]]))){rprunes++;return false;}
   advance(s,b,a);if(!relations(s)){rprunes++;return false;}changed=true;
  }
 }
 // Frontier reader domains also enforce a fork or transported return as soon as
 // the opposite path is decoded there, before this card is bound in the DFS.
 for(int b=0;b<B;b++)if(s.t[b]<upto(b)){
  int t=s.t[b],y=ct[b][t];bool any=false;
  for(int a=0;a<A&&!any;a++){
   if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)continue;
   int p=s.d[b][readsite[a]];if(s.q[y]>=0?s.q[y]!=p:s.iq[p]>=0)continue;
   bool ok=true;
   for(int c=0;c<B&&ok;c++)if(c!=b&&s.t[c]>t){int f=fork_at[b][c];if(t<f&&a!=s.text[c][t])ok=false;if(t==f&&a==s.text[c][t])ok=false;}
   if(ok&&b<2&&t==relation_t&&s.t[1-b]>t){
    int d[NN];iota(d,d+N,0);for(int u=0;u<t;u++){int aa=s.text[1-b][u];auto P=pull[aa][w[aa%4]];int next[NN];for(int v=0;v<N;v++)next[v]=fault==3?P[d[v]]:d[P[v]];copy(next,next+N,d);}
    bool eq=p==d[readsite[s.text[1-b][t]]];if(fault==2)eq=a==s.text[1-b][t];ok=eq==(ct[b][t]==ct[1-b][t]);
   }
   any=ok;
  }
  if(!any){rprunes++;return false;}
 }
 return true;
}
#include <bitset>
// J is the 1008 exact joint free-class crib forest, conditioned on the current
// naming. All unspecified coordinates range over the full alphabet; errors=0.
// Its failure is a necessary refutation; success is only MAYBE for the suffix.
struct JCore {bitset<NN> used;int16_t values[NN];};
vector<JCore> jcache;const State*jroot;bitset<NN> jtrace;
int jsteps;bool jgaveup;
void consult(const State&s,int y,int p){
 if(jroot->q[y]>=0)jtrace.set(y);
 if(jroot->iq[p]>=0)jtrace.set(jroot->iq[p]);
}
bool forest(State s,int b){
 jstates++;if(++jsteps>4096){jgaveup=true;return true;}
 if(s.t[b]>=upto(b)){if(++b==B)return true;return forest(s,b);}
 int t=s.t[b],y=ct[b][t];
 for(int a=0;a<A;a++){
  if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)continue;
  int p=s.d[b][readsite[a]];consult(s,y,p);
  State c=s;if(!bind(c,y,p))continue;advance(c,b,a);
  if(PRUNE_R&&!relations(c))continue;
  if(forest(c,b))return true;
 }
 return false;
}
bool joint_bound(const State&root){
 jchecks++;
 for(const auto&c:jcache){bool match=true;for(int y=0;y<N&&match;y++)if(c.used[y]&&root.q[y]!=c.values[y])match=false;if(match){jreuses++;jprunes++;return false;}}
 // Reset decks to the current exact body frontiers; shared naming persists
 // across the forest. The scopes include process input and exact keyword;
 // keyword() clears the cache before installing each action table.
 jroot=&root;jtrace.reset();
 // The already-decoded paths depend on these root assignments too.
 for(int b=0;b<B;b++)for(int t=0;t<root.t[b];t++)jtrace.set(ct[b][t]);
 jsteps=0;jgaveup=false;
 bool maybe=forest(root,0);if(jgaveup)junknown++;
 if(!maybe){JCore c{};c.used=jtrace;for(int y=0;y<N;y++)c.values[y]=root.q[y];if(jcache.size()<256){jcache.push_back(c);jstored++;}jprunes++;return false;}
 return true;
}
