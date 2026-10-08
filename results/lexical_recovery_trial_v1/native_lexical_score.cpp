#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <string>
#include <vector>

static double add(double a,double b){
  if(!std::isfinite(a)) return b; if(!std::isfinite(b)) return a;
  double m=std::max(a,b); return m+std::log1p(std::exp(std::min(a,b)-m));
}
int main(){
  std::ios::sync_with_stdio(false); std::cin.tie(nullptr);
  int alphabet,nt; if(!(std::cin>>alphabet>>nt)) return 2;
  std::vector<std::vector<int>> toks; std::vector<double> lp; std::map<int,std::vector<std::pair<int,double>>> starts;
  std::map<int,double> mass;
  for(int t=0;t<nt;++t){int n;std::cin>>n;std::vector<int> v(n);for(int &x:v)std::cin>>x;double p;std::cin>>p;
    toks.push_back(v);lp.push_back(p);starts[v[0]].push_back({t,p});
    auto it=mass.find(n); if(it==mass.end()) mass[n]=p; else it->second=add(it->second,p);}
  int n;std::cin>>n;std::vector<int> text(n);for(int &x:text)std::cin>>x;
  std::vector<double> dp(n+1,-std::numeric_limits<double>::infinity());dp[0]=0;
  for(int i=0;i<n;++i){auto it=starts.find(text[i]);if(it==starts.end())continue;
    for(auto [ti,p]:it->second){const auto &v=toks[ti];if(i+(int)v.size()>n)continue;bool ok=true;
      for(int j=0;j<(int)v.size();++j)if(text[i+j]!=v[j]){ok=false;break;}
      if(ok)dp[i+v.size()]=add(dp[i+v.size()],dp[i]+p);}}
  std::vector<double> z(n+1,-std::numeric_limits<double>::infinity());z[0]=0;
  for(int j=1;j<=n;++j)for(auto [len,p]:mass)if(len<=j)z[j]=add(z[j],z[j-len]+p);
  std::cout<<std::setprecision(17)<<dp[n]-z[n]<<" "<<dp[n]<<" "<<z[n]<<"\n";
}
