#include <algorithm>
#include <array>
#include <vector>
#include <iostream>
using namespace std;
int main(){
 vector<array<int,5>> legal;array<int,5>u={0,1,2,3,4};do{if(u[0]!=0&&u[0]!=2&&u[2]!=0&&u[2]!=2)legal.push_back(u);}while(next_permutation(u.begin(),u.end()));
 int ds[]={0,1,2,1,2},ws[]={3,3,3,1,2};long long fails[5]={},keys=0;double minimum[5]={1e100,1e100,1e100,1e100,1e100};bool witness=false;cout<<"{\"N\":5,\"A\":2,\"body_length\":8,\"legal_actions\":"<<legal.size()<<",\"first_failure\":";
 for(auto&S:legal)for(auto&U0:legal)for(auto&U1:legal){keys++;
  for(int c=0;c<5;c++){long long c2=0,c3=0;
   for(int word=0;word<256;word++){
    int x[8],ct[8],D[5]={0,1,2,3,4},next[5];for(int t=0;t<8;t++)x[t]=(word>>t)&1;
    for(int t=0;t<8;t++){int sh=0;for(int q=max(0,t-ws[c]);q<t;q++)sh+=x[q]+1;ct[t]=D[((x[t]+sh)%2)*2];auto&act=t<ds[c]?S:(x[t-ds[c]]?U1:U0);for(int p=0;p<5;p++)next[p]=D[act[p]];copy(next,next+5,D);}
    for(int t=0;t<6;t++)c2+=ct[t]==ct[t+2];for(int t=0;t<5;t++)c3+=ct[t]==ct[t+3];
   }
   double lhs=(2.*c2+c3)/256;minimum[c]=min(minimum[c],lhs);if(lhs<3.75-1e-12){fails[c]++;if(!witness){witness=true;auto arr=[](auto&v){cout<<'[';for(int j=0;j<5;j++){if(j)cout<<',';cout<<v[j];}cout<<']';};cout<<"{\"d\":"<<ds[c]<<",\"w\":"<<ws[c]<<",\"G2\":"<<c2/256.<<",\"G3\":"<<c3/256.<<",\"lhs\":"<<lhs<<",\"rhs\":3.75,\"S\":";arr(S);cout<<",\"U0\":";arr(U0);cout<<",\"U1\":";arr(U1);cout<<'}';}}
  }
 }
 if(!witness)cout<<"null";cout<<",\"keys\":"<<keys<<",\"cells\":[";for(int c=0;c<5;c++){if(c)cout<<',';cout<<"{\"d\":"<<ds[c]<<",\"w\":"<<ws[c]<<",\"failures\":"<<fails[c]<<",\"minimum_lhs\":"<<minimum[c]<<",\"rhs\":3.75}";}cout<<"]}\n";
}
