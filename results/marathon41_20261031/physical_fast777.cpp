#include <vector>
#include <algorithm>
extern "C" int physical_fast777(int N,int A,int d,int kind,const int*deck,const int*read,const int*actions,int n,const int*plain,const int*cipher){
 if(N<1||A<1||A>N||d<0)return -1;
 std::vector<int>loc(N,-1),at(N),inv((A+1)*N,-1),queue(d,-1),sites(A);
 for(int s=0;s<N;s++){if(deck[s]<0||deck[s]>=N||loc[deck[s]]!=-1)return -2;loc[deck[s]]=s;at[s]=deck[s];}
 for(int a=0;a<=A;a++)for(int s=0;s<N;s++){int v=actions[a*N+s];if(v<0||v>=N||inv[a*N+v]!=-1)return -3;inv[a*N+v]=s;}
 for(int t=0;t<n;t++){
  int shift=0;for(int a:queue)if(a>=0)shift+=a+1;
  for(int a=0;a<A;a++){sites[a]=kind==1?2*((a+shift)%41):read[kind==2?(a+shift)%A:a];if(sites[a]<0||sites[a]>=N)return -4;}
  for(int a=0;a<A;a++)for(int b=0;b<a;b++)if(sites[a]==sites[b])return -5;
  int p=plain[t],c=cipher[t];if(p<0||p>=A||c<0||c>=N)return -6;
  int emitted=at[sites[p]],decoded=-1;
  for(int a=0;a<A;a++)if(sites[a]==loc[c]){if(decoded!=-1)return -7;decoded=a;}
  if(emitted!=c||decoded!=p)return -(100+t);
  if(t&&cipher[t]==cipher[t-1])return -8;
  int old=d?queue[0]:p;int action=old<0?A:old;
  for(int label=0;label<N;label++)loc[label]=inv[action*N+loc[label]];
  for(int label=0;label<N;label++)at[loc[label]]=label;
  if(d){std::rotate(queue.begin(),queue.begin()+1,queue.end());queue.back()=p;}
 }
 return n;
}
