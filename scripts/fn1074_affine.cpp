// Exhaustive affine glyph naming for the four clocked puzzle charts.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
int mod(int x,int n){x%=n;return x<0?x+n:x;}
int main(int argc,char**argv){
 if(argc<5)return 2;int M=atoi(argv[1]),N=atoi(argv[2]),A=atoi(argv[3]);double cap=atof(argv[4]);int B;std::cin>>B;std::vector<std::vector<int>>ct(B);for(auto&r:ct){int n;std::cin>>n;r.resize(n);for(int&x:r)std::cin>>x;}
 int K=M==1?N:N-1;unsigned long long end=(N-1ULL)*N*K*K,lo=argc>5?strtoull(argv[5],0,10):0,hi=argc>6?strtoull(argv[6],0,10):end;
 std::vector<int>w(N-1),iw(N-1);std::iota(w.begin(),w.end(),0);std::stable_sort(w.begin(),w.end(),[](int a,int b){return a%3<b%3;});for(int i=0;i<N-1;i++)iw[w[i]]=i;
 auto dec=[&](int u,int v,int t,int p,int y){if(y==p)return -1;if(M==1){int o=(u*t+v*(t/7))%N,z=mod(y-o,N),hole=mod(p-o,N);return z-(z>hole);}int r=y-(y>p);if(M==2){int cut=N/2;if(r>=cut)r=N-2-(r-cut);}if(M==3)r=iw[r];return mod(r-u*t-v*(t/(M==2?11:M==3?3:7)),N-1);};
 auto start=std::chrono::steady_clock::now();bool timeout=false;unsigned long long clocks=0,events=0,bodypass=0,qtrials=0;std::vector<std::array<int,5>>keys;int oldmap=-1;std::vector<std::vector<int>>rank=ct;
 for(unsigned long long index=lo;index<hi;index++){
  if((index&65535)==0&&std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>cap){timeout=true;break;}
  clocks++;int map=index/(K*K),u=(index/K)%K,v=index%K,aa=map/N+1,bb=map%N;
  if(map!=oldmap){int inv=1;while(inv*aa%N!=1)inv++;for(size_t j=0;j<ct.size();j++)for(size_t t=0;t<ct[j].size();t++)rank[j][t]=mod(inv*(ct[j][t]-bb),N);oldmap=map;}
  bool ok=true;for(auto&r:rank){for(int t=1;t<(int)r.size();t++){events++;int a=dec(u,v,t,r[t-1],r[t]);if(a<0||a>=A){ok=false;break;}}if(!ok)break;}
  if(!ok)continue;bodypass++;
  for(int q=0;q<N;q++){qtrials++;bool legal=true;for(auto&r:rank){int a=dec(u,v,0,q,r[0]);if(a<0||a>=A){legal=false;break;}}if(legal)keys.push_back({aa,bb,u,v,q});}
 }
 std::cout<<"{\"status\":\""<<(timeout?"TIMEOUT":"COMPLETE")<<"\",\"clock_interval\":["<<lo<<","<<hi<<"],\"clock_visits\":"<<clocks<<",\"nominal_visits\":"<<clocks*N<<",\"events\":"<<events<<",\"body_pass\":"<<bodypass<<",\"q_trials\":"<<qtrials<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"keys\":[";
 for(size_t i=0;i<keys.size();i++){if(i)std::cout<<",";std::cout<<"[";for(int j=0;j<5;j++){if(j)std::cout<<",";std::cout<<keys[i][j];}std::cout<<"]";}std::cout<<"]}\n";
}
