// Independent tiny exhaustive oracle: all naming permutations and clock/reset keys.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
int mod(int a,int n){return(a%n+n)%n;}
int main(int argc,char**argv){int m=atoi(argv[1]),n=atoi(argv[2]),alpha=atoi(argv[3]),b;std::cin>>b;std::vector<std::vector<int>>ct(b);std::vector<int>seen(n);for(auto&r:ct){int z;std::cin>>z;r.resize(z);for(int&x:r){std::cin>>x;seen[x]=1;}}
 int k=m==1?n:n-1;std::vector<int>inv(n);std::iota(inv.begin(),inv.end(),0);bool comma=false;std::cout<<"[";
 do{ // Quotient only permutations of ranks assigned to labels never emitted.
  int last=-1;bool canonical=true;for(int y=0;y<n;y++)if(!seen[y]){if(inv[y]<last)canonical=false;last=inv[y];}if(!canonical)continue;
  for(int u=0;u<k;u++)for(int v=0;v<k;v++)for(int q=0;q<n;q++){
   bool legal=true;for(auto&r:ct){int p=q,t=0;for(int y:r){std::vector<int>chart;int o=m==1?(u*t+v*(t/7))%n:0;for(int j=0;j<n;j++)if((o+j)%n!=p)chart.push_back((o+j)%n);
    bool found=false;for(int a=0;a<alpha;a++){int pos=a;if(m!=1){pos=(a+u*t+v*(t/(m==2?11:m==3?3:7)))%(n-1);if(m==2&&pos>=n/2)pos=n-2-(pos-n/2);if(m==3){std::vector<int>w;for(int rem=0;rem<3;rem++)for(int j=rem;j<n-1;j+=3)w.push_back(j);pos=w[pos];}}
     if(chart[pos]==inv[y])found=true;}
    if(!found){legal=false;break;}p=inv[y];t++;}if(!legal)break;}
   if(legal){if(comma)std::cout<<",";comma=true;std::cout<<"["<<u<<","<<v<<","<<q;for(int x:inv)std::cout<<","<<x;std::cout<<"]";}
  }
 }while(std::next_permutation(inv.begin(),inv.end()));std::cout<<"]\n";}
