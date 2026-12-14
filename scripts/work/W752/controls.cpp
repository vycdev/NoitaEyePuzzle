#include "back.hpp"
#include "audit.hpp"
using namespace sum752;
void plants(Record& rec,int times){
    int n;cin>>n;assert(n==16);
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine plus(1),minus(-1);
    cout<<"packet direction frame_id events zero full wraps cycle_rank short_splits cpu"<<endl;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,t,L;cin>>dr>>id>>step>>lo>>t>>L;
        Wire c(pairs);for(int& x:c) cin>>x;
        vector<Wire> lines(9,Wire(L+1+2*(id/2)));
        for(auto& line:lines)for(int& x:line)cin>>x;
        assert(cin);
        auto pkt=requests(rec,id,lines);
        auto b=(dr==1?pos:neg).membership(lo,37,step);
        auto bank=physical::Setting{dr,step,lo,id,{}}.bank();
        auto& m=dr==1?plus:minus;
        auto& orbit=dr==1?fw:bw;
        Problem q(orbit,pkt,b);
        assert(member(q.good[0],t));
        Add a(q,t,t,180);
        a.fast=times>=3;
        assert(a.close());
        Wire path(q.N),rank(q.N);
        path[0]=t;
        for(int v:q.edges){
            int p=q.parent[v];
            int r=rank[v]=orbit.rank(q.x[v],path[p]);
            int k=rank[p]*B+r;
            path[v]=path[p]+c[k];
            assert(a.has(v,r,path[v]) && (a.domain[k]>>c[k]&1));
        }
        auto cycles=potentials(q,path);
        auto z=forward(q,path,m,id,lines,bank);
        assert(z.full && z.zero && z.wraps==9 && cycles>0);
        physical::Tree tr(m,id,lines);tr.back(bank);
        audit752::Audit audit(82,t,t,180);
        audit.physicalTree(tr,t,t,bank);
        for(int k=0;k<pairs;k++)audit.counts[k]=Wide(1)<<c[k];
        assert(audit.possible());
        for(auto& line:lines)line.resize(9+1+2*(id/2));
        Problem prefix(orbit,requests(rec,id,lines),b);
        if(times>=4){
            back752::Back g(82,t,t,180);
            g.physicalTree(tr,t,t,bank);g.bind(q,tr);
            g.prepare();assert(g.settle(-1,-1));
            // Follow only the side containing the supplied physical time.
            for(int j=0;j<20;j++){
                auto [at,cut]=g.pick();
                if(at<0)break;
                auto& node=g.grid[at];
                bool left=path[g.original[at]]<=cut;
                for(auto& row:node.a)for(int turn=0;turn<int(row.time.size());turn++){
                    int keep=clamp(cut+1-82*(node.base+turn),0,82);
                    Wide low=(Wide(1)<<keep)-1;
                    row.time[turn]&=left?low:~low;
                }
                assert(g.settle(at,-1));
                for(int v:q.edges){
                    int k=rank[q.parent[v]]*83+rank[v];
                    assert(g.counts[k]>>c[k]&1);
                    auto& grid=g.grid[g.index[v]];
                    bool ok=false;
                    for(auto& row:grid.a)if(row.reader==rank[v])
                        ok|=bool(row.time.at(path[v]/82-grid.base)>>(path[v]%82)&1);
                    assert(ok);
                }
            }
            // With fixed costs, even all the remaining times are unique.
            for(int k=0;k<pairs;k++)g.counts[k]=Wide(1)<<c[k];
            g.mat.clear();g.ids.clear();
            assert(g.decide(0)==exists && g.path==path);
            assert(forward(q,g.path,m,id,tr.rows,bank).events==z.events);
            cout<<i<<' '<<dr<<' '<<id<<' '<<z.events<<' '<<z.zero<<' '<<z.full<<' '<<z.wraps<<' '<<cycles<<" -1 "<<cpu()<<endl;
            continue;
        }
        Add s(prefix,t,t,cpu()+8,20000);
        s.timeFirst=times;
        s.fast=a.fast;
        if(times>=2)s.timeDepth=512;
        auto status=s.runChecked();
        if(status!=exists)cerr<<"prefix "<<i<<" status "<<status<<" cuts "<<s.splits<<" cpu "<<cpu()<<endl;
        assert(status==exists);
        potentials(prefix,s.path);
        forward(prefix,s.path,m,id,lines,bank);
        cout<<i<<' '<<dr<<' '<<id<<' '<<z.events<<' '<<z.zero<<' '<<z.full<<' '<<z.wraps<<' '<<cycles<<' '<<s.splits<<' '<<cpu()<<endl;
    }
}
// Force the three zero edges (0,e),(0,s),(a,e). Requiring both
// e and s immediately after a forces (0,a)=0. One more tick makes
// the last visit of the fourth branch possible, but zero cannot.
void rectangles(Record& rec,bool fast){
    long long cases=0,steps=0,audits=0;
    for(int dr:{1,-1}){
        physical::Machine m(dr);
        Orbit o(tapeOf(rec,dr),ticks);
        Phase phase(rec,dr);
        for(int id=0;id<4;id++){
            physical::Setting setting{};
            int t=ticks-1-id,e=0,r=0;
            for(;t>=ticks-82 && !e;--t){
                for(int step=1;step<=40 && !e;step++)for(int lo=1;lo<=82 && !e;lo++){
                    setting={dr,step,lo,id,{}};
                    auto bank=setting.bank();
                    const auto& moves=m.image[t%82];
                    for(int i=1;i<=82;i++)if(bank[i] && !bank[moves[1][i]]){
                        int d=1;
                        while(d<=82 && !bank[moves[d][i]])d++;
                        if(d==83){e=i;r=moves[1][i];break;}
                    }
                }
            }
            t++;assert(e && r);
            auto bank=setting.bank();
            Wire readers;
            for(int i=1;i<=82;i++)if(bank[i] && i!=e)readers.push_back(i);
            int a=readers[0],s=readers[1];
            assert(!bank[r] && m.image[t%82][1][r]==e);
            vector<Wire> lines;
            Wire table(pairs);
            for(int i=0;i<pairs;i++)table[i]=(i*13+17)%83;
            table[e]=table[s]=table[a]=table[a*B+e]=0;
            table[a*B+s]=1;
            for(int j=0;j<9;j++){
                Wire line={m.deal[74+j]};
                if(id/2){line.push_back(66);line.push_back(5);}
                auto d=physical::moveCards(m.start(id,line),m.warm[t]);
                Wire head=j==0?Wire{e,e}:j==1?Wire{s,e}:j==2?Wire{a,e,e}:
                          j==3?Wire{a,s,e}:Wire{readers[j]};
                int time=t,prev=0;
                for(int i=0;i<116;i++){
                    int b=i<int(head.size())?head[i]:readers[(7*i+j)%36];
                    line.push_back(d[b]);swap(d[0],d[b]);
                    int k=table[prev*B+b];
                    d=physical::moveCards(d,m.image[time%82][k]);time+=k;
                    prev=b;
                }
                lines.push_back(line);
            }
            Problem q(o,requests(rec,id,lines),phase.membership(setting.lo,37,setting.step));
            assert(member(q.good[0],t));
            Wire path(q.N),used(q.N);
            path[0]=t;
            for(int v:q.edges){
                int p=q.parent[v];
                int b=used[v]=o.rank(q.x[v],path[p]);
                path[v]=path[p]+table[used[p]*B+b];
            }
            assert(forward(q,path,m,id,lines,bank).events==9*116);
            Solver pair(q,t,t,180);
            assert(pair.propagate());
            assert(pair.domain[e]==1 && pair.domain[s]==1 && pair.domain[a*B+e]==1);
            assert(!(pair.domain[a*B+s]&1));
            Add add(q,t,t,180);
            add.fast=fast;
            assert(add.runChecked()==impossible && add.byGraph && !add.splits);
            physical::Tree tr(m,id,lines);tr.back(bank);
            audit752::Audit check(82,t,t,180);
            check.physicalTree(tr,t,t,bank);
            assert(check.check(add.proof) && check.viaMatrix);
            check.leaves=0;check.sparse=fast;
            assert(check.incremental(add.proof));
            back752::Back test(82,t,t,180);
            test.physicalTree(tr,t,t,bank);
            test.bind(q,tr);test.prepare();
            assert(test.decide(0)==impossible);
            steps+=check.steps;audits+=check.audits;cases++;
        }
    }
    cout<<"rectangles "<<cases<<" steps "<<steps<<" audits "<<audits<<" cpu "<<cpu()<<endl;
}
int main(int argc,char**){
    Record rec;
    rectangles(rec,argc>3);
    plants(rec,argc-1);
}
