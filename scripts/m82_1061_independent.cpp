// Independent literal whole-deck census: forward charts, no inverse card array.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using Rows=std::vector<std::vector<int>>;
using Key=std::array<int,3>;
int main(int argc,char**argv){
    if(argc!=4)return 2;int m=std::stoi(argv[1]),n=std::stoi(argv[2]),a=std::stoi(argv[3]);
    int b;std::cin>>b;Rows c(b);for(auto&r:c){int len;std::cin>>len;r.resize(len);for(int&x:r)std::cin>>x;}
    auto begin=std::chrono::steady_clock::now();std::set<std::vector<int>>seen;std::vector<Key>found;unsigned long long visits=0,events=0;
    for(int u=0;u<a;++u)for(int v=(m==0?1:0);v<(m==1?a-2:a);++v){
        if(m==0 && std::gcd(v,a)!=1)continue;
        std::vector<std::vector<int>> charts(a,std::vector<int>(n));std::vector<int>signature;
        for(int ch=0;ch<a;++ch){
            std::vector<int> t(n);std::iota(t.begin(),t.end(),0);
            if(m==2){int x=3*((u+ch)%a),y=3*((v+ch+ch)%a);std::swap(t[x],t[y]);}
            else if(ch){
                int center=(ch+u)%a;
                if(m==1){int p=3*center,r=3*((center+1)%a),s=3*((center+v+2)%a);t[p]=r;t[r]=s;t[s]=p;}
                else for(int j=0;j<4;j+=2){int x=3*((center+j*v)%a),y=3*((center+(j+1)*v)%a);std::swap(t[x],t[y]);}
            }
            for(int i=0;i<n;++i){charts[ch][i]=t[i+1==n?0:i+1];signature.push_back(charts[ch][i]);}
        }
        if(!seen.insert(signature).second)continue;
        for(int q=0;q<n;++q){
            ++visits;bool legal=true;
            for(const auto&row:c){
                std::vector<int> deck(n),after(n);for(int i=0;i<n;++i)deck[i]=(q+i)%n;
                for(int y:row){
                    ++events;int ch=-1;for(int x=0;x<a;++x)if(deck[x*3]==y){ch=x;break;}
                    if(ch<0){legal=false;break;}
                    for(int i=0;i<n;++i)after[i]=deck[charts[ch][i]];deck.swap(after);
                }
                if(!legal)break;
            }
            if(legal)found.push_back({u,v,q});
        }
    }
    std::cout<<"{\"status\":\"COMPLETE\",\"whole_keys\":"<<visits<<",\"events\":"<<events<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count()<<",\"keys\":[";
    for(size_t i=0;i<found.size();++i){if(i)std::cout<<",";std::cout<<"["<<found[i][0]<<","<<found[i][1]<<","<<found[i][2]<<"]";}std::cout<<"]}\n";
}
