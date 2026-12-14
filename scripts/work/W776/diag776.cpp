// W776 post-hoc diagnostic (no effect on the verdict): for every shared-history block, which
// reader of the c38..40 triple the two copied chains cannot share. Per window it checks the
// reader values each chain can read at each copy level for common values of
// r38, r39, r40, (r38,r39), (r39,r40), (r38,r40) and full triples, and counts blocks where
// the two chains request the same hold-only coordinate at each copy level.
// Usage: diag776 A B < payload
#define W776_NO_MAIN
#include "decide776.cpp"
#include <set>
int main(int argc,char** argv){
    PA=stoi(argv[1]); PB=stoi(argv[2]);
    Record rec; R=&rec;
    array<Packet,4> packets; vector<Tree> tries;
    for(int id=0;id<4;id++){
        for(int i=0;i<9;i++) packets[id][i]=coordinates(rec,rec.lines[i],1+2*(id/2),id%2,false);
        tries.emplace_back(packets[id],false);
    }
    // totals over windows: number of windows with a nonempty common set
    long win=0,c38=0,c39=0,c40=0,c3839=0,c3940=0,c3840=0,c3=0,sameX[3]={0,0,0};
    for(int dr:{1,-1}){
        Phase phase(rec,dr); Traj traj(dr);
        for(int step=1;step<=40;step++) for(int lo=1;lo<=82;lo++){
            auto b=phase.membership(lo,37,step);
            for(int id=0;id<4;id++){
                int f=1+2*(id/2);
                auto& pk=packets[id]; auto& tr=tries[id];
                if(!independent(pk,b)) continue;
                auto root=tr.evaluate(b);
                if(root.empty()) continue;
                vector<Mask> nm; evalAll(tr,b,nm);
                array<char,83> bank{}; for(int i=0;i<37;i++) bank[1+(lo-1+i*step)%82]=1;
                auto walk=[&](int p){ vector<int> out; int q=0; for(int x:pk[p]){ int nx=-1; for(int c:tr.nodes[q].children) if(tr.nodes[c].ask[0]==x){nx=c;break;} out.push_back(nx); q=nx; } return out; };
                auto pa=walk(PA),pb=walk(PB);
                int L=-1; while(L+1<int(min(pa.size(),pb.size())) && pa[L+1]==pb[L+1]) L++;
                int k40=40-f;
                for(int q=0;q<3;q++) sameX[q]+=tr.nodes[pa[k40-2+q]].ask[0]==tr.nodes[pb[k40-2+q]].ask[0];
                vector<long> starts; for(long t=0;t<long(ticks);t++) if(gget(nm[0],t)) starts.push_back(t);
                for(size_t c0=0;c0<starts.size();){
                    size_t c1=c0; while(c1+1<starts.size() && starts[c1+1]-starts[c0]<SPAN) c1++;
                    long W0=starts[c0]; int n=int(starts[c1]-W0)+41*82+1;
                    Chain CA=buildChain(tr,nm,b,pa,L,k40,W0,n,false,dr,&traj);
                    Chain CB=buildChain(tr,nm,b,pb,L,k40,W0,n,false,dr,&traj);
                    Triples TA=triples(CA,n,bank),TB=triples(CB,n,bank);
                    set<int> s38[2],s39[2],s40[2],s3839[2],s3940[2],s3840[2],s3[2];
                    for(int side=0;side<2;side++) for(auto& kv:(side?TB:TA).a38){
                        int k=kv.first,r38=k/(83*83),r39=(k/83)%83,r40=k%83;
                        s38[side].insert(r38);s39[side].insert(r39);s40[side].insert(r40);
                        s3839[side].insert(r38*83+r39);s3940[side].insert(r39*83+r40);s3840[side].insert(r38*83+r40);s3[side].insert(k);
                    }
                    auto inter=[](set<int>& a,set<int>& b){for(int x:a) if(b.count(x)) return true; return false;};
                    win++;
                    c38+=inter(s38[0],s38[1]);c39+=inter(s39[0],s39[1]);c40+=inter(s40[0],s40[1]);
                    c3839+=inter(s3839[0],s3839[1]);c3940+=inter(s3940[0],s3940[1]);c3840+=inter(s3840[0],s3840[1]);c3+=inter(s3[0],s3[1]);
                    c0=c1+1;
                }
            }
        }
    }
    cout<<"diag pair "<<PA<<' '<<PB<<" windows "<<win<<" common_r38 "<<c38<<" common_r39 "<<c39<<" common_r40 "<<c40
        <<" common_r38r39 "<<c3839<<" common_r39r40 "<<c3940<<" common_r38r40 "<<c3840<<" common_triple "<<c3
        <<" same_coordinate_blocks c38 "<<sameX[0]<<" c39 "<<sameX[1]<<" c40 "<<sameX[2]<<endl;
}
