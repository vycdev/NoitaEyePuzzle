// Serial exact inverse census for finite Noita puzzle charts.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
#include <array>
int mod(int x,int n){x%=n;return x<0?x+n:x;}
int main(int argc,char**argv){
 if(argc!=4&&argc!=7)return 2;
 int M=std::stoi(argv[1]),N=std::stoi(argv[2]),A=std::stoi(argv[3]),B;std::cin>>B;
 std::vector<std::vector<int>>ct(B);int total=0;
 for(auto&r:ct){int n;std::cin>>n;r.resize(n);total+=n;for(int&x:r){std::cin>>x;if(x<0||x>=N)return 3;}}
 int U=M==1?N:N-1,V=U;std::vector<int>w(N-1),iw(N-1);std::iota(w.begin(),w.end(),0);
 std::stable_sort(w.begin(),w.end(),[](int a,int b){return a%3<b%3;});for(int i=0;i<N-1;i++)iw[w[i]]=i;
 std::vector<std::array<int,3>>keys;std::vector<int>selected;unsigned long long visits=0,events=0;std::vector<unsigned long long>depths(total+1);
 auto start=std::chrono::steady_clock::now();
 for(int u=0;u<U;u++)for(int v=0;v<V;v++)for(int q=0;q<N;q++){
  if(argc==7&&(u!=std::stoi(argv[4])||v!=std::stoi(argv[5])||q!=std::stoi(argv[6])))continue;
  visits++;bool ok=true;int depth=0;std::vector<int>pt;pt.reserve(total);
  for(auto&r:ct){int p=q,t=0;
   for(int y:r){events++;if(y==p){ok=false;break;}int a;
    if(M==1){int o=(u*t+v*(t/7))%N,hole=mod(p-o,N),z=mod(y-o,N);a=z-(z>hole);}
    else{int rank=y-(y>p);if(M==2){int cut=N/2;if(rank>=cut)rank=N-1+cut-1-rank;}
     if(M==3)rank=iw[rank];int block=M==2?11:M==3?3:7;a=mod(rank-u*t-v*(t/block),N-1);}
    if(a>=A){ok=false;break;}pt.push_back(a);depth++;p=y;t++;
   }if(!ok)break;
  }depths[depth]++;if(ok){keys.push_back({u,v,q});if(selected.empty())selected=pt;}
 }
 std::cout<<"{\"status\":\"COMPLETE\",\"visits\":"<<visits<<",\"events\":"<<events<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"keys\":[";
 for(size_t i=0;i<keys.size();i++){if(i)std::cout<<",";std::cout<<"["<<keys[i][0]<<","<<keys[i][1]<<","<<keys[i][2]<<"]";}
 std::cout<<"],\"plaintext\":[";int off=0;for(size_t i=0;i<ct.size();i++){if(i)std::cout<<",";std::cout<<"[";if(!selected.empty())for(size_t j=0;j<ct[i].size();j++){if(j)std::cout<<",";std::cout<<selected[off++];}std::cout<<"]";}
 std::cout<<"],\"depths\":[";for(size_t i=0;i<depths.size();i++){if(i)std::cout<<",";std::cout<<depths[i];}std::cout<<"]}\n";
}
