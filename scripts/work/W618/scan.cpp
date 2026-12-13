#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Row=vector<int>;
Row readrow(){
    int n; cin>>n; Row x(n);
    for(int& v:x) cin>>v;
    return x;
}
Row previous(const Row& x){
    int last[256]; fill_n(last,256,-10000000);
    Row d;
    for(int i=0;i<int(x.size());++i){
        int v=x[i]; assert(v>=0 && v<256);
        d.push_back(i-last[v]); last[v]=i;
    }
    return d;
}
struct Record {
    int total=0,best=-1,ties=0,r=-1,s=-1,hits=0;
    void add(int k,int a,int b,int n){
        total++; hits+=k==n;
        if(k>best){best=k;ties=0;r=a;s=b;}
        ties+=k==best;
    }
};
int main(){
    ios::sync_with_stdio(false); cin.tie(nullptr);
    Row vowel=readrow();
    vector<Row> query(9);
    for(auto& q:query) q=readrow();
    int n;
    cin>>n;
    for(int i=0;i<n;++i){
        auto x=previous(readrow()), y=previous(readrow());
        int s,k=0;cin>>s;
        while(k<int(y.size()) && min(k+1,x[s+k])==min(k+1,y[k])) ++k;
        cout<<k<<'\n';
    }
    vector<vector<Row>> books(100);
    for(auto& run:books){
        int lines; cin>>lines;
        while(lines--) run.push_back(readrow());
    }
    for(int rep=0;rep<=99;rep++){
        // A separate 64-bit engine per paired copy. Fisher-Yates on membership bits.
        uint64_t seed[4]={};
        if(rep) for(auto& a:seed) cin>>a;
        auto random64=[&](){
            auto rot=[](uint64_t x,int k){return (x<<k)|(x>>(64-k));};
            uint64_t r=rot(seed[1]*5,7)*9, t=seed[1]<<17;
            seed[2]^=seed[0];seed[3]^=seed[1];seed[1]^=seed[2];seed[0]^=seed[3];
            seed[2]^=t;seed[3]=rot(seed[3],45);return r;
        };
        for(int lang=0;lang<2;lang++){
            Record out[5][9];
            for(int r=0;r<50;r++){
                Row stream[5];
                for(auto& line:books[50*lang+r]){
                    Row mask,rail[2];
                    for(int v:line) mask.push_back(vowel[v]);
                    if(rep) for(uint64_t j=mask.size();j>1;--j){
                        uint64_t z; do z=random64(); while(z<(-j)%j);
                        swap(mask[j-1],mask[z%j]);
                    }
                    for(int j=0;j<int(line.size());j++) rail[mask[j]].push_back(line[j]);
                    assert(rail[1].size()==count_if(line.begin(),line.end(),[&](int v){return vowel[v];}));
                    for(int law=0;law<4;law++){
                        auto& a=rail[1-law/2]; auto& b=rail[law/2];auto& u=stream[law];
                        u.insert(u.end(),a.begin(),a.end());
                        if(law%2) u.insert(u.end(),b.rbegin(),b.rend());
                        else u.insert(u.end(),b.begin(),b.end());
                    }
                    if(!rep) stream[4].insert(stream[4].end(),line.begin(),line.end());
                }
                for(int law=0;law<5-(rep!=0);law++){
                    Row x; int prev=-1,flag=0;
                    for(int v:stream[law]){
                        flag=(v==prev)?1-flag:0;
                        x.push_back(2*v+flag); prev=v;
                    }
                    auto d=previous(x);
                    for(int p=0;p<9;p++){
                        auto& q=query[p]; auto y=previous(q);int m=q.size();
                        for(int k=0;k<m;k++) y[k]=min(k+1,y[k]);
                        for(int s=0;s+m<=int(x.size());s++){
                            int k=0;
                            while(k<m && min(k+1,d[s+k])==y[k]) k++;
                            out[law][p].add(k,r+1,s,m);
                            if(k==m) cerr<<"hit "<<rep<<" "<<lang<<" "<<law<<" "<<p<<" "<<r+1<<" "<<s<<"\n";
                        }
                    }
                }
            }
            for(int law=0;law<5-(rep!=0);law++) for(int p=0;p<9;p++){
                auto a=out[law][p];
                cout<<rep<<" "<<lang<<" "<<law<<" "<<p<<" "<<a.total<<" "<<a.hits<<" "<<a.best<<" "<<a.ties<<" "<<a.r<<" "<<a.s<<"\n";
            }
        }
        cout.flush();
    }
    assert(cin);
}
