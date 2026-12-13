#define main local_main
#include "lines.cpp"
#undef main
#include <sstream>
#include <map>
#include <chrono>
struct W {
    int p,g;
    array<unsigned char,83> t{}; // token ID at each observed sign
    vector<pair<int,int>> pairs;
    unsigned long long types=0;
};
map<int,int> ids;
vector<W> enumerate(){
    Search s;
    ostringstream buffer;
    auto old=cout.rdbuf(buffer.rdbuf());
    s.run();
    cout.rdbuf(old);
    istringstream input(buffer.str());
    vector<W> out;
    int p,j,g;
    long long mask;
    int n;cin>>n;
    vector<vector<int>> rows(n);
    for(auto& row:rows){int z;cin>>z;row.resize(z);for(auto& x:row)cin>>x;}
    while(input>>p>>j>>g>>mask){
        W w;w.p=p;w.g=g;
        int prev=0,par=0;
        for(int i=0;i<s.src.size();){
            if(i==s.seam)j+=g;
            int k=s.src[i]-'A'+1;
            if((mask>>i)&1)k=k*27+s.src[++i]-'A'+1;
            par=k==prev ? 1-par : 0;
            prev=k;
            int id=ids.emplace(k*2+par,ids.size()+1).first->second;
            assert(id<64);
            int x=rows[p][j++];
            if(!w.t[x])w.pairs.emplace_back(x,id);
            w.t[x]=id;w.types|=1ULL<<id;
            i++;
        }
        out.push_back(std::move(w));
    }
    return out;
}
bool ok(const W& a,const W& b){
    auto common=a.types & b.types;
    for(auto [x,v]:a.pairs){
        if(b.t[x]!=v && (b.t[x] || ((common>>v)&1)))return false;
    }
    return true;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    auto a=enumerate(),b=enumerate();
    long long pairs=0,exact=0,plain=0,exactplain=0;
    for(auto& x:a)for(auto& y:b)if(x.p!=y.p){
        bool match=ok(x,y);
        ++pairs; exact+=match;
        if(!x.g && !y.g){++plain;exactplain+=match;}
    }
    cout<<a.size()<<' '<<b.size()<<' '<<pairs<<' '<<exact<<' '<<plain<<' '<<exactplain<<'\n';
}
