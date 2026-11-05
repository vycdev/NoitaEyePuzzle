// Whole-key arithmetic puzzle solver. Single serial worker, no language score.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <vector>
using Rows=std::vector<std::vector<int>>;
int mod(int x,int n){x%=n;return x<0?x+n:x;}
int row(int model,int b,int u,int v,int m,int fault){
    if(fault==1)b=0;
    int h=model==0?u*b+v*b*b:u*b*(b+1)/2+v*(b%3);
    return mod(h,fault==2?m+1:m);
}
bool finalize(int model,int n,int a,const std::array<int,4>&key,const Rows&p,const Rows&c,int fault){
    if(p.size()!=c.size())return false;
    for(size_t j=0;j<c.size();++j){
        if(p[j].size()!=c[j].size())return false;
        int z=key[3],b=0;
        for(size_t t=0;t<c[j].size();++t){
            int x=p[j][t];if(x<0||x>=a)return false;
            z=mod(z+key[0]*(1+mod(x+row(model,b,key[1],key[2],n-1,fault),n-1)),n);
            if(!(fault==3 && j+1==c.size() && t+1==c[j].size()) && z!=c[j][t])return false;
            b=x;
        }
    }return true;
}
int main(int argc,char**argv){
    if(argc<5)return 2;
    int model=std::stoi(argv[1]),n=std::stoi(argv[2]),a=std::stoi(argv[3]),fault=std::stoi(argv[4]);
    int B;std::cin>>B;Rows c(B);
    for(auto&r:c){int len;std::cin>>len;r.resize(len);for(int&x:r)std::cin>>x;}
    if(!std::cin||B<1||c[0].empty())return 3;
    auto start=std::chrono::steady_clock::now();
    std::vector<std::array<int,4>>keys;Rows selected;
    std::array<int,4>best={999,999,999,999};
    unsigned long long starts=0,events=0,finalized=0;
    auto test=[&](std::array<int,4>key,int inv){
        Rows p(B);
        for(int j=0;j<B;++j){int z=key[3],b=0;
            for(size_t t=0;t<c[j].size();++t){++events;
                int d=mod((c[j][t]-z)*inv,n);
                if(d==0)return;
                int x=mod(d-1-row(model,b,key[1],key[2],n-1,fault),n-1);
                if(fault==3 && j+1==B && t+1==c[j].size())x=0;
                if(x>=a)return;
                p[j].push_back(x);b=x;z=c[j][t];
            }
        }
        ++finalized;if(!finalize(model,n,a,key,p,c,fault))return;
        keys.push_back(key);if(key<best){best=key;selected=p;}
    };
    if(argc==9){
        std::array<int,4>key;for(int i=0;i<4;++i)key[i]=std::stoi(argv[5+i]);
        int inv=1;while(mod(inv*key[0],n)!=1&&inv<n)++inv;
        ++starts;test(key,inv);
    }else{
        for(int k=1;k<n;++k){int inv=1;while(mod(inv*k,n)!=1&&inv<n)++inv;
            for(int u=0;u<n-1;++u)for(int v=0;v<n-1;++v)for(int x=0;x<a;++x){
                ++starts;std::array<int,4>key={k,u,v,mod(c[0][0]-k*(x+1),n)};test(key,inv);
            }
        }
    }
    std::sort(keys.begin(),keys.end());
    double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
    std::cout<<"{\"status\":\"COMPLETE\",\"starts\":"<<starts<<",\"decoded_events\":"<<events<<",\"finalizer_calls\":"<<finalized<<",\"seconds\":"<<elapsed<<",\"keys\":[";
    for(size_t i=0;i<keys.size();++i){if(i)std::cout<<",";std::cout<<"[";for(int j=0;j<4;++j){if(j)std::cout<<",";std::cout<<keys[i][j];}std::cout<<"]";}
    std::cout<<"],\"selected_key\":[";
    if(!keys.empty())for(int j=0;j<4;++j){if(j)std::cout<<",";std::cout<<best[j];}
    std::cout<<"],\"plaintext\":[";
    for(size_t i=0;i<selected.size();++i){if(i)std::cout<<",";std::cout<<"[";for(size_t j=0;j<selected[i].size();++j){if(j)std::cout<<",";std::cout<<selected[i][j];}std::cout<<"]";}
    std::cout<<"]}\n";
}
