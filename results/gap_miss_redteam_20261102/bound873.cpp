#include <algorithm>
#include <vector>
#include <numeric>
#include <random>
#include <cmath>
using namespace std;
// Independently counted literal iid packets, no detector or analytic kernel.
extern "C" void iid873(int n,int A,int depth,const int* bank,const int* pulls,const int* lens,int nb,int packets,unsigned long long seed,double* result){
 mt19937_64 rng(seed);double sum=0,sq=0,minw=1e9;int total=0;
 for(int p=0;p<packets;p++){
 int W=0;
 for(int body=0;body<nb;body++){
 vector<int>deck(n),next(n),q(depth,-1),out; iota(deck.begin(),deck.end(),0);
 for(int t=0;t<lens[body];t++){
 int a=rng()%A,shift=0;for(int x:q)if(x>=0)shift+=x+1;
 int face=deck[bank[(a+shift)%A]];out.push_back(face);
 if(t>=2&&out[t-2]==face)W+=2;if(t>=3&&out[t-3]==face)W++;
 int old=q[0];for(int x=0;x<n;x++)next[x]=deck[old<0?(x+1)%n:pulls[old*n+x]];
 deck.swap(next);q.erase(q.begin());q.push_back(a);
 }
 }sum+=W;sq+=W*W;minw=min(minw,double(W));total++;
 }result[0]=sum/total;result[1]=sqrt(max(0.,(sq-sum*sum/total)/(total-1)/total));result[2]=minw;
}
// Every letter word, retaining integer arithmetic in the total, for tiny keys.
extern "C" long long exhaustive873(int n,int A,int depth,const int*bank,const int*pulls,int length){
 long long words=1;for(int t=0;t<length;t++)words*=A;long long sum=0;
 for(long long code=0;code<words;code++){
 long long word=code;vector<int>deck(n),next(n),q(depth,-1),out;iota(deck.begin(),deck.end(),0);
 for(int t=0;t<length;t++){
 int a=word%A;word/=A;int shift=0;for(int x:q)if(x>=0)shift+=x+1;
 int c=deck[bank[(a+shift)%A]];out.push_back(c);if(t>=2&&c==out[t-2])sum+=2;if(t>=3&&c==out[t-3])sum++;
 int old=q[0];for(int x=0;x<n;x++)next[x]=deck[old<0?(x+1)%n:pulls[old*n+x]];deck.swap(next);q.erase(q.begin());q.push_back(a);
 }
 }return sum;
}
// Direct source-path overlaps and literal card returns, independently of Python.
extern "C" void transport873(int n,int A,int depth,const int*bank,const int*pulls,const int*text,const int*lens,int nb,double*res){
 int offset=0,G2=0,G3=0,H2=0,H3=0,checks=0,bad=0;
 vector<int>inB(n);for(int a=0;a<A;a++)inB[bank[a]]=1;
 for(int body=0;body<nb;body++){
 int len=lens[body];vector<int>deck(n),next(n),queue(depth,-1),out,sites,actions(len*n);iota(deck.begin(),deck.end(),0);
 for(int t=0;t<len;t++){
 int a=text[offset+t],shift=0;for(int x:queue)if(x>=0)shift+=x+1;int site=bank[(a+shift)%A];sites.push_back(site);out.push_back(deck[site]);
 int old=queue[0];for(int x=0;x<n;x++){int U=old<0?(x+1)%n:pulls[old*n+x];actions[t*n+x]=U;next[x]=deck[U];}deck.swap(next);queue.erase(queue.begin());queue.push_back(a);
 }
 for(int g=2;g<=3;g++)for(int t=0;t+g<len;t++){
 int equal=out[t]==out[t+g],site=sites[t+g];for(int u=t+g-1;u>=t;u--)site=actions[u*n+site];bad+=equal!=(site==sites[t]);checks++;
 int h=0;for(int a=0;a<A;a++){int p=bank[a];for(int u=t+g-1;u>=t;u--)p=actions[u*n+p];h+=inB[p];}
 if(g==2){G2+=equal;H2+=h;}else{G3+=equal;H3+=h;}
 }offset+=len;
 }res[0]=G2;res[1]=G3;res[2]=double(H2)/(A*A);res[3]=double(H3)/(A*A);res[4]=checks;res[5]=bad;
}
