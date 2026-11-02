#include <algorithm>
using namespace std;
extern "C" int verify901(const int* plain,const int* cipher,int n,const int*deck,const int*read,const int*actions,const int*S,int A,int guard,int spare){
 int locations[83],inverses[31][83],reader[83],history[200],last=-1;
 fill(reader,reader+83,-1);for(int a=0;a<A;a++)reader[read[a]]=a;
 for(int p=0;p<83;p++)locations[deck[p]]=p;
 for(int a=0;a<=A;a++){const int* pull=a==A?S:actions+83*a;for(int p=0;p<83;p++)inverses[a][pull[p]]=p;}
 for(int t=0;t<n;t++){
  if(t&&cipher[t]==last)return -1;
  int site=locations[cipher[t]],sh=0;
  if(guard&&last>=0&&reader[locations[last]]>=0&&site==spare)site=locations[last];
  if(reader[site]<0)return -2;
  for(int j=max(0,t-3);j<t;j++)sh+=history[j]+1;
  int a=(reader[site]-sh)%A;if(a<0)a+=A;history[t]=a;
  if(a!=plain[t])return t+1;
  int committed=t<3?A:history[t-3];for(int c=0;c<83;c++)locations[c]=inverses[committed][locations[c]];
  last=cipher[t];
 }
 return 0;
}
