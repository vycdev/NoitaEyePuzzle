#include "punctures.hpp"
struct Panel {
    Budget budget;
    Counts counts[2];
    List left;
    vector<Wild> wild;
    int cap=0;
    bool found=false;
    void run(const Lookup &index,int alphabet,const Setting &s,const Text &wire,int panel) {
        if(cap) return;
        try {
            if(!panel){
                Search(index,s,wire,budget,counts[0],[&](const Candidate &a,int){
                    left.push_back(a.hit);
                    left.back().off=wild.size();
                    wild.push_back(a.wild);
                });
                return;
            }
            Directory lookup(left);
            Search(index,s,wire,budget,counts[1],[&](const Candidate &a,int){
                if(found || left.empty()) return;
                found=lookup.query(a.hit,[&](const Hit &b){
                    budget.join();
                    assert(mergeable(a.hit.key,b.key));
                    if(!index.audit){
                        int slot[83]={},distinct=0;
                        auto add=[&](int v) {
                            if(!v) return true;
                            if(slot[v/2] && slot[v/2]!=v) return false;
                            distinct+=!slot[v/2];
                            slot[v/2]=v;
                            return true;
                        };
                        for(auto v:a.hit.key) if(!add(v)) return false;
                        for(auto v:b.key) if(!add(v)) return false;
                        for(auto v:a.wild.v) if(!add(v)) return false;
                        for(auto v:wild[b.off].v) if(!add(v)) return false;
                        return distinct<=alphabet;
                    }
                    set<int> readers,choices;
                    for(auto v:a.hit.key) choices.insert(v);
                    for(auto v:b.key) choices.insert(v);
                    for(auto v:a.wild.v) choices.insert(v);
                    for(auto v:wild[b.off].v) choices.insert(v);
                    choices.erase(0);
                    for(int v:choices) readers.insert(v/2);
                    return readers.size()==choices.size() && int(readers.size())<=alphabet;
                });
            });
        } catch(int e) {cap=e;}
    }
    void report(int l,int c){
        cout<<l<<' '<<c<<' '<<cap<<' '<<budget.visits<<' '<<budget.joins<<' '<<found;
        for(auto &cnt:counts) cnt.print();
        cout<<endl;
    }
};
int main(int argc,char **argv){
    assert(argc==3);
    int audit=stoi(argv[1]);
    auto menu=settings();
    if(stoi(argv[2])) {
        int l,c,m,n,sep,avail;
        string source,a,b;
        while(cin>>l>>c>>m>>n>>sep>>avail>>source>>a>>b) {
            Text x,y,txt;
            for(auto v:source) txt.push_back(v-'A');
            for(auto v:a) x.push_back(v-'!');
            for(auto v:b) y.push_back(v-'!');
            Panel cell;
            cell.run(Lookup(txt,m,sep,avail,audit),sep+1,menu[c],x,0);
            cell.run(Lookup(txt,n,sep,avail,audit),sep+1,menu[c],y,1);
            cell.report(l,c);
        }
        return 0;
    }
    for(int l=0;l<2;++l) {
        auto book=readtext(lang[l]);
        Panel data[12];
        for(int p=0;p<2;++p) {
            Lookup index(book,p?20:24,spaceCode[l],64,audit);
            for(int c=0;c<12;++c) {
                data[c].run(index,spaceCode[l]+1,menu[c],excerpt(c,p),p);
                if(p) data[c].report(l,c);
                else cerr<<"E1 "<<l<<' '<<c<<" visits "<<data[c].budget.visits<<" records "<<data[c].left.size()<<endl;
            }
        }
    }
}
