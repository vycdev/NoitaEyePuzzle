// Independent Noita card-puzzle consumer, written from SPEC1010 and the 1013 note.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
constexpr int NN=83, MM=9, LL=2048, PP=512;
int N,A,M,limitKeys,enumerateUnused,mode,maxBands; double cap;
vector<int> xs,ks; int fixedQ[NN], lens[MM], plen[MM], cribid[MM][LL];
vector<int> ct[MM],cr[MM];
int rd[NN],readerIndex[NN],xword,kword; uint8_t act[NN][NN];
vector<float> lm; size_t offsets[6],powers[6];
uint64_t nodes=0,evals=0,keys=0,started=0,finished=0; bool stopped=false,bandCut=false;
Clock::time_point began; int completedBand=-1,activeBand=-1;
struct State {uint8_t deck[MM][NN]; int16_t q[NN],inv[NN],pos[MM],text[MM][4];};
double elapsed(){return chrono::duration<double>(Clock::now()-began).count();}
bool timed(){if(elapsed()>=cap){stopped=true;return true;}return false;}
void makeActions(){
 vector<int> bank,rest,h(N,-1),hi(N),t(N);for(int i=0;i<A;i++)bank.push_back(2*i);
 for(int i=0;i<N;i++)if(find(bank.begin(),bank.end(),i)==bank.end())rest.push_back(i);
 for(int i=0;i<A;i++)h[rd[i]]=bank[(i+kword)%A];
 vector<int> remaining;for(int i=0;i<N;i++)if(find(h.begin(),h.end(),i)==h.end())remaining.push_back(i);
 int z=0;for(int i=0;i<N;i++)if(h[i]<0)h[i]=remaining[z++];for(int i=0;i<N;i++)hi[h[i]]=i;
 for(int a=0;a<A;a++){
  iota(t.begin(),t.end(),0);int b=(a+kword)%A;
  if(b){for(int i=0;i<A;i++)t[bank[i]]=bank[(i+b+xword)%A];for(int i=0;i<(int)rest.size();i++)t[rest[i]]=rest[(i+3*b+xword)%rest.size()];}
  for(int p=0;p<N;p++)act[a][p]=hi[t[(h[p]+1)%N]];
 }
}
double lp(const State&s,int body,int pos,int letter){
 if(lm.empty())return -log(double(A));
 int n=min(5,pos+1);size_t idx=0;for(int i=5-n;i<4;i++)idx=idx*A+s.text[body][i];idx=idx*A+letter;
 return lm[offsets[n]+idx];
}
void move(State&s,int j,int a){
 uint8_t tmp[NN];for(int p=0;p<N;p++)tmp[p]=s.deck[j][act[a][p]];copy(tmp,tmp+N,s.deck[j]);
 for(int i=0;i<3;i++)s.text[j][i]=s.text[j][i+1];s.text[j][3]=a;s.pos[j]++;
}
bool place(State&s,int glyph,int site){
 if(s.q[glyph]>=0)return s.q[glyph]==site;
 if(s.inv[site]>=0)return false;s.q[glyph]=site;s.inv[site]=glyph;return true;
}
bool initialize(State&s){
 fill(s.q,s.q+N,-1);fill(s.inv,s.inv+N,-1);fill(s.pos,s.pos+M,0);
 for(int j=0;j<M;j++)for(int i=0;i<N;i++)s.deck[j][i]=i;
 for(int g=0;g<N;g++)if(fixedQ[g]>=0&&!place(s,g,fixedQ[g]))return false;
 return true;
}
// Exact fixed-point propagation. No language evaluation is needed for a rejection.
bool propagate(State&s){
 bool changed=true;while(changed){changed=false;
  for(int j=M-1;j>=0;j--)while(s.pos[j]<lens[j]){
   int pos=s.pos[j],g=ct[j][pos],a=-1;
   if(pos<plen[j]){a=cr[j][pos];if(!place(s,g,s.deck[j][rd[a]]))return false;}
   else if(s.q[g]>=0){for(int b=0;b<A;b++)if(s.deck[j][rd[b]]==s.q[g]){a=b;break;}if(a<0)return false;}
   else break;
   move(s,j,a);changed=true;
  }
 }return true;
}
void emit(State&s){
 vector<int> unusedG,unusedS;for(int g=0;g<N;g++)if(s.q[g]<0)unusedG.push_back(g);
 for(int p=0;p<N;p++)if(s.inv[p]<0)unusedS.push_back(p);
 do{
  keys++;cout<<"{\"type\":\"witness\",\"keyword\":["<<xword<<','<<kword<<",0,0],\"q\":[";
  for(int g=0;g<N;g++){if(g)cout<<',';int v=s.q[g];if(v<0)v=unusedS[find(unusedG.begin(),unusedG.end(),g)-unusedG.begin()];cout<<v;}
  cout<<"],\"nodes\":"<<nodes<<",\"seconds\":"<<elapsed()<<"}\n"<<flush;
  if(limitKeys&&keys>=uint64_t(limitKeys)){stopped=true;return;}
 }while(enumerateUnused&&next_permutation(unusedS.begin(),unusedS.end()));
}
struct Candidate {int letter;double score;bool conflict;};
vector<Candidate> ordered(const State&s,int j){
 vector<Candidate> cand;int g=ct[j][s.pos[j]];
 for(int a=0;a<A;a++){
  int origin=s.deck[j][rd[a]];if(s.inv[origin]>=0)continue;
  State t=s;place(t,g,origin);double score=lp(t,j,t.pos[j],a);evals++;move(t,j,a);bool bad=false;
  while(t.pos[j]<lens[j]){
   int pos=t.pos[j],glyph=ct[j][pos],b=-1;
   if(pos<plen[j]){b=cr[j][pos];if(!place(t,glyph,t.deck[j][rd[b]])){bad=true;break;}}
   else if(t.q[glyph]>=0){for(int z=0;z<A;z++)if(t.deck[j][rd[z]]==t.q[glyph]){b=z;break;}if(b<0){bad=true;break;}}
   else break;
   score+=lp(t,j,pos,b);move(t,j,b);
  }
  cand.push_back({a,score,bad});
 }
 stable_sort(cand.begin(),cand.end(),[](const Candidate&a,const Candidate&b){if(a.conflict!=b.conflict)return !a.conflict;if(a.score!=b.score)return a.score>b.score;return a.letter<b.letter;});
 return cand;
}
void dfs(State&s,int remaining){
 if(stopped)return;nodes++;if((nodes&1023)==0&&timed())return;
 if(!propagate(s))return;
 int j=-1;for(int b=M-1;b>=0;b--)if(s.pos[b]<lens[b]&&(j<0||s.pos[b]>s.pos[j]))j=b;
 if(j<0){if(remaining==0)emit(s);return;}
 auto c=ordered(s,j);int g=ct[j][s.pos[j]];
 for(int rank=0;rank<(int)c.size()&&!stopped;rank++){
  int d=rank!=0;if(d>remaining){bandCut=true;continue;}
  State t=s;if(!place(t,g,t.deck[j][rd[c[rank].letter]]))continue;
  move(t,j,c[rank].letter);dfs(t,remaining-d);
 }
}
struct Failure{int body=-1,pos=-1;string reason;bitset<PP> support;};
// Proof support includes all earlier action dependencies, including bindings in other bodies.
bool traceRoot(State&s,Failure&f,bool prefixOnly){
 bitset<PP> context[MM],proof[NN];bool changed=true;
 while(changed){changed=false;for(int j=M-1;j>=0;j--)while(s.pos[j]<(prefixOnly?plen[j]:lens[j])){
  int p=s.pos[j],g=ct[j][p],a=-1,site=-1;auto dep=context[j];
  if(p<plen[j]){
   a=cr[j][p];site=s.deck[j][rd[a]];if(cribid[j][p]>=0)dep.set(cribid[j][p]);
   if((s.q[g]>=0&&s.q[g]!=site)||(s.inv[site]>=0&&s.inv[site]!=g)){
    f.body=j;f.pos=p;f.reason=s.q[g]>=0?"glyph_binding_conflict":"site_binding_conflict";
    f.support=dep|proof[g];if(s.inv[site]>=0)f.support|=proof[s.inv[site]];return false;
   }
   if(s.q[g]<0){place(s,g,site);proof[g]=dep;}
  }else if(s.q[g]>=0){
   dep|=proof[g];for(int z=0;z<A;z++)if(s.deck[j][rd[z]]==s.q[g]){a=z;break;}
   if(a<0){f={j,p,"outside_read_bank",dep};return false;}
  }else break;
  context[j]=dep;move(s,j,a);changed=true;
 }}return true;
}
void traceOutput(const State&s,const Failure&f,bool legal){
 cout<<"{\"type\":\"root\",\"keyword\":["<<xword<<','<<kword<<"],\"legal\":"<<(legal?"true":"false")<<",\"body\":"<<f.body<<",\"position\":"<<f.pos<<",\"reason\":\""<<f.reason<<"\",\"support\":[";
 bool comma=false;for(int i=0;i<PP;i++)if(f.support[i]){if(comma)cout<<',';cout<<i;comma=true;}cout<<"],\"cursors\":[";
 for(int j=0;j<M;j++){if(j)cout<<',';cout<<s.pos[j];}cout<<"]}\n";
}
int main(int argc,char**argv){
 began=Clock::now();if(!(cin>>N>>A>>M>>cap>>limitKeys>>enumerateUnused>>mode>>maxBands))return 2;
 if(N>NN||M>MM||A*2>N||N<2)return 3;
 int c;cin>>c;xs.resize(c);for(int&v:xs)cin>>v;cin>>c;ks.resize(c);for(int&v:ks)cin>>v;
 for(int g=0;g<N;g++)cin>>fixedQ[g];int nextid=0;
 for(int j=0;j<M;j++){
  cin>>lens[j]>>plen[j];if(lens[j]>=LL)return 4;ct[j].resize(lens[j]);cr[j].resize(plen[j]);
  for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;
  for(int p=0;p<lens[j];p++)cribid[j][p]=p<plen[j]?nextid++:-1;
 }
 if(nextid>PP&&mode)return 5;
 for(int i=0;i<N;i++)readerIndex[i]=-1;
 for(int a=0;a<A;a++){rd[a]=(N==83&&A==27)?3*a:N*a/A;readerIndex[rd[a]]=a;}
 powers[0]=1;size_t size=0;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=size;size+=powers[n];}
 if(argc>1&&string(argv[1])!="-"){ifstream f(argv[1],ios::binary);lm.resize(size);f.read((char*)lm.data(),size*sizeof(float));if(!f)return 6;}
 for(int x:xs){for(int k:ks){
  if(stopped||timed())break;xword=x;kword=k;makeActions();started++;State root{};if(!initialize(root)){finished++;continue;}
  if(mode){Failure fail;bool legal=traceRoot(root,fail,mode==2);traceOutput(root,fail,legal);finished++;continue;}
  if(!propagate(root)){finished++;continue;}
  for(int band=0;band<=maxBands&&!stopped;band++){
   bandCut=false;activeBand=band;State s=root;dfs(s,band);
   if(!stopped)completedBand=band;if(!bandCut)break;
  }
  if(!stopped)finished++;
 }if(stopped)break;}
 cout<<"{\"type\":\"summary\",\"status\":\""<<(stopped?(limitKeys&&keys>=uint64_t(limitKeys)?"KEY":"UNRESOLVED"):"COMPLETE")<<"\",\"keys\":"<<keys<<",\"nodes\":"<<nodes<<",\"language_evaluations\":"<<evals<<",\"keywords_started\":"<<started<<",\"keywords_finished\":"<<finished<<",\"completed_band\":"<<completedBand<<",\"active_band\":"<<activeBand<<",\"seconds\":"<<elapsed()<<"}\n";
}
