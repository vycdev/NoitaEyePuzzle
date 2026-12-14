#include "joint.hpp"
#include "physical_check.hpp"
using namespace joint;
using replay745::Check;

// Independent toy tree, unrestricted time horizon and physical slot
// images. Terminal visits constrain the joint arrival at their parent.
void toyCheck(Check& check,const Packet& packet,const vector<Interval>& tape,int l,int h){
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
}
int main(int argc,char**){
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
        // Separate direct enumeration of action words. Reverse the warm
        // change of coordinates at each visit to identify the request.
        vector<int> possible(81*81);
        for(int t=0;t<9;t++)for(int k=0;k<4096;k++){
            set<int> lines;
            auto descend=[&](auto&& self,int depth,int a,int at,int word)->void{
                if(depth==4){lines.insert(word);return;}
                for(int r:{1,2}){
                    int y=1;
                    while(orbit.rank(y,at)!=r)++y;
                    int d=k>>(2*(a*2+r-1))&3;
                    self(self,depth+1,r,at+d,word*3+y-1);
                }
            };
            descend(descend,0,0,t,0);
            for(int x:lines)for(int y:lines)possible[81*x+y]|=1<<t;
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
            assert(!(bits&~q.good[0][0]));
            auto verify=[&](int l,int h){
                bool ok=(span(l,h)&bits)!=0;
                if(l!=h){
                    groups++;
                    passes+=ok;
                    partial+=ok && ((span(l,h)&bits)!=span(l,h));
                }else solo++;
                Solver a(q,l,h,300);
                assert(a.run(argc>1)==(ok?exists:impossible));
                if(ok){
                    assert(a.path[0]>=l && a.path[0]<=h && (bits>>a.path[0]&1));
                    return;
                }
                Check c(3,l,h,300);
                toyCheck(c,packet,tape,l,h);
                assert(c.cover(a.proof));
                leaves+=c.leaves;branches+=c.cuts;
                if(l<h){negative++;groupCuts+=c.cuts;}
                if(a.splits){
                    Check bad(3,l,h,300);
                    toyCheck(bad,packet,tape,l,h);
                    a.proof.pop_back();
                    assert(!bad.cover(a.proof));
                    invalid++;
                }
            };
            for(int t:starts)verify(t,t);
            for(auto [l,h]:clusters(starts))if(l<h)verify(l,h);
        }
    }
    assert(groups && negative && partial && passes && invalid && leaves==branches+negative+1500);
    cout<<"single "<<solo<<" multiple "<<groups<<" multiple_yes "<<passes
        <<" mixed "<<partial<<" multiple_no "<<negative<<" group_splits "<<groupCuts
        <<" negative_splits "<<branches<<" checked_leaves "<<leaves
        <<" truncated_proofs_refused "<<invalid<<" cpu "<<cpu()<<endl;
}
