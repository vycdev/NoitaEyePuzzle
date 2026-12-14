#include "domain.hpp"
#include "physical.hpp"
#include <unordered_map>

// Never export any schedule or suffix binding. Only existence counts.
using Hist=unordered_map<int,Wide>;
constexpr int mod[5]={1,83,6889,571787,47458321};
array<int,4> project(const Problem& q,int l,int h){
    Bound b(q,l,h);
    Wire fixed(q.N);
    Hist allowed[4];
    for(int v:q.edges){
        int p=q.parent[v];
        int r=q.a.rank(q.x[v],b.times[p][0].first);
        Wide options=0;
        for(auto [lo,hi]:b.times[p]){
            for(int t=lo;t<=hi;t++){
                if(q.a.rank(q.x[v],t)!=r){r=0;break;}
                options|=q.allowed(v,t);
            }
            if(!r) break;
        }
        if(!r) continue;
        fixed[v]=r;
        int word=0,at=v;
        for(int k=0;k<4;k++){
            if(at && !fixed[at]) break;
            word+=fixed[at]*mod[k];
            auto [it,initial]=allowed[k].emplace(word,options);
            if(!initial) it->second&=options;
            at=q.parent[at];
        }
    }
    array<int,4> counts{};
    for(int k=0;k<4;k++) for(auto [word,options]:allowed[k]) counts[k]+=!options;
    return counts;
}
Word mix(Word seed){
    Word n=seed+0x9e3779b97f4a7c15ULL;
    n=(n^(n>>30))*0xbf58476d1ce4e5b9ULL;
    n=(n^(n>>27))*0x94d049bb133111ebULL;
    return n^(n>>31);
}
int pick(Wide options,int trial,Word seed){
    if(trial==0) return lowbit(options);
    if(trial==1) return physical::last(options);
    int n=bitcount(options);
    Word u=mix(seed);
    while(u<(-Word(n))%n) u=mix(u);
    int ordinal=trial==2?n/2:int(u%n);
    while(ordinal--) options&=options-1;
    return lowbit(options);
}
struct Suffix{
    const Problem& q;
    Wire time,word;
    int spent=0;
    explicit Suffix(const Problem& p):q(p),time(q.N),word(q.N){}
    bool trial(int L,int t,int i,int sample,bool reuse){
        time[0]=t;
        unordered_map<int,int> earlier;
        earlier.reserve(256);
        for(int v:q.edges){
            int p=q.parent[v],u=time[p], r=q.a.rank(q.x[v],u);
            Wide options=q.allowed(v,u);
            assert(options);
            int w=word[v]=(Word(word[p])*83+r)%mod[L];
            int k=pick(options,sample,724ULL^Word(t)<<20^Word(i)<<40^Word(sample)<<12^Word(v));
            auto [it,newKey]=earlier.emplace(w,k);
            spent++;
            if(!newKey){
                if(reuse) k=it->second;
                if(k!=it->second || !(options>>k&1)) return false;
            }
            time[v]=u+k;
        }
        return true;
    }
    // Fresh physical forward replay on each complete panel. Group visits
    // using tuples instead of the modular integer representation.
    int verify(const physical::Machine& m,const physical::Rows& wires,
               int id,const physical::Deck& bank,int L,int t)const{
        int frame=1+2*(id/2);
        map<array<int,4>,int> check;
        int total=0;
        for(auto& line:wires){
            auto d=physical::moveCards(m.start(id,line),m.warm[t]);
            int u=t,p=0;
            array<int,4> key{};
            for(int j=frame;j<int(line.size());j++){
                int rank=physical::where(d,line[j]);
                assert(bank[rank] && d[rank]==line[j]);
                for(int z=L-1;z>=1;z--) key[z]=key[z-1];
                key[0]=rank;
                int v=-1;
                for(int x:q.tree.nodes[p].children)
                    if(m.warm[u%ticks][q.x[x]]==rank){assert(v<0);v=x;}
                assert(v>0 && u==time[p]);
                swap(d[0],d[rank]);
                if(j+1<int(line.size())){
                    int count=time[v]-u;
                    assert(0<=count && count<=82);
                    auto [it,first]=check.emplace(key,count);
                    assert(first || it->second==count);
                    d=physical::moveCards(d,m.image[u%82][count]);
                    u+=count;
                    total++;
                }
                p=v;
            }
        }
        assert(total>=int(q.edges.size()));
        return int(q.edges.size())-int(check.size());
    }
};
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forward(1),backward(-1);
    int id=0;
    bool found[5]{};
    for(auto &b:list){
        if(cpu()>deadline) return 2;
        auto& o=b.dr==1?fw:bw;
        auto& m=b.dr==1?forward:backward;
        auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
        auto read=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
        auto packet=requests(rec,b.id,rec.lines);
        Problem q(o,packet,bank);
        checkStarts(q,b.phases);
        int skipped[5]{},trials[5]{},spent=0,maxSpent=0;
        for(auto [l,h]:clusters(b.phases)){
            auto rejected=project(q,l,h);
            cout<<"run "<<id<<' '<<l<<' '<<h;
            for(int k:rejected) cout<<' '<<k;
            cout<<'\n';
            for(int t=l;t<=h;t++){
                Suffix s(q);
                for(int L=2;L<=4;L++) if(!found[L]){
                    if(rejected[L-1]){skipped[L]++;continue;}
                    for(int i=0;i<32;i++){
                        if(s.spent+int(q.edges.size())>96000) break;
                        trials[L]++;
                        if(s.trial(L,t,id,i/2,i%2)){
                            int repeats=s.verify(m,rec.lines,b.id,read,L,t);
                            cout<<"witness "<<L<<' '<<i/2<<' '<<i%2<<' '<<q.edges.size()<<' '<<repeats<<endl;
                            found[L]=true;
                            break;
                        }
                    }
                }
                maxSpent=max(maxSpent,s.spent);
                spent+=s.spent;
            }
        }
        cout<<"checked "<<id<<' '<<spent<<' '<<maxSpent;
        for(int k=2;k<=4;k++) cout<<' '<<skipped[k]<<' '<<trials[k];
        cout<<' '<<cpu()<<endl;
        id++;
    }
    cout<<"cpu "<<cpu()<<endl;
}
