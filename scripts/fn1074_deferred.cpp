// Serial finite numeric census of the eight frozen Marathon84 puzzle recipes.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
int mod(int x,int n){return(x%n+n)%n;}
int main(int argc,char**argv){int m=atoi(argv[1]),n=atoi(argv[2]),alpha=atoi(argv[3]),B;std::cin>>B;std::vector<std::vector<int>>ct(B);for(auto&r:ct){int k;std::cin>>k;r.resize(k);for(int&x:r)std::cin>>x;}
 int k=m==1?n:m==3?n-2:n-1;std::vector<int>route(n-1),inverse(n-1);std::iota(route.begin(),route.end(),0);
 if(m==0)std::sort(route.begin(),route.end(),[](int a,int b){auto rev=[](int j){int r=0;for(int z=0;z<7;z++)r|=((j>>z)&1)<<(6-z);return r;};return rev(a)<rev(b);});
 if(m==4)std::stable_sort(route.begin(),route.end(),[](int a,int b){return a%2>b%2;});for(int i=0;i<n-1;i++)inverse[route[i]]=i;
 unsigned long long visits=0,events=0;std::vector<std::array<int,3>>keys;std::vector<std::vector<int>>selected;auto start=std::chrono::steady_clock::now();
 for(int u=0;u<k;u++)for(int v=0;v<k;v++)for(int q=0;q<n;q++){
  visits++;bool ok=true;std::vector<std::vector<int>>pt;
  for(auto&r:ct){int p=q,p2=(q+1)%n,b=26,c=0,t=0;std::vector<int>text;
   for(int y:r){events++;int a=-1;
    if(y==p||(m==3&&y==p2)){ok=false;break;}
    if(m==1){int o=(u*t+(v*t)/n)%n,z=mod(y-o,n),h=mod(p-o,n);a=z-(z>h);}
    else if(m==3){int rank=y-(y>p)-(y>p2);a=mod(rank-u*t-v,n-2);}
    else if(m==6||m==7){int delta=mod(y-p,n);int h=u*t+v*(m==6?__builtin_popcount((unsigned)t)%2:c);a=mod(delta-1-h,n-1);}
    else{int rank=y-(y>p);if(m==0||m==4)rank=inverse[rank];int h=m==5?u*(t^(t/2))+v*t:u*t+v;a=mod(rank-h,n-1);if(m==2&&b==26)a=mod(-a,n-1);}
    if(a<0||a>=alpha){ok=false;break;}text.push_back(a);p2=p;p=y;b=a;c=((a+c)/13)%3;t++;
   }if(!ok)break;pt.push_back(text);
  }if(ok){keys.push_back({u,v,q});if(selected.empty())selected=pt;}
 }
 std::cout<<"{\"status\":\"COMPLETE\",\"visits\":"<<visits<<",\"events\":"<<events<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"keys\":[";for(size_t i=0;i<keys.size();i++){if(i)std::cout<<",";std::cout<<"["<<keys[i][0]<<","<<keys[i][1]<<","<<keys[i][2]<<"]";}std::cout<<"],\"plaintext\":[";for(size_t i=0;i<selected.size();i++){if(i)std::cout<<",";std::cout<<"[";for(size_t j=0;j<selected[i].size();j++){if(j)std::cout<<",";std::cout<<selected[i][j];}std::cout<<"]";}std::cout<<"]}\n";
}
