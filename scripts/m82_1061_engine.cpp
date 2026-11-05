// Exhaustive small-key puzzle census; circular deck and inverse card locations.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using Rows=std::vector<std::vector<int>>;
using Key=std::array<int,3>;
int mod(int x,int n){x%=n;return x<0?x+n:x;}
bool canonical(int m,int u,int v,int a){
    if(m==0)return std::gcd(v,a)==1 && std::pair<int,int>{u,v}<=std::pair<int,int>{(u+3*v)%a,(a-v)%a};
    if(m==1 && v==0)return std::pair<int,int>{u,v}<=std::pair<int,int>{(u+1)%a,a-3};
    if(m==1 && v==a-3)return std::pair<int,int>{u,v}<=std::pair<int,int>{mod(u-1,a),0};
    return true;
}
std::vector<int> pull(int m,int u,int v,int ch,int n,int a){
    std::vector<int> t(n);std::iota(t.begin(),t.end(),0);
    if(m==2)std::swap(t[3*((ch+u)%a)],t[3*((2*ch+v)%a)]);
    else if(ch){
        int c=(ch+u)%a;
        if(m==0){std::swap(t[3*c],t[3*((c+v)%a)]);std::swap(t[3*((c+2*v)%a)],t[3*((c+3*v)%a)]);}
        else {int x=3*c,y=3*((c+1)%a),z=3*((c+v+2)%a);t[x]=y;t[y]=z;t[z]=x;}
    }
    std::vector<int> p(n);for(int i=0;i<n;++i)p[i]=t[(i+1)%n];return p;
}
bool finalize(int m,int n,int a,Key key,const Rows&p,const Rows&ct,int fault){
    std::vector<std::vector<int>> moves;for(int ch=0;ch<a;++ch)moves.push_back(pull(m,key[0],key[1],ch,n,a));
    std::vector<int>d(n),next(n);bool first=true;
    for(size_t b=0;b<ct.size();++b){
        if(first||fault!=2)for(int i=0;i<n;++i)d[i]=(i+key[2])%n;
        first=false;
        if(p[b].size()!=ct[b].size())return false;
        for(size_t j=0;j<ct[b].size();++j){
            int ch=p[b][j];if(ch<0||ch>=a)return false;
            if(!(fault==3 && b+1==ct.size() && j+1==ct[b].size()) && d[3*ch]!=ct[b][j])return false;
            if(fault==1){
                // Mutant C o T in place of T o C, shared only by this mutant.
                auto t=pull(m,key[0],key[1],ch,n,a);
                for(int i=0;i<n;++i)next[i]=d[(t[mod(i-1,n)]+1)%n];
            }else for(int i=0;i<n;++i)next[i]=d[moves[ch][i]];
            d.swap(next);
        }
    }return true;
}
int main(int argc,char**argv){
    if(argc!=5&&argc!=7&&argc!=8)return 2;
    int m=std::stoi(argv[1]),n=std::stoi(argv[2]),a=std::stoi(argv[3]),fault=std::stoi(argv[4]);
    int B;std::cin>>B;if(B<1)return 3;Rows ct(B);
    for(auto&r:ct){int len;std::cin>>len;r.resize(len);for(int&x:r){std::cin>>x;if(x<0||x>=n)return 4;}}
    auto start=std::chrono::steady_clock::now();
    std::vector<Key> keys;std::vector<Rows> witnesses;unsigned long long starts=0,events=0,finals=0;
    auto test=[&](Key key){
        ++starts;int u=key[0],v=key[1],q=key[2];Rows p(B);std::vector<int>d(n),pos(n);int head=0;
        auto init=[&](){head=0;for(int i=0;i<n;++i){d[i]=(i+q)%n;pos[d[i]]=i;}};init();
        auto sw=[&](int x,int y){x=(head+3*x)%n;y=(head+3*y)%n;std::swap(d[x],d[y]);pos[d[x]]=x;pos[d[y]]=y;};
        for(int b=0;b<B;++b){if(b&&fault!=2)init();
            for(size_t j=0;j<ct[b].size();++j){
                ++events;int site=mod(pos[ct[b][j]]-head,n);int ch=site/3;
                if(fault==3 && b+1==B && j+1==ct[b].size())ch=0;
                else if(site%3||ch>=a)return;
                p[b].push_back(ch);
                if(fault==1)head=(head+1)%n;
                if(m==2)sw((ch+u)%a,(2*ch+v)%a);
                else if(ch){int c=(ch+u)%a;
                    if(m==0){sw(c,(c+v)%a);sw((c+2*v)%a,(c+3*v)%a);}
                    else {int x=(head+3*c)%n,y=(head+3*((c+1)%a))%n,z=(head+3*((c+v+2)%a))%n;
                        int old=d[x];d[x]=d[y];d[y]=d[z];d[z]=old;pos[d[x]]=x;pos[d[y]]=y;pos[d[z]]=z;}
                }
                if(fault!=1)head=(head+1)%n;
            }
        }
        ++finals;if(!finalize(m,n,a,key,p,ct,fault))return;
        keys.push_back(key);witnesses.push_back(p);
    };
    if(argc==8){Key k;for(int i=0;i<3;++i)k[i]=std::stoi(argv[i+5]);test(k);}
    else for(int u=0;u<a;++u)for(int v=(m==0?1:0);v<(m==1?a-2:a);++v){
        if(!canonical(m,u,v,a))continue;
        for(int q=0;q<n;++q){if(argc==7 && q%std::stoi(argv[6])!=std::stoi(argv[5]))continue;test({u,v,q});}
    }
    auto rows=[](const Rows&r){std::cout<<"[";for(size_t i=0;i<r.size();++i){if(i)std::cout<<",";std::cout<<"[";for(size_t j=0;j<r[i].size();++j){if(j)std::cout<<",";std::cout<<r[i][j];}std::cout<<"]";}std::cout<<"]";};
    auto key=[](const Key&k){std::cout<<"["<<k[0]<<","<<k[1]<<","<<k[2]<<"]";};
    std::cout<<"{\"status\":\"COMPLETE\",\"starts\":"<<starts<<",\"events\":"<<events<<",\"finalizer_calls\":"<<finals<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"keys\":[";
    for(size_t i=0;i<keys.size();++i){if(i)std::cout<<",";key(keys[i]);}
    std::cout<<"],\"witnesses\":[";for(size_t i=0;i<keys.size();++i){if(i)std::cout<<",";std::cout<<"{\"key\":";key(keys[i]);std::cout<<",\"plaintext\":";rows(witnesses[i]);std::cout<<"}";}
    std::cout<<"],\"selected_key\":";if(keys.empty())std::cout<<"[]";else key(keys[0]);
    std::cout<<",\"plaintext\":";if(keys.empty())std::cout<<"[]";else rows(witnesses[0]);std::cout<<"}\n";
}
