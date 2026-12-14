#include "deck.hpp"

// Independent local enumeration uses inverse positions and a hash of the
// complete first-occurrence-coded prefix. No gap trie or physical gathers.
#include <unordered_map>
#include "relation.hpp"
struct Positions {
    Deck start,dst[2];
    int top;
    Positions(const Setting &s) {
        for(int i=0;i<83;++i){
            start[s.d[i]]=i;
            for(int j:{0,1}) dst[j][s.q[j][i]]=i;
        }
        top=s.d[0];
    }
    Deck next(const Deck &pos,int z,int label,int r,int a)const{
        Deck out;
        for(int j=0;j<83;++j) out[j]=dst[a][pos[j]];
        out[z]=dst[a][r];
        out[label]=0;
        return out;
    }
};
struct Source {
    const Text &book;
    int n;
    unordered_map<string,vector<string>> index;
    Source(const Text &book,int n,int sep):book(book),n(n) {
        set<string> seen;
        for(int i=0;i+64<=(int)book.size();++i) if(!i || book[i-1]==sep) {
            string word((const char*)&book[i],n);
            if(!seen.insert(word).second) continue;
            string first,signature;
            for(auto c:word){
                auto j=first.find(c);
                if(j==string::npos) {j=first.size(); first+=c;}
                signature+=char(j);
            }
            index[signature].push_back(first);
        }
    }
};
struct Generate {
    const Source &src;
    const Positions &p;
    const Text &wire;
    Budget &budget;
    Keys rows;
    string sig;
    U id[83]={},value[30]={};
    void walk(Deck pos,int k) {
        int t=sig.size();
        if(t==src.n) {
            auto it=src.index.find(sig);
            if(it!=src.index.end()) for(auto &names:it->second) {
                Code c{};
                for(int j=0;j<k;++j) c[names[j]]=value[j];
                rows.push_back(c);
            }
            return;
        }
        int r=pos[wire[t]];
        if(!r) return;
        int old=id[r], j=old?old-1:k;
        id[r]=j+1;
        sig+=char(j);
        for(int a:{0,1}) if(!old || a==value[j]%2) {
            budget.visit();
            value[j]=r*2+a;
            walk(p.next(pos,t?wire[t-1]:p.top,wire[t],r,a),k+!old);
        }
        sig.pop_back();
        id[r]=old;
    }
    Generate(const Source &src,const Positions &p,const Text &wire,Budget &b):
             src(src),p(p),wire(wire),budget(b){walk(p.start,0);}
};

int main(){
    auto menu=settings();
    for(int l=0;l<2;++l){
        auto book=readtext(lang[l]);
        map<int,Source> cache;
        auto get=[&](int n)->Source& {
            return cache.try_emplace(n,book,n,spaceCode[l]).first->second;
        };
        for(int c=0;c<12;++c) {
            Positions p(menu[c]);
            auto x=excerpt(c,0),y=excerpt(c,1);
            int t,k;
            cin>>t>>k;
            assert(cin && t>=1);
            Budget b;
            Divide cert{b};
            for(int i:{t+1,t}) {
                auto &src=get(i);
                Generate a(src,p,x,b),z(src,p,y,b);
                assert(cert.check(a.rows,z.rows)==(i==t));
            }
            if(k>=0){
                Generate z(get(20),p,y,b);
                for(int i:{k+1,k}){
                    Generate a(get(i),p,x,b);
                    assert(cert.check(a.rows,z.rows)==(i==k));
                }
            }
            cout<<l<<' '<<c<<' '<<t<<' '<<k<<' '<<b.visits<<' '<<b.joins<<' '<<cert.blocks<<endl;
        }
    }
}
