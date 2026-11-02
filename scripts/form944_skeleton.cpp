// Language-free direct-deck validation of exact pair equations. One thread.
#include "form944_engine.cpp"
#include <random>
#include <iostream>
using Seq=array<int,64>;using Deck=array<int,83>;
static Seq encpair(const Seq&p,int A,const int*w,int m,int off,vector<Deck>&states){
 int initial[83],actions[30*83];expand923(w,m,off,initial,actions);Deck deck;copy(initial,initial+83,deck.begin());Seq out;
 for(int t=0;t<64;t++){states.push_back(deck);int s=0;for(int j=max(0,t-3);j<t;j++)s+=p[j]+1;out[t]=deck[reads[(p[t]+s)%A]];Deck next;for(int x=0;x<83;x++)next[x]=deck[t<3?(x+1)%83:actions[p[t-3]*83+x]];deck=next;}
 return out;
}
static void check(const Seq&a,const Seq&b,const Seq&c,const Seq&d,int A,const vector<Deck>&u,const vector<Deck>&v,int f,uint64_t&checks,uint64_t&eqdiff,uint64_t&diffeq){
 for(int t=0;t<64;t++){
  int x=a[t],y=b[t],delta=a[t]-b[t];for(int j=max(0,t-3);j<t;j++){x+=a[j]+1;y+=b[j]+1;delta+=a[j]-b[j];}x%=A;y%=A;
  int p=reads[x],q=reads[y],inv[83];for(int j=0;j<83;j++)inv[v[t][j]]=j;
  if((c[t]==d[t])!=(inv[u[t][p]]==q))abort();
  if(t<f+4&&(c[t]==d[t])!=(delta%A==0))abort();
  if(t<f&&a[t]!=b[t])abort(); if(t==f&&(c[t]==d[t]||a[t]==b[t]))abort();
  checks++;if(t>=f+4){eqdiff+=c[t]==d[t]&&a[t]!=b[t];diffeq+=c[t]!=d[t]&&a[t]==b[t];}
 }
}
int main(){mt19937_64 rng(944100000);for(int rule=0;rule<6;rule++){
 uint64_t checks=0,eqdiff=0,diffeq=0,persist=0,brute=0;int maxout=0;
 for(int A:{27,30}){init923(A,rule);for(int i=0;i<10000;i++){
  int w[6];for(int&x:w)x=rng()%A;int m=1+rng()%82,off=rng()%83;Seq a,b;int f=array<int,5>{2,5,9,20,24}[i%5];
  for(int t=0;t<64;t++){a[t]=rng()%A;b[t]=t<f?a[t]:rng()%A;}b[f]=(a[f]+1+rng()%(A-1))%A;
  if(i%2==0)for(int t=f+1;t<64;t++)b[t]=a[t];
  vector<Deck>u,v;auto c=encpair(a,A,w,m,off,u),d=encpair(b,A,w,m,off,v);check(a,b,c,d,A,u,v,f,checks,eqdiff,diffeq);
  int n=0;for(int t=f+4;t<64;t++)if(u[t]!=v[t])n++;maxout=max(maxout,n);persist+=i%2==0&&u[63]!=v[63];
 }}
 // Complete binary plaintext and binary six-keyword domains, full83 geometry.
 // All32 length5 texts under each of256 keys; every ordered pair checked.
 init923(27,rule);uint64_t masks[32]={};
 for(int code=0;code<64;code++)for(int m=1;m<=2;m++)for(int off=0;off<=1;off++){
  int w[6];for(int j=0;j<6;j++)w[j]=(code>>j)&1;Seq texts[32],ct[32];vector<Deck> states[32];
  for(int x=0;x<32;x++){for(int t=0;t<64;t++)texts[x][t]=t<5?(x>>t)&1:0;ct[x]=encpair(texts[x],27,w,m,off,states[x]);}
  for(int x=0;x<32;x++)for(int y=0;y<32;y++){
   int f=0;while(f<5&&texts[x][f]==texts[y][f])f++;int mask=0;
   for(int t=0;t<5;t++){int p=0,q=0;for(int j=max(0,t-3);j<=t;j++){p+=texts[x][j]+(j<t);q+=texts[y][j]+(j<t);}int site=reads[p%27],other=reads[q%27];bool exact=states[x][t][site]==states[y][t][other];if(exact!=(ct[x][t]==ct[y][t]))abort();if(t<f+4&&exact!=((p-q)%27==0))abort();mask|=exact<<t;}
   masks[mask]++;brute++;
  }
 }
 cout<<"{\"rule_index\":"<<rule<<",\"random_key_pairs\":20000,\"position_checks\":"<<checks<<",\"equal_cipher_unequal_plain_after_delay\":"<<eqdiff<<",\"unequal_cipher_equal_plain_after_delay\":"<<diffeq<<",\"single_edit_still_unsynced_at63\":"<<persist<<",\"max_unsynced_positions\":"<<maxout<<",\"complete_binary_keys\":256,\"complete_binary_text_pairs\":"<<brute<<",\"mask_counts\":[";for(int j=0;j<32;j++)cout<<(j?",":"")<<masks[j];cout<<"]}"<<endl;
 }}
