// Naming-invariant return scores from conditioned public-prose puzzle plants.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 if(argc!=8)return 2;int A=stoi(argv[1]);bool cl=string(argv[2])=="CL";
 ifstream tab(argv[3],ios::binary),logs(argv[4],ios::binary),in(argv[5]);ofstream out(argv[6],ios::binary);
 int L[9]={98,102,117,101,136,123,118,119,113},O[9]={24,24,24,5,9,5,20,20,20};
 vector<uint8_t>D((istreambuf_iterator<char>(tab)),{}),P(D.size());for(size_t j=0;j<D.size()/83;j++)for(int s=0;s<83;s++)P[j*83+D[j*83+s]]=s;
 int nr,ns;in>>nr>>ns;vector<int>ids(nr);for(int&x:ids)in>>x;vector<int>pt(ns*1027);for(int&x:pt)in>>x;
 ofstream histout(argv[7]);
 for(int id:ids){
  int w[4]{},z=id;for(int j=cl?3:1;j>=0;j--){w[j]=z%A;z/=A;}
  const uint8_t*pull[30];for(int a=0;a<A;a++)pull[a]=&P[(cl?a*A+w[a%4]:(w[0]*A+w[1])*A+a)*83];
  double lp[65];logs.seekg((long long)id*65*8);logs.read((char*)lp,sizeof(lp));
  for(int k=0;k<ns;k++){
   int h[65]{},offset=k*1027;
   for(int b=0;b<9;b++){
    uint8_t deck[83],nxt[83];for(int s=0;s<83;s++)deck[s]=s;int last[83];fill(last,last+83,-1);
    for(int t=0;t<L[b];t++){
     int a=pt[offset++],y=deck[A<=27?3*a:83*a/A];
     if(t>=O[b]){if(last[y]>=0)h[min(64,t-last[y]-1)]++;last[y]=t;}
     for(int s=0;s<83;s++)nxt[s]=deck[pull[a][s]];copy(nxt,nxt+83,deck);
    }
   }
   double score=0;for(int g=0;g<65;g++)score+=h[g]*lp[g];out.write((char*)&score,8);
   if(k==0){histout<<id;for(int x:h)histout<<" "<<x;histout<<"\n";}
  }
 }
}
