#include "redteam_detector_20261029.hpp"
#include <iostream>
#include <set>
#include <chrono>
int main(){int n;while(std::cin>>n){if(n<1||n>9)return 2;std::vector<std::vector<int>>b(n);for(auto&v:b){int l;std::cin>>l;if(l<0||l>1000)return 2;v.resize(l);for(int&x:v){std::cin>>x;if(x<0||x>82)return 2;}}
 auto start=std::chrono::steady_clock::now();auto h=detect_independent(b);int extras=0;std::set<int> off[9][9];
 for(auto&p:h){bool ae=(p.i==6&&p.j==7&&p.s==67&&p.t==70&&p.len==34)||(p.i==7&&p.j==8&&p.s==33&&p.t==32&&p.len==33)||(p.i==7&&p.j==8&&p.s==67&&p.t==65&&p.len==33)||(p.i==1&&p.j==2&&p.s==28&&p.t==33&&p.len==28)||(p.i==6&&p.j==8&&p.s==67&&p.t==68&&p.len==30);extras+=!ae;off[p.i][p.j].insert(p.t-p.s);}
 size_t mx=0;for(auto&r:off)for(auto&s:r)mx=std::max(mx,s.size());
 std::cout<<"{\"count\":"<<h.size()<<",\"extra\":"<<extras<<",\"max_offsets\":"<<mx<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}"<<std::endl;
}}
