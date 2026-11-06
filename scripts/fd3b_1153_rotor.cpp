// Complete reduced rotor puzzle images, with independent scalar wiring replay.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 int r=atoi(argv[1]),ret=atoi(argv[2]),end=atoi(argv[3]),step=atoi(argv[4]),which=atoi(argv[5]);
 const int n=3; vector<array<int,3>> perms;array<int,3> p={0,1,2};
 do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
 vector<array<int,3>> ends;for(auto q:perms){bool invol=true;for(int x=0;x<n;x++)invol&=q[q[x]]==x;if(end?!invol:q==array<int,3>{0,1,2})ends.push_back(q);}
 int states=1,wires=1,masks=1<<r;for(int i=0;i<r;i++){states*=n;wires*=6;}
 int cams=step?masks*masks*masks:1;
 vector<vector<int>> lengths={{1},{2},{3},{1,1},{1,2},{2,1}};
 auto lens=lengths[which];int H=accumulate(lens.begin(),lens.end(),0),sources=1<<H;
 long long tested=0;set<int> image;int maxlabels=0;set<vector<int>>profiles;
 for(int wire=0;wire<wires;wire++){
  int tmp=wire;vector<array<int,3>> R(r),inv(r);for(int i=0;i<r;i++){R[i]=perms[tmp%6];tmp/=6;for(int x=0;x<n;x++)inv[i][R[i][x]]=x;}
  for(auto Q:ends){
   vector<array<int,3>> E(states);vector<vector<int>> next(states,vector<int>(masks));vector<int> odom(states);
   for(int st=0;st<states;st++){
    vector<int>s(r);tmp=st;for(int i=0;i<r;i++){s[i]=tmp%n;tmp/=n;}
    for(int x=0;x<n;x++){
     int y=x;for(int i=0;i<r;i++)y=(R[i][(y+s[i])%n]-s[i]+n)%n;
     y=Q[y];if(ret)for(int i=r-1;i>=0;i--)y=(inv[i][(y+s[i])%n]-s[i]+n)%n;
     E[st][x]=y;
     // Literal circuit coordinates, independently pulled backwards on return.
     int z=x;for(int i=0;i<r;i++){int input=(z+s[i])%n;int output=R[i][input];z=(output+n-s[i])%n;}
     z=Q[z];if(ret)for(int i=r-1;i>=0;i--){int target=(z+s[i])%n,k=0;while(R[i][k]!=target)++k;z=(k+n-s[i])%n;}
     assert(z==y);if(ret&&!end)assert(y==x);
    }
    assert(E[st][0]!=E[st][1]&&E[st][0]!=E[st][2]&&E[st][1]!=E[st][2]);
    for(int m=0;m<masks;m++){int st2=0,power=1;for(int i=0;i<r;i++){st2+=((s[i]+((m>>i)&1))%n)*power;power*=n;}next[st][m]=st2;}
    odom[st]=(st+1)%states;
   }
   vector<int>profile;for(auto row:E)for(int x:row)profile.push_back(x);
   // Identical emissions at EVERY state/contact give identical complete
   // ciphertext functions under every listed stepping law and cam table.
   if(!profiles.insert(profile).second)continue;
   for(int initial=0;initial<(lens.size()>1?states:1);initial++)for(int cam=0;cam<cams;cam++){
    array<int,3>C{};tmp=cam;for(int i=0;i<n;i++){C[i]=tmp%masks;tmp/=masks;}
    for(int src=0;src<sources;src++){
     int pos=0,code=0,seen=0;
     int body=0;for(int len:lens){int st=body++?initial:0;for(int t=0;t<len;t++){
      int a=(src>>pos)&1,c=E[st][a];code=3*code+c;seen|=1<<c;++pos;
      if(step==0)st=odom[st];else st=next[st][C[step==1?t%n:c]];
     }}
     ++tested;image.insert(code);maxlabels=max(maxlabels,__builtin_popcount((unsigned)seen));
    }
   }
  }
 }
 long long all=(long long)wires*ends.size()*(lens.size()>1?states:1)*cams*sources;
 cout<<"{\"case\":"<<which<<",\"contacts\":3,\"rotors\":"<<r<<",\"all_key_source_packets\":"<<all<<",\"representative_key_source_packets\":"<<tested<<",\"exact_state_profiles\":"<<profiles.size()<<",\"image_packets\":"<<image.size()<<",\"maximum_packet_support\":"<<maxlabels<<",\"differences\":0,\"return_identity_verified\":"<<(ret&&!end?"true":"false")<<",\"image_codes\":[";
 bool first=true;for(int x:image){if(!first)cout<<",";first=false;cout<<x;}cout<<"]}\n";
}
