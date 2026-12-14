#include "deck.hpp"

// Two or three permanent moves. Code 4*r+3 means that the reader r has
// been forced, but its final action was not required to emit the excerpt.
using Key3=array<uint16_t,30>;
struct Destinations {
    U n=0,r[3]={},bits[3]={};
    void add(int slot,int action){
        for(int i=0;i<n;++i) if(r[i]==slot){ bits[i]|=1<<action; return; }
        r[n]=slot; bits[n]=1<<action; ++n;
    }
};
struct Table {
    Deck d,q[3],pos,scatter[3];
    Destinations dst[83];
    int actions;
    void read(istream &f,int actions){
        this->actions=actions;
        for(auto p:{&d,&q[0],&q[1],&q[2]}) f.read((char*)p->data(),83);
        assert(f);
        for(int j=0;j<83;++j){
            pos[d[j]]=j;
            for(int a=0;a<actions;++a){
                scatter[a][q[a][j]]=j;
                dst[q[a][j]].add(j,a);
            }
        }
    }
};
struct Index3 {
    const Text &source;
    int depth;
    bool reverse;
    vector<Node> nodes;
    vector<int> link;
    U known[83]={};
    int get(int x,int code)const{
        for(int k=nodes[x].child;k;k=nodes[k].sibling) if(nodes[k].gap==code) return k;
        return 0;
    }
    Index3(const Text &book,int n,int sep,int avail,int limit,bool audit,const Key3 &key)
        :source(book),depth(n),reverse(audit),nodes(1),link(book.size(),-1){
        for(auto v:key) if(v) known[v>>2]=24+(v>>2);
        for(int i=0;i+avail<=int(book.size());++i) if(!i || book[i-1]==sep){
            int node=0;
            int seen[30]={};
            for(int j=0;j<n;++j) {
                int name=book[i+j],val=key[name];
                int code=val?24+(val>>2):seen[name];
                if(audit && !code) code=j+1;
                if(!audit || !seen[name]) seen[name]=j+1;
                int next=get(node,code);
                if(!next) {
                    next=nodes.size();
                    nodes.push_back({0,nodes[node].child,0,-1,code});
                    nodes[node].child=next;
                }
                node=next;
                ++nodes[node].count;
            }
            link[i]=nodes[node].head;
            nodes[node].head=i;
            if(++nodes[0].count==limit) break;
        }
    }
};
struct Branch3 {
    int i;
    Key3 key;
};
struct Walk {
    const Table &s;
    const Index3 &idx;
    const Text &wire;
    const Key3 &in;
    Budget &budget;
    U seen[83]={},bits[83],sites[24];
    vector<Branch3> hits;
    I mass[25]={};
    int last=0;
    int code(int r,int t)const{
        if(idx.known[r]) return idx.known[r];
        if(!seen[r] && idx.reverse) return t+1;
        return seen[r];
    }
    void visit(const Deck &d,int node,int t,int r){
        budget.visit();
        last=max(last,t+1);
        mass[t+1]+=idx.nodes[node].count;
        sites[t]=r;
        int old=seen[r],bit=bits[r];
        if(!idx.reverse || !old) seen[r]=t+1;
        if(t+1==idx.depth){
            for(int i=idx.nodes[node].head;i!=-1;i=idx.link[i]){
                Key3 key=in;
                for(int j=0;j<=t;++j) {
                    int c=idx.source[i+j],site=sites[j];
                    assert(!key[c] || (key[c]>>2)==site);
                    key[c]=4*site+bits[site];
                }
                hits.push_back({i,key});
            }
        } else if(!idx.reverse){
            // The possible next slots depend only on the next card's
            // current slot after the compulsory swap, before the shuffle.
            int u=find(d.begin(),d.end(),wire[t+1])-d.begin();
            int p=u==0?r:(u==r?0:u);
            int allow=bit==3?(1<<s.actions)-1:1<<bit;
            auto &group=s.dst[p];
            for(int k=0;k<group.n;++k){
                int v=group.r[k],mask=group.bits[k]&allow;
                if(!v || !mask) continue;
                int child=idx.get(node,code(v,t+1));
                if(!child) continue;
                for(;mask;mask&=mask-1) {
                    int a=__builtin_ctz(mask);
                    bits[r]=a;
                    Deck next,swapped=d;
                    swap(swapped[0],swapped[r]);
                    for(int j=0;j<83;++j) next[j]=swapped[s.q[a][j]];
                    visit(next,child,t+1,v);
                }
            }
        }else{
            // Independent card-position update, filter on first appearances.
            for(int a=0;a<s.actions;++a) if(bit==3 || bit==a){
                auto &q=s.scatter[a];
                int u=d[wire[t+1]];
                int v=q[u==0?r:(u==r?0:u)];
                if(!v) continue;
                int child=idx.get(node,code(v,t+1));
                if(!child) continue;
                Deck next;
                for(int j=0;j<83;++j) next[j]=q[d[j]];
                next[t?wire[t-1]:s.d[0]]=q[r];
                next[wire[t]]=0;
                bits[r]=a;
                visit(next,child,t+1,v);
            }
        }
        seen[r]=old;
        bits[r]=bit;
    }
    Walk(const Table &s,const Index3 &idx,const Text &wire,const Key3 &key,Budget &b)
        :s(s),idx(idx),wire(wire),in(key),budget(b){
        fill(bits,bits+83,3);
        for(auto v:key) if(v) bits[v>>2]=v%4;
        int r=s.pos[wire[0]];
        int node=idx.get(0,code(r,0));
        if(node && r) visit(idx.reverse?s.pos:s.d,node,0,r);
    }
};
struct Result {
    Budget budget;
    int cap=0,xlast=0,ylast=0;
    I xpaths=0,ypaths=0;
    I paths[25]={};
    set<int> xs;
    set<pair<int,int>> pairs;
    set<pair<int,int>> pairs40,pairs64;
    void extend(const Table &s,const Text &book,const Text &x,const Text &y,
                int i,int j,int panel,int t,int limit,const Deck &d,Key3 key,bool audit) {
        if(t==limit){
            if(panel==0){
                extend(s,book,x,y,i,j,1,0,limit,audit?s.pos:s.d,key,audit);
            }else{
                budget.join();
                (limit==40?pairs40:pairs64).emplace(i,j);
                if(limit==40) extend(s,book,x,y,i,j,0,0,64,audit?s.pos:s.d,key,audit);
            }
            return;
        }
        auto &wire=panel?y:x;
        int r=audit?int(d[wire[t]]):int(find(d.begin(),d.end(),wire[t])-d.begin());
        if(!r) return;
        int c=book[(panel?j:i)+t],v=key[c];
        if(v && (v>>2)!=r) return;
        if(!v) for(auto u:key) if((u>>2)==r) return;
        for(int a=0;a<s.actions;++a) if(!v || v%4==3 || v%4==a) {
            budget.visit();
            key[c]=4*r+a;
            Deck e;
            if(audit){
                for(int u=0;u<83;++u) e[u]=s.scatter[a][d[u]==r?0:d[u]==0?r:d[u]];
            }else{
                auto moved=d;
                swap(moved[r],moved[0]);
                for(int u=0;u<83;++u) e[u]=moved[s.q[a][u]];
            }
            extend(s,book,x,y,i,j,panel,t+1,limit,e,key,audit);
        }
    }
    void run(const Table &s,const Text &book,const Index3 &left,const Text &x,const Text &y,
             int sep,int avail,int limit,int n,bool audit){
        try {
            Key3 empty{};
            Walk first(s,left,x,empty,budget);
            xlast=first.last;
            xpaths=first.hits.size();
            copy(first.mass,first.mass+25,paths);
            for(auto &a:first.hits){
                xs.insert(a.i);
                Index3 right(book,n,sep,avail,limit,audit,a.key);
                Walk second(s,right,y,a.key,budget);
                ylast=max(ylast,second.last);
                for(auto &b:second.hits){
                    budget.join();
                    ++ypaths;
                    pairs.emplace(a.i,b.i);
                    if(avail==64) extend(s,book,x,y,a.i,b.i,0,0,40,audit?s.pos:s.d,b.key,audit);
                }
            }
        }catch(int e){cap=e;}
    }
    void print(int l,int cell,int law){
        cout<<l<<' '<<cell<<' '<<law<<' '<<cap<<' '<<budget.visits<<' '<<budget.joins
            <<' '<<xlast<<' '<<xs.size()<<' '<<xpaths<<' '<<ylast<<' '<<pairs.size()<<' '<<ypaths<<' '<<pairs40.size()<<' '<<pairs64.size();
        for(int j=1;j<=24;++j) cout<<' '<<paths[j];
        cout<<endl;
    }
};

int main(int argc,char **argv){
    assert(argc==3);
    int audit=stoi(argv[1]);
    ifstream f("three.bin",ios::binary);
    Table menu[12][3];
    for(auto &row:menu) for(int j=0;j<3;++j) row[j].read(f,j?3:2);
    Key3 empty{};
    if(stoi(argv[2])) {
        int l,c,m,n,sep,avail,law;
        string source,a,b;
        while(cin>>l>>c>>law>>m>>n>>sep>>avail>>source>>a>>b) {
            Text x,y,txt;
            for(auto v:source) txt.push_back(v-'A');
            for(auto v:a) x.push_back(v-'!');
            for(auto v:b) y.push_back(v-'!');
            Index3 left(txt,m,sep,avail,0,audit,empty);
            Result r;
            r.run(menu[c][law],txt,left,x,y,sep,avail,0,n,audit);
            r.print(l,c,law);
        }
    }else for(int l=0;l<2;++l) {
        Text book=readtext(lang[l]);
        Index3 left(book,24,spaceCode[l],64,0,audit,empty);
        for(int c=0;c<12;++c) for(int j=0;j<3;++j){
            Result r;
            r.run(menu[c][j],book,left,excerpt(c,0),excerpt(c,1),spaceCode[l],64,0,20,audit);
            r.print(l,c,j);
        }
    }
}
