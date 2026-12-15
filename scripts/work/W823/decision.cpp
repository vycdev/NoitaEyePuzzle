#include "streams.hpp"
using Hits=array<List,3>;
struct Stats {
    I nodes=0, screened=0, pair_checks=0, step_rejects=0;
    array<I,65> first{};
    Hits hit;
};
// A. Pre-index all (a,b) giving equal columns. For every equal
// letter pair require an achievable sum of flags on the interval.
struct Match{U a,b;};
struct ByLetter {
    const Observation &z;
    const Timer &timer;
    vector<Match> possible[64][64];
    ByLetter(const Observation &ob,const Timer &timer):z(ob),timer(timer){
        for(int i=0;i<z.n;i++) for(int j=i+1;j<z.n;j++){
            for(int a=0;a<=i;a++) for(int b=a;b<=a+j-i;b++)
                if(z.x[i][a]==z.x[j][b]) possible[i][j].push_back({U(a),U(b)});
        }
    }
    const U *w=nullptr;
    Bits ok[64]{};
    bool filter(int n,Stats &st){
        int last[30]={},before[64];
        for(int j=0;j<n;++j) {
            ok[j]=through(j);
            before[j]=last[w[j]];last[w[j]]=j+1;
            for(int r=before[j];r;r=before[r-1]) {
                int i=r-1;
                st.pair_checks++;
                const auto &p=possible[i][j];
                if(p.empty()){++st.first[j];return false;}
                U cnt[30]={};
                for(int h=i;h<j;h++) ++cnt[w[h]];
                Bits sums=1;
                for(int d:cnt) if(d) sums|=sums<<d;
                Bits left=0,right=0;
                for(auto [a,b]:p) if((sums&bit(b-a)) && (ok[i]&bit(a)) && (ok[j]&bit(b))){
                    left|=bit(a);right|=bit(b);
                }
                if(!left){++st.step_rejects;++st.first[j];return false;}
                ok[i]=left; ok[j]=right;
            }
        }
        return true;
    }
    Key key{};
    bool occupied[82]={};
    void visit(int off,int t,int count,int n,List &out,Stats &st){
        if((++st.nodes&1048575)==0) timer.check();
        if(t==n){out.push_back({key,off});return;}
        if(!(ok[t]&bit(count))) return;
        int c=w[t],x=z.x[t][count];
        if(key[c]){
            if(key[c]/2==x+1) visit(off,t+1,count+(key[c]&1),n,out,st);
        }else if(!occupied[x]){
            occupied[x]=true;
            for(int b=0;b<=1;b++){
                key[c]=2*(x+1)+b;
                visit(off,t+1,count+b,n,out,st);
            }
            key[c]=0; occupied[x]=false;
        }
    }
    void run(const Text &book,const vector<int>&starts,array<int,3> levels,int mode,Stats &st){
        for(int off:starts){
            w=&book[off];
            if(mode!=2){
                int t=0;
                int used[82]={};Key fixed{};
                for(int h=0;h<3;h++){
                    for(;t<levels[h];t++){
                        int x=z.x[t][mode*t], c=w[t], v=2*(x+1)+mode;
                        if((fixed[c] && fixed[c]!=v)||(used[x] && used[x]!=c+1)) break;
                        used[x]=c+1;fixed[c]=v;
                    }
                    if(t<levels[h])break;
                    st.hit[h].push_back({fixed,off});
                }
                st.first[t]++;
            }else for(int h=0;h<3;h++){
                auto &out=st.hit[h];
                auto prior=out.size();
                if(!filter(levels[h],st))break;
                st.screened++;
                visit(off,0,0,levels[h],out,st);
                if(out.size()==prior)break;
            }
        }
    }
};
// B. Each sequence of forced columns spells exactly one pattern in
// the gap trie. Only the first use of a column can branch. No pair filter.
struct ByColumn {
    const Observation &z;
    const Timer &timer;
    const Text &book;
    const Trie &tr;
    Stats &st;
    int mode;
    array<int,3> levels;
    vector<U> seen;
    U last[82]{},flag[82]{},given[64]{};
    void walk(int v,int t,int a,int h){
        if((++st.nodes&1048575)==0)timer.check();
        seen[v]=1;
        if(t==levels[h]){
            tr.each(v,[&](int i){
                Key k{};
                for(int l=0;l<t;l++) {
                    int r=given[l];
                    k[book[i+l]]=2*(r+1)+flag[r];
                }
                st.hit[h].push_back({k,i});
            });
            if(++h==3 || levels[h-1]==levels[h])return;
        }
        int x=z.x[t][a],old=last[x];
        int u=tr.edge(v,old?t+1-old:0);
        if(!u)return;
        given[t]=x;last[x]=t+1;
        if(old) walk(u,t+1,a+flag[x],h);
        else if(mode<2) {flag[x]=mode;walk(u,t+1,a+mode,h);}
        else for(int f:{0,1}) {flag[x]=f;walk(u,t+1,a+f,h);}
        last[x]=old;
    }
    void count_first(int v,int t){
        if(t==levels[2]){st.first[t]+=tr.nodes[v].count;return;}
        for(int u=tr.nodes[v].child;u;u=tr.nodes[u].sibling)
            if(!seen[u]) st.first[t]+=tr.nodes[u].count;
            else count_first(u,t+1);
    }
    void run(){walk(0,0,0,0);count_first(0,0);}
};
struct Join {
    set<pair<int,int>> pairs;
    I ways=0;
};
struct Cell {
    string tag;
    I stop;
    int orient;
    Text y[2];
    array<int,3> levels[2];
    void read(int n){
        cin>>tag>>stop>>orient;
        for(int p=0;p<2;p++){
            for(auto &k:levels[p]) cin>>k;
            for(int i=0,x;i<n;i++){cin>>x;assert(x>=0&&x<82);y[p].push_back(x);}
            assert(levels[p][0]>0 && levels[p][0]<levels[p][1] &&
                   levels[p][1]<levels[p][2] && levels[p][2]==n);
        }
        assert(cin);
    }
};
struct Book {
    Text book;
    vector<int> starts;
    shared_ptr<Trie> tri;
    void read(int n,bool alt) {
        int length,num;cin>>length>>num;
        book.resize(length);starts.resize(num);
        for(auto &c:book){int x;cin>>x;assert(x>=0&&x<30);c=x;}
        for(auto &v:starts){cin>>v;assert(v>=0&&v+n<=length);}
        assert(cin);
        if(alt){
            tri=make_shared<Trie>(Text{},29,n);
            tri->link.assign(length,-1);
            tri->nodes.reserve(1+n*num);
            for(int i:starts) tri->add(book,i);
        }
    }
};
// Fingerprints supplement exact comparison of sorted support logs in Python.
void log_list(List &x,ostream &out){
    sort(x.begin(),x.end(),[](auto &a,auto &b){return tie(a.off,a.key)<tie(b.off,b.key);});
    int prev=-1;I count=0;
    Bits sig=0;
    for(auto &a:x){
        if(a.off!=prev){++count;prev=a.off;}
        sig=sig*1000003+a.off;
        for(auto v:a.key)sig=sig*1000003+v;
    }
    out<<' '<<count<<' '<<x.size()<<' '<<sig;
}
bool overlay(const Key &a,const Key &b) {
    U owner[83]={};Key seen{};
    for(auto *table:{&a,&b}) for(int i=0;i<30;i++) if(int v=(*table)[i]){
        if(seen[i] && seen[i]!=v)return false;
        int x=v>>1;
        if(owner[x] && owner[x]!=i+1)return false;
        owner[x]=i+1;seen[i]=v;
    }
    return true;
}
void solve(bool alt,const Book books[2],const Cell &c,const Stream &q,const Timer &timer,ostream &log){
    auto start=seconds();
    Stats st[2][3]{};
    for(int p:{0,1}){
        auto &b=books[p];
        Observation z(q,c.orient,c.y[p]);
        if(alt) for(int m:{0,1,2}) {
            ByColumn checker{z,timer,b.book,*b.tri,st[p][m],m,c.levels[p],vector<U>(b.tri->nodes.size())};
            checker.run();
        }else{
            ByLetter solver(z,timer);
            for(int m:{0,1,2})solver.run(b.book,b.starts,c.levels[p],m,st[p][m]);
        }
    }
    set<pair<int,int>> trials;
    for(int m:{0,1,2}){
        cout<<c.tag<<' '<<m;
        for(int p:{0,1}){
            auto &s=st[p][m];
            cout<<' '<<s.nodes<<' '<<s.screened<<' '<<s.pair_checks<<' '<<s.step_rejects;
            for(auto k:s.first)cout<<' '<<k;
            for(int h=0;h<3;h++){
                auto &list=s.hit[h];
                log_list(list,cout);
                int prior=-1;
                log<<c.tag<<' '<<m<<' '<<p<<' '<<h;
                for(auto &a:list){
                    if(a.off!=prior)log<<' '<<(prior=a.off);
                    print_check(&books[p].book[a.off],c.levels[p][h],a.key,c.stop,c.orient,c.y[p]);
                }
                log<<'\n';
            }
        }
        for(int h=0;h<3;h++){
            auto &left=st[0][m].hit[h], &right=st[1][m].hit[h];
            Join j;
            auto pair_check=[&](const Hit &a,const Hit &b){
                trials.emplace(a.off,b.off);
                if(trials.size()>2000000) throw runtime_error("join cap");
                if(alt && !overlay(a.key,b.key))return false;
                assert(mergeable(a.key,b.key));
                j.pairs.emplace(a.off,b.off);j.ways++;
                return false;
            };
            // Count all distinct input pairs inspected, even for the index.
            set<int> l,r;
            for(auto &a:left) l.insert(a.off);
            for(auto &b:right) r.insert(b.off);
            if(l.size()*r.size()>2000000) throw runtime_error("join cap");
            for(int a:l)for(int b:r)trials.emplace(a,b);
            if(trials.size()>2000000)throw runtime_error("join cap");
            if(alt){
                for(auto &a:left)for(auto &b:right)pair_check(a,b);
            }else if(!left.empty()&&!right.empty()){
                Directory index(right);
                for(auto &a:left)index.query(a,[&](auto &b){return pair_check(a,b);});
            }
            cout<<' '<<j.pairs.size()<<' '<<j.ways;
            log<<c.tag<<' '<<m<<" 2 "<<h;
            for(auto [i,k]:j.pairs)log<<' '<<i<<','<<k;
            log<<'\n';
        }
        cout<<' '<<trials.size()<<' '<<seconds()-start<<'\n';
    }
    timer.check();
}
#ifndef W823_LIB
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==4);
    bool alt=string(argv[1])=="B";
    Timer timer{stod(argv[2])};
    ofstream log(argv[3]);assert(log);
    int n,nc,same;
    map<I,Stream> streams;
    while(cin>>n>>nc>>same){
        assert(n>=3&&n<=64);
        Book books[2];
        books[0].read(n,alt);
        if(!same) books[1].read(n,alt);
        else books[1]=books[0];
        for(int i=0;i<nc;i++){
            Cell c;c.read(n);
            streams.try_emplace(c.stop,alt,c.stop,64);
            solve(alt,books,c,streams.at(c.stop),timer,log);
        }
    }
    assert(cin.eof()&&log);
    cerr<<"cpu "<<seconds()<<"\n";
}
#endif
