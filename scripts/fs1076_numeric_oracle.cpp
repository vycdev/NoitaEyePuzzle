// Independent all-permutation tiny oracle using literal survivor lists.
#include <algorithm>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
int mod(int x,int n){return(x%n+n)%n;}
int main(int argc,char**argv){int m=atoi(argv[1]),n=atoi(argv[2]),alpha=atoi(argv[3]),B;std::cin>>B;std::vector<std::vector<int>>ct(B);std::vector<int>seen(n);for(auto&r:ct){int z;std::cin>>z;r.resize(z);for(int&y:r){std::cin>>y;seen[y]=1;}}int K=m==0?n:m==1?n-2:n-1;std::vector<int>iv(n);std::iota(iv.begin(),iv.end(),0);std::map<std::pair<std::string,std::string>,unsigned long long>counts;
 do{int last=-1;bool canonical=true;for(int y=0;y<n;y++)if(!seen[y]){if(iv[y]<last)canonical=false;last=iv[y];}if(!canonical)continue;
  for(int u=0;u<K;u++)for(int v=0;v<K;v++)for(int q=0;q<n;q++){bool good=true;std::string core,front;
   for(auto&r:ct){int p=q,p2=(q+1)%n,carry=0,t=0;for(int label:r){int origin=m==0?(u*t+(v*t)/n)%n:0;std::vector<int>chart;if(m==4){for(int j=1;j<n;j++)chart.push_back((p+j)%n);}else for(int j=0;j<n;j++){int y=(origin+j)%n;if(y!=p&&(m!=1||y!=p2))chart.push_back(y);}int found=-1;for(int a=0;a<alpha;a++){int pos=a;if(m==1)pos=mod(a+u*t+v,n-2);if(m==2){int rank=mod(a+u*t+v,n-1);std::vector<int>order;for(int j=1;j<n-1;j+=2)order.push_back(j);for(int j=0;j<n-1;j+=2)order.push_back(j);pos=order[rank];}if(m==3)pos=mod(a+u*(t^(t/2))+v*t,n-1);if(m==4)pos=mod(a+u*t+v*carry,n-1);if(chart[pos]==iv[label])found=a;}if(found<0){good=false;break;}core+=t?char(97+found):'@';if(!t)front+=char(97+found);p2=p;p=iv[label];carry=((found+carry)/13)%3;t++;}if(!good)break;}if(good)counts[{core,front}]++;
  }
 }while(std::next_permutation(iv.begin(),iv.end()));std::cout<<"[";bool comma=false;for(auto&z:counts){if(comma)std::cout<<",";comma=true;std::cout<<"[\""<<z.first.first<<"\",\""<<z.first.second<<"\","<<z.second<<"]";}std::cout<<"]\n";
}
