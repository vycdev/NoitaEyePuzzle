#include "search.hpp"
#include <random>

// Tiny physical reference. Construct glyphs from the unshuffled
// coordinates; then enumerate every count function on the reader set.
using Table=array<int,83>;
int period(const vector<Interval>& tape){
    Wire d(tape.size()+1);
    iota(d.begin(),d.end(),0);
    Wire base=d;
    int n=0;
    do{
        for(auto [i,j]:tape) if(j) swap(d[i],d[j]);
        n+=tape.size();
    }while(d!=base);
    return n;
}
Wire glyphs(const Wire& coords,int n){
    Wire d(n),w;
    iota(d.begin(),d.end(),0);
    for(int x:coords){w.push_back(d[x]);swap(d[0],d[x]);}
    return w;
}
bool exhaustive(const vector<Wire>& rows,const vector<Interval>& tape,int t,const Wire& bank){
    Wire d(tape.size()+1);
    iota(d.begin(),d.end(),0);
    auto step=[&](Wire& state,int u){
        auto [i,j]=tape[u%tape.size()];
        if(j) swap(state[i],state[j]);
    };
    for(int u=0;u<t;u++) step(d,u);
    Table c; c.fill(-1);
    int n=1;
    for(size_t i=0;i<bank.size();i++) n*=d.size();
    bool yes=false;
    for(int code=0;code<n;code++){
        int z=code;
        for(int r:bank) {c[r]=z%d.size();z/=d.size();}
        bool valid=true;
        for(auto& row:rows){
            Wire a=d;
            int k=t;
            for(int y:row){
                int r=find(a.begin(),a.end(),y)-a.begin();
                if(c[r]<0){valid=false;break;}
                swap(a[0],a[r]);
                for(int j=0;j<c[r];j++) step(a,k++);
            }
            if(!valid) break;
        }
        yes|=valid;
    }
    return yes;
}

void tiny(){
    int pairs=0,all=0,hist=0,yes=0,arc=0,branches=0,jumps=0,hits=0;
    for(int dr:{1,-1}){
        vector<Interval> tape={{3,1},{2,1},{1,0}};
        if(dr<0) reverse(tape.begin(),tape.end());
        Orbit orbit(tape,period(tape));
        for(auto bank:vector<Wire>{{1},{1,2},{1,3},{2,3}}){
            Blocks b;
            for(int i=0;i<4;i++){
                b[i].assign(1,0);
                for(int t=0;t<orbit.P;t++)
                    if(count(bank.begin(),bank.end(),orbit.rank(i,t))) b[i][0]|=Word(1)<<t;
            }
            for(int z=0;z<729;z++){
                Packet packet;
                int u=z;
                for(int i=0;i<2;i++) for(int k=0;k<3;k++){
                    packet[i].push_back(1+u%3);u/=3;
                }
                pairs++;
                Problem q(orbit,packet,b);
                vector<Wire> rows={glyphs(packet[0],4),glyphs(packet[1],4)};
                Wire roots;
                for(int t=0;t<orbit.P;t++){
                    bool ex=exhaustive(rows,tape,t,bank);
                    bool history=member(q.good[0],t);
                    Search raw(q,orbit.fresh(),t,60);
                    assert(raw.run()==(ex?YES:NO));
                    all++; hist+=history; yes+=ex;
                    branches+=raw.branches;jumps+=raw.jumps;hits+=raw.hits;
                    if(history) roots.push_back(t);
                    if(history && !ex && hist-yes==1){
                        cout<<"history_only "<<dr<<' '<<z<<' '<<t;
                        for(int r:bank) cout<<' '<<r;
                        cout<<'\n';
                    }
                }
                for(auto [l,h]:clusters(roots)){
                    Bound bound(q,l,h);
                    bool ok=bound.prune();
                    for(int t=l;t<=h;t++){
                        bool expected=exhaustive(rows,tape,t,bank);
                        bool pass=ok && bound.has(t);
                        arc+=pass;
                        if(!pass) assert(!expected);
                        else assert(Search(q,bound.domain,t,60).run()==(expected?YES:NO));
                    }
                }
            }
        }
    }
    assert(hist>yes && yes && branches);
    cout<<"tiny "<<pairs<<' '<<all<<' '<<hist<<' '<<arc<<' '<<yes<<' '<<branches<<' '<<jumps<<' '<<hits<<endl;
}

int main(){
    tiny();
    Record rec;
    int n;cin>>n;assert(n==16);
    for(int dr:{1,-1}){
        Phase phase(rec,dr);
        Orbit orb(tapeOf(rec,dr),ticks);
        // read all plants in generator order in first direction loop
        static vector<Wire> cases;
        if(cases.empty()) for(int i=0;i<n;i++){
            int d,id,step,lo,w,t,L;
            cin>>d>>id>>step>>lo>>w>>t>>L;
            Wire row={d,id,step,lo,w,t,L};
            row.resize(7+83+9*(L+1+2*(id/2)));
            for(size_t k=7;k<row.size();k++) cin>>row[k];
            assert(cin);
            cases.push_back(row);
        }
        int solved=0,shortOk=0,branches=0;
        for(auto &row:cases) if(dr==row[0]){
            int id=row[1],step=row[2],lo=row[3],w=row[4],t=row[5],L=row[6];
            int len=L+1+2*(id/2);
            vector<Wire> lines;
            Domains supplied{};
            for(int r=0;r<=82;r++) supplied[r]=Wide(1)<<row[7+r];
            for(int i=0;i<9;i++){
                auto begin=row.begin()+90+i*len;
                lines.emplace_back(begin,begin+len);
            }
            auto packet=requests(rec,id,lines);
            auto b=phase.membership(lo,w,step);
            Problem q(orb,packet,b);
            assert(member(q.good[0],t));
            Bound bound(q,t,t);
            assert(bound.prune());
            for(int r=1;r<=82;r++) assert(bound.domain[r]&supplied[r]);
            Search check(q,supplied,t,100);
            assert(check.run()==YES && !check.branches);
            solved++;
            for(auto& a:packet) a.resize(4);
            Problem prefix(orb,packet,b);
            Bound small(prefix,t,t);
            assert(small.prune());
            Search trial(prefix,small.domain,t,100);
            Status s=trial.run();
            assert(s==YES || s==CAP);
            shortOk+=s==YES;branches+=trial.branches;
        }
        cout<<"plants "<<dr<<' '<<solved<<' '<<shortOk<<' '<<branches<<endl;
    }
    cout<<"cpu "<<cpu()<<endl;
}
