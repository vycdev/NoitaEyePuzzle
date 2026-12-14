#include "join.hpp"
#include <chrono>
#include <iomanip>

// Comparison implementation. Sibling lists index first-use ordinal codes.
// Index zero is the root and also the marker for an absent child.
struct Codes {
    struct Prefix {
        int initial=0,sibling=0,which=0,start=-1,count=0;
    };
    vector<Prefix> p;
    vector<int> link;
    int get(int i,int symbol)const{
        for(int k=p[i].initial;k;k=p[k].sibling) if(p[k].which==symbol) return k;
        return 0;
    }
    Codes(const Text &book,int space,int maxRows=0):p(1),link(book.size(),-1){
        for(int j=0;j+64<=(int)book.size();++j) if(!j || book[j-1]==space){
            int id[30]={},n=0,k=0;
            ++p[k].count;
            for(int t=0;t<24;++t){
                int c=book[j+t];
                if(!id[c]) id[c]=++n;
                int u=get(k,id[c]);
                if(!u) {
                    u=p.size(); p.push_back({0,p[k].initial,id[c],-1,0}); p[k].initial=u;
                }
                k=u;
                ++p[k].count;
            }
            link[j]=p[k].start; p[k].start=j;
            if(p[0].count==maxRows) break;
        }
    }
    void emit(int k,int depth,const Text &book,const int *binding,List &out)const{
        for(int i=p[k].start;i!=-1;i=link[i]){
            Hit h{};h.off=i;
            int names=0;
            for(int t=0;t<depth;++t) if(!h.key[book[i+t]])
                h.key[book[i+t]]=binding[++names];
            out.push_back(h);
        }
        for(int u=p[k].initial;u;u=p[u].sibling) emit(u,depth,book,binding,out);
    }
};
struct Reverse {
    const Codes &source;
    const Text &book,&wire;
    const Setting &s; // s.q is scatter here
    int limit;
    Budget &budget;
    Tally &tally;
    List &out;
    int ids[83]={},bind[31]={};
    void walk(const Deck &pos,int t,int node,int distinct){
        tally.last=max(tally.last,t);
        ++tally.paths[t];
        tally.mass[t]+=source.p[node].count;
        if(t==limit) {
            source.emit(node,t,book,bind,out);
            return;
        }
        int r=pos[wire[t]];
        if(!r) return;
        int old=ids[r], id=old?old:distinct+1;
        int next=source.get(node,id);
        if(!next) return;
        ids[r]=id;
        int lo=old?bind[id]%2:0, hi=old?lo+1:2;
        for(int a=lo;a<hi;++a){
            budget.visit();
            bind[id]=2*r+a;
            Deck updated;
            auto &q=s.q[a];
            for(int j=0;j<83;++j) updated[j]=q[pos[j]];
            updated[t?wire[t-1]:s.d[0]]=q[r];
            updated[wire[t]]=0;
            walk(updated,t+1,next,distinct+!old);
        }
        ids[r]=old;
    }
};
struct Trial {
    const Text &book;
    const Trie *trie;
    const Codes *index;
    const Setting &s;
    Budget b{};
    uint64_t hash=14695981039346656037ull;
    int last[2]={},hits[2]={};
    I joint=0;
    void fingerprint(uint64_t u){hash=(hash^u)*1099511628211ull;}
    List run(int panel,const Text &wire){
        int n=panel?20:24;
        List out;
        Tally count;
        if(index){
            Deck pos;
            for(int i=0;i<83;++i) pos[s.d[i]]=i;
            Reverse other{*index,book,wire,s,n,b,count,out};
            other.walk(pos,0,0,0);
        } else {
            Physical test{s,*trie,wire,b};
            test.walk(s.d,0,0,n,[&](int node,const Deck &){
                trie->each(node,[&](int off){
                    Hit hit{}; hit.off=off;
                    for(int i=0;i<n;++i) {
                        auto r=test.ranks[i];
                        hit.key[book[off+i]]=2*r+test.action[r];
                    }
                    out.push_back(hit);
                });
            });
            count=test.tally;
        }
        assert(count.mass[n]==(I)out.size());
        for(int i=0;i<=n;++i){ fingerprint(count.paths[i]);fingerprint(count.mass[i]); }
        last[panel]=count.last;
        hits[panel]=out.size();
        sort(out.begin(),out.end(),[](const Hit &x,const Hit &y){
            return x.off!=y.off?x.off<y.off:x.key<y.key;
        });
        for(auto &rec:out) {
            fingerprint(rec.off);
            for(auto v:rec.key) fingerprint(v);
        }
        return out;
    }
    void screen(const Text &x,const Text &y){
        auto left=run(0,x);
        if(left.empty()) return;
        auto right=run(1,y);
        for(auto &p:left) for(auto &q:right){
            b.join();
            if(!index) {
                joint+=mergeable(p.key,q.key);
            } else {
                int letter[83]={};
                bool match=true;
                for(int i=0;i<30;++i) {
                    int u=p.key[i],v=q.key[i];
                    if(u && v && u!=v) match=false;
                    if(u) letter[u/2]=i+1;
                }
                for(int i=0;i<30;++i) if(int v=q.key[i]){
                    if(letter[v/2] && letter[v/2]!=i+1) match=false;
                }
                joint+=match;
            }
        }
    }
};
int main(int argc,char **argv){
    assert(argc==3);
    int reverse=stoi(argv[1]);
    bool plant=stoi(argv[2]);
    auto init=chrono::steady_clock::now();
    auto menu=settings();
    Text book[2],wire[2][2];
    Trie *trie[2]={};
    Codes *codes[2]={};
    for(int l=0;l<2;++l) {
        book[l]=readtext(lang[l]);
        if(reverse) codes[l]=new Codes(book[l],spaceCode[l],plant?512:0);
        else trie[l]=new Trie(book[l],spaceCode[l],24,plant?512:0);
    }
    for(int f:{0,1}) for(int p:{0,1}) wire[f][p]=excerpt(f,p);
    Deck bank[329][2];
    ifstream input(reverse?"scatters.bin":"gathers.bin",ios::binary);
    for(int h=9;h<=328;++h) for(int j:{0,1}){
        input.read((char*)bank[h][j].data(),83);
        assert(input);
    }
    if(plant){
        int stop,gap,bits,f,l,type;
        string x,y;
        while(cin>>stop>>gap>>bits>>f>>l>>type>>x>>y){
            Setting s{menu[(stop==9?0:4)+f].d,{bank[stop][bits/2],bank[stop+81+gap][bits%2]}};
            Text a,b;
            for(auto c:x) a.push_back(c-'!');
            for(auto c:y) b.push_back(c-'!');
            Trial test{book[l],trie[l],codes[l],s};
            test.screen(a,b);
            assert(bool(test.joint)==bool(type));
            cout<<test.hash<<' '<<test.joint<<' '<<test.b.visits<<endl;
        }
        return 0;
    }
    for(int base:{9,82}){
        int end=base==9?91:165;
        for(int stop=base;stop<=end;++stop){
            if(chrono::duration<double>(chrono::steady_clock::now()-init).count()>=1790) return 2;
            for(int gap=0;gap<=82;++gap) for(int bits=0;bits<4;++bits)
                for(int f:{0,1}) for(int l:{0,1}) {
                    Setting s{menu[(base==9?0:4)+f].d,{bank[stop][bits/2],bank[stop+81+gap][bits%2]}};
                    Trial test{book[l],trie[l],codes[l],s};
                    int cap=0;
                    try {test.screen(wire[f][0],wire[f][1]);} catch(int e) {cap=e;}
                    cout<<base<<' '<<stop<<' '<<gap<<' '<<bits<<' '<<f<<' '<<l<<' '
                        <<test.last[0]<<' '<<test.hits[0]<<' '<<test.last[1]<<' '<<test.hits[1]<<' '
                        <<test.joint<<' '<<test.b.visits<<' '<<test.b.joins<<' '<<cap<<' '<<test.hash<<'\n';
                }
            cout.flush();
        }
    }
    for(int l=0;l<2;++l){delete trie[l];delete codes[l];}
}
