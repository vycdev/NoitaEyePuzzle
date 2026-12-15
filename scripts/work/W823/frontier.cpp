#define W823_LIB
#include "decision.cpp"
struct Frontier{
    const Cell &c;
    const Book *b;
    Observation z[2];
    Timer &timer;
    int n,common=0;
    I probes=0,steps=0;
    set<pair<int,int>> pairs;
    Frontier(const Cell &c,const Book *b,const Stream &q,Timer &timer):c(c),b(b),z{
        Observation(q,c.orient,c.y[0]),Observation(q,c.orient,c.y[1])},timer(timer){
        n=c.y[0].size();
        while(common<n&&c.y[0][common]==c.y[1][common]) common++;
    }
    void check(int i,int j,const Key &k,int d){
        print_check(&b[0].book[i],d,k,c.stop,c.orient,c.y[0]);
        print_check(&b[1].book[j],d,k,c.stop,c.orient,c.y[1]);
    }
    void charge(int i,int j){
        pairs.emplace(i,j);
        if(pairs.size()>2000000)throw runtime_error("join cap");
    }
    // A enumerates full keys along each independently feasible text.
    // Index the right by compatible bindings.
    List collect(int p,int d){
        Stats s{};
        ByColumn search{z[p],timer,b[p].book,*b[p].tri,s,2,{d,d,d},
                        vector<U>(b[p].tri->nodes.size())};
        search.walk(0,0,0,0);
        steps+=s.nodes;
        return std::move(s.hit[0]);
    }
    // Collapse duplicate strings. For each distinct string, every letter
    // must use one of the recorded values. Check the intersection with
    // each left record before consulting the exact W714 directory.
    bool index_join(int d,const List &x,const List &y){
        struct Block{
            List entries;
            array<array<bool,166>,30> have{};
            vector<int> letters;
            unique_ptr<Directory> index;
            void add(const Hit &h){
                if(entries.empty())for(int c=0;c<30;c++) if(h.key[c])letters.push_back(c);
                if(!entries.empty() && entries[0].off!=h.off)return;
                entries.push_back(h);
                for(int c:letters)have[c][h.key[c]]=true;
            }
        };
        auto group=[&](const List &rows,int p,auto &groups){
            map<Text,int> dict;
            map<int,int> id;
            for(auto &hit:rows){
                if(!id.count(hit.off)){
                    auto w=b[p].book.begin()+hit.off;
                    int i=dict.emplace(Text(w,w+d),int(dict.size())).first->second;
                    id[hit.off]=i;
                }
                groups[id[hit.off]].add(hit);
            }
        };
        map<int,Block> left,right;
        group(x,0,left);group(y,1,right);
        for(auto &[i,l]:left){
            for(auto &[j,r]:right){
                bool ok=true;
                for(int c:l.letters)if(r.entries[0].key[c]){
                    bool share=false;
                    for(int v=2;v<166;v++)if(l.have[c][v]&&r.have[c][v]){share=true;break;}
                    if(!share){ok=false;break;}
                }
                if(!ok)continue;
                for(auto &a:l.entries){
                    bool possible=true;
                    for(int c:r.letters)if(a.key[c]&&!r.have[c][a.key[c]]){
                        possible=false;break;
                    }
                    if(!possible)continue;
                    if((++probes&255)==0)timer.check();
                    if(!r.index)r.index=make_unique<Directory>(r.entries);
                    if(r.index->query(a,[&](const Hit &other){
                        charge(a.off,other.off);
                        Key k=a.key;
                        for(int t=0;t<30;t++) k[t]=max(k[t],other.key[t]);
                        check(a.off,other.off,k,d);
                        return true;
                    }))return true;
                }
            }
        }
        return false;
    }
    // B computes local supports by interval sums. Test cross repeats
    // by common possible columns. Search both strings interleaved,
    // with an independent count per side and one actual key.
    Key key{};
    int owner[82]={},off[2]{};
    bool joint(int t,int a,int e,int d){
        if((++steps&1048575)==0)timer.check();
        if(t==2*d){check(off[0],off[1],key,d);return true;}
        int p=t&1;
        int letter=b[p].book[off[p]+t/2], col=z[p].x[t/2][p?e:a];
        if(owner[col] && owner[col]!=letter+1)return false;
        int old=key[letter];
        if(old && old/2!=col+1)return false;
        owner[col]=letter+1;
        bool found=false;
        for(int f=0;f<=1 && !found;++f)if(!old || (old&1)==f){
            key[letter]=2*(col+1)+f;
            found=joint(t+1,a+(1-p)*f,e+p*f,d);
        }
        key[letter]=old;
        if(!old)owner[col]=0;
        return found;
    }
    using Span=__uint128_t;
    struct Candidate{int off;array<Span,30> domain;};
    bool direct(int d,vector<int> supports[2]){
        vector<Candidate> v[2];
        for(int p:{0,1}){
            Span mask[64]={};
            for(int t=0;t<d;t++)for(int a=0;a<=t;a++)
                mask[t]|=Span(1)<<z[p].x[t][a];
            for(int i:supports[p]){
                Candidate row{i,{}};
                row.domain.fill(~Span(0));
                for(int t=0;t<d;t++)row.domain[b[p].book[i+t]]&=mask[t];
                v[p].push_back(row);
            }
        }
        for(auto &l:v[0]) for(auto &r:v[1]){
            ++probes;
            bool ok=true;
            for(int j=0;j<min(d,common);j++) if(b[0].book[l.off+j]!=b[1].book[r.off+j]){
                ok=false;break;
            }
            if(!ok || (d>common && b[0].book[l.off+common]==b[1].book[r.off+common]))continue;
            for(int j=0;j<d;j++){
                int a=b[0].book[l.off+j];
                if(!(l.domain[a]&r.domain[a])){ok=false;break;}
            }
            if(!ok)continue;
            charge(l.off,r.off);
            off[0]=l.off;off[1]=r.off;
            if(joint(0,0,0,d))return true;
        }
        return false;
    }
    void run(bool alt){
        cout<<c.tag;
        int best[2]={}, both=0;
        unique_ptr<ByLetter> local[2];
        if(alt)for(int p:{0,1})local[p]=make_unique<ByLetter>(z[p],timer);
        for(int d=n;d;d--){
            List keys[2];
            vector<int> ok[2];
            for(int p:{0,1}){
                if(alt){
                    Stats s{};
                    for(int i:b[p].starts){
                        local[p]->w=&b[p].book[i];
                        if(!local[p]->filter(d,s))continue;
                        List x;
                        local[p]->visit(i,0,0,d,x,s);
                        if(!x.empty())ok[p].push_back(i);
                    }
                    steps+=s.nodes;
                }else{
                    keys[p]=collect(p,d);
                    for(auto &a:keys[p])ok[p].push_back(a.off);
                    sort(ok[p].begin(),ok[p].end());
                    ok[p].erase(unique(ok[p].begin(),ok[p].end()),ok[p].end());
                }
                if(!best[p] && !ok[p].empty())best[p]=d;
            }
            timer.check();
            if(ok[0].empty()||ok[1].empty())continue;
            if(alt ? direct(d,ok):index_join(d,keys[0],keys[1])){both=d;break;}
        }
        cout<<' '<<best[0]<<' '<<best[1]<<' '<<both<<' '<<steps<<' '<<probes<<' '<<pairs.size()<<' '<<seconds()<<endl;
    }
};
int main(int argc,char **argv){
    assert(argc==2);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Timer timer{300};
    int n,nc,same;bool alt=string(argv[1])=="B";
    map<I,Stream> streams;
    while(cin>>n>>nc>>same){
        Book b[2];b[0].read(n,!alt);
        if(same)b[1]=b[0];else b[1].read(n,!alt);
        for(int k=0;k<nc;++k){
            Cell c;c.read(n);
            streams.try_emplace(c.stop,alt,c.stop,64);
            Frontier task(c,b,streams.at(c.stop),timer);
            task.run(alt);
        }
    }
    assert(cin.eof());
}
