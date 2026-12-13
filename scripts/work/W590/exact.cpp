// Independent inverse using sorted letter buckets and a ragged occupancy mask.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Line = vector<int>;
using Packet = vector<Line>;
Line order(const string& s) {
    Line a;
    for(char ch='A';ch<='Z';++ch)
        for(int i=0;i<10;i++) if(s[i%6]==ch) a.push_back(i);
    assert(a.size()==10);
    return a;
}
Packet read_packet(){
    Packet p;
    for(int n : {97,101,116,100,135,122,117,118,112}){
        Line w;
        for(int i=0;i<n;++i){
            int x;
            cin>>x; assert(cin && x>=0 && x<83);
            int v=(x+83-("ENDGAME"[(i%100)%7]-'A'))%83;
            w.push_back(v<=29 || v>=68);
        }
        p.push_back(w);
    }
    return p;
}
int run(const Packet& p,const Line& r,const Line& c,int rev){
    int best=0;
    for(auto& w:p){
        int l=0;
        for(int base=0;base<int(w.size());base+=100){
            int n=min(100,int(w.size())-base);
            bool m[100];
            int t=base;
            for(int j=0;j<10;j++){
                for(int i=0;i<10;i++){
                    int k=10*r[rev && (j%2) ? 9-i:i]+c[j];
                    if(k<n) m[k]=w[t++];
                }
            }
            assert(t==base+n);
            for(int i=0;i<n;i++){
                l=m[i]?l+1:0;
                best=max(best,l);
            }
        }
    }
    return best;
}
int score(const Packet& p,string a,string b,bool log){
    int best=0;
    auto r=order(a),c=order(b);
    for(int i=0;i<2;++i){
        for(int j=0;j<2;++j){
            int n=run(p,r,c,j);
            best=max(n,best);
            if(log) cout<<n<<" ";
        }
        swap(r,c);
    }
    if(log) cout<<"\n";
    return best;
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    Packet p=read_packet();
    string x="ALMNOR",y="DDEHIN";
    array<int,136> hist{};
    int high=-1;
    string a,b;
    do {
        do {
            int v=score(p,x,y,false);
            ++hist[v];
            if(v>high){ high=v; a=x; b=y; }
        }
        while(next_permutation(y.begin(),y.end()));
    } while(next_permutation(x.begin(),x.end()));
    cout<<a<<" "<<b<<"\n";
    for(int v:hist) cout<<v<<" ";
    cout<<"\n";
    while(cin>>x>>y) score(read_packet(),x,y,true);
}
