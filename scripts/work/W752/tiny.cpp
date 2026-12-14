#include "back.hpp"
#include "audit.hpp"
using namespace joint;
using Check=audit752::Audit;

// Independent toy tree, unrestricted time horizon and physical slot
// images. Terminal visits constrain the joint arrival at their parent.
void toyCheck(Check& check,const Problem& q,const Packet& packet,const vector<Interval>& tape,int l,int h){
    map<Wire,set<int>> kids;
    for(auto& line:packet){
        Wire prefix;
        for(int x:line){kids[prefix].insert(x);prefix.push_back(x);}
    }
    Wire deck={0,1,2,3};
    vector<Wire> positions;
    for(int t=0;t<=h+12;t++){
        Wire next(4);
        for(int i=0;i<4;i++)next[deck[i]]=i;
        positions.push_back(next);
        auto [a,b]=tape[t%3]; if(b)swap(deck[a],deck[b]);
    }
    map<Wire,int> labels;
    for(auto [prefix,requests]:kids){
        int n=prefix.size();
        physical::Slice valid(l,h+n*3);
        for(int t=l;t<=h+n*3;t++) for(int y:requests)
            if(positions[t][y]==3) valid.bits[t/82-valid.lo]&=~(Wide(1)<<(t%82));
        if(!n){check.grid[0].a[0].time=valid.bits;labels[prefix]=0;continue;}
        Wire prior=prefix;
        int y=prior.back();prior.pop_back();
        labels[prefix]=check.add(labels.at(prior),valid,[&](int t){return positions[t][y];});
    }
    check.bind(q,labels);
}
int main(int argc,char**){
    long long feasible=0,wraps=0,cycles=0;
    long long solo=0,groups=0,negative=0,passes=0,partial=0,leaves=0,branches=0,groupCuts=0;
    int invalid=0;
    for(int dr:{1,-1}){
        vector<Interval> tape={{3,1},{2,1},{1,0}};
        if(dr<0)reverse(tape.begin(),tape.end());
        Orbit orbit(tape,9);
        Blocks b;
        for(int i=0;i<4;i++){
            b[i].assign(1,0);
            for(int t=0;t<orbit.P;t++)
                if(orbit.rank(i,t)>0 && orbit.rank(i,t)<3)b[i][0]|=Word(1)<<t;
        }
        // Physical enumeration of all 4^5 cost assignments. At each
        // emission identify the card in a separate no-tape deck and
        // hold it there too. No trie or rank table in this oracle.
        vector<int> possible(81*81);
        auto move=[&](Wire& d,int n){auto [a,b]=tape[n%3]; if(b)swap(d[a],d[b]);};
        for(int t=0;t<9;t++)for(int k=0;k<1024;k++){
            Wire results;
            for(int word=0;word<16;word++){
                Wire d={0,1,2,3},plain=d;
                int at=0,a=0,z=0;
                while(at<t)move(d,at++);
                for(int pos=0;pos<4;pos++){
                    int b=1+((word>>pos)&1);
                    int y=find(plain.begin(),plain.end(),d[b])-plain.begin();
                    assert(y>0 && y<4);
                    z=3*z+y-1;
                    swap(d[0],d[b]);swap(plain[0],plain[y]);
                    int cost=((k>>(2*a))+(k>>(2*(2+b))))&3;
                    if(pos<3)while(cost--)move(d,at++);
                    a=b;
                }
                results.push_back(z);
            }
            for(int x:results)for(int y:results)possible[81*x+y]|=1<<t;
        }
        for(int x=0;x<81;x++)for(int y=0;y<81;y++){
            Packet packet;
            for(int n:{27,9,3,1}){
                packet[0].push_back(1+(x/n)%3);
                packet[1].push_back(1+(y/n)%3);
            }
            Problem q(orbit,packet,b);
            Wire starts;
            int bits=possible[x*81+y];
            for(int t=0;t<9;t++)if(member(q.good[0],t))starts.push_back(t);
            feasible+=bitcount(bits);
            assert(!(bits&~q.good[0][0]));
            auto verify=[&](int l,int h){
                bool ok=(span(l,h)&bits)!=0;
                if(l!=h){
                    groups++;
                    passes+=ok;
                    partial+=ok && ((span(l,h)&bits)!=span(l,h));
                }else solo++;
                if(argc>4){
                    back752::Back g(3,l,h,150);
                    toyCheck(g,q,packet,tape,l,h);g.prepare();
                    assert(g.decide(1536)==(ok?exists:impossible));
                    if(ok){
                        assert((bits>>g.path[0])&1);
                        for(int v=1;v<q.N;v++){
                            int b=orbit.rank(q.x[v],g.path[q.parent[v]]);
                            assert(b>0 && b<=2);
                        }
                    }else{
                        sum752::Add z(q,l,h,150);
                        bool expired=false;
                        assert(back752::check(z,g.proof,expired));
                        if(g.cuts){
                            auto shortProof=g.proof;
                            shortProof.pop_back();
                            sum752::Add e(q,l,h,150);
                            assert(!back752::check(e,shortProof,expired) && !expired);
                            invalid++;
                        }
                        if(l<h){negative++;groupCuts+=g.cuts;}
                        branches+=g.cuts;leaves+=g.leaves;
                    }
                    if(ok){
                        cycles+=sum752::potentials(q,g.path);
                        for(int v:q.edges)wraps+=g.path[q.parent[v]]/9!=g.path[v]/9;
                    }
                    return;
                }
                sum752::Add a(q,l,h,300);
                a.timeFirst=argc>1;
                a.fast=argc>3;
                if(argc>2)a.timeDepth=512;
                assert(a.runChecked()==(ok?exists:impossible));
                if(ok){
                    cycles+=sum752::potentials(q,a.path);
                    for(int v=1;v<q.N;v++){
                        int p=q.parent[v];
                        int b=orbit.rank(q.x[v],a.path[p]);
                        assert(b==1 || b==2);
                        if(!q.good[v].empty())wraps+=a.path[p]/9!=a.path[v]/9;
                    }
                    assert(a.path[0]>=l && a.path[0]<=h && (bits>>a.path[0]&1));
                    return;
                }
                Check c(3,l,h,300);
                toyCheck(c,q,packet,tape,l,h);
                assert(c.check(a.proof));
                Check inc=c;
                inc.cuts=inc.leaves=0;
                inc.sparse=a.fast;
                assert(inc.incremental(a.proof) && inc.leaves==c.leaves);
                leaves+=c.leaves;branches+=c.cuts;
                if(l<h){negative++;groupCuts+=c.cuts;}
                if(a.splits){
                    Check bad(3,l,h,300);
                    toyCheck(bad,q,packet,tape,l,h);
                    a.proof.pop_back();
                    assert(!bad.check(a.proof));

                    Check reject(3,l,h,300);
                    toyCheck(reject,q,packet,tape,l,h);
                    reject.sparse=a.fast;
                    assert(!reject.incremental(a.proof));
                    invalid++;
                }
            };
            for(int t:starts)verify(t,t);
            for(auto [l,h]:clusters(starts))if(l<h)verify(l,h);
        }
    }
    assert(groups && negative && partial && passes && invalid && leaves==branches+negative+solo-feasible && wraps && cycles && solo==45072);
    cout<<"total 118098 feasible "<<feasible<<" wraps "<<wraps<<" cycles "<<cycles<<" single "<<solo<<" multiple "<<groups<<" multiple_yes "<<passes
        <<" mixed "<<partial<<" multiple_no "<<negative<<" group_splits "<<groupCuts
        <<" negative_splits "<<branches<<" checked_leaves "<<leaves
        <<" truncated_proofs_refused "<<invalid<<" cpu "<<cpu()<<endl;
}
