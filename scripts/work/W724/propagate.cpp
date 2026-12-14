#include "physical.hpp"
using namespace physical;
using Times=vector<Slice>;
using Allowed=array<U,83>;
U get(const Slice& s,int j){
    int i=j-s.lo;
    return i<0 || i>=int(s.bits.size())?0:s.bits[i];
}
void append(Slice& s,int j,U val){
    if(j>=s.lo && j<s.lo+int(s.bits.size())) s.bits[j-s.lo]|=val;
    else assert(!val);
}
long long auditCount=0;
// On each sweep require a time to support every continuation first.
// Then restrict to states reachable under the current count domains.
// Use actual glyph lookup, including holds, instead of rank runs.
bool narrow(const Tree& tree,const Deck& bank,Allowed& base,Times& reached,int& failed,int K=0,U enabled=fill83,bool cached=false,
            vector<Allowed>* pairRows=nullptr,const List* previous=nullptr){
    Allowed flat=base;
    if(K) for(int r=1;r<=82;r++) for(int off=1;off<=K;off++) flat[r]|=base[r]<<off;
    vector<Allowed> old;
    if(pairRows) old=*pairRows;
    for(int pass:{-1,1}){
        for(int k=1;k<int(tree.a.size());k++){
            int i=pass==1?k:int(tree.a.size())-k;
            const auto& edge=tree.a[i];
            if(edge.kids.empty()) continue;
            int row=previous?previous->at(i):0;
            auto& d=pairRows && row>=0?pairRows->at(row):base;
            auto& frozen=pairRows && row>=0?old.at(row):flat;
            Slice& p=reached[edge.parent];
            Slice& q=reached[i];
            Slice next=q;
            for(U& v:next.bits) v=0;
            int only=0;
            U possible=0;
            for(int j=p.lo;j<p.lo+int(p.bits.size());j++){
                U kept=0;
                for(U word=get(p,j);word;word&=word-1){
                    int off=first(word),t=(j%turns)*82+off;
                    int r=tree.m.warm[t][edge.y];
                    assert(bank[r]);
                    if(!cached){
                        auto cards=moveCards(edge.before,tree.m.warm[t]);
                        assert(r==where(cards,edge.card));
                    }
                    U allowed=frozen[r]&((get(q,j)>>off)|(get(q,j+1)<<(82-off)));
                    if(!allowed) continue;
                    if(!only) only=r;
                    if(only!=r) only=-1;
                    possible|=allowed;
                    kept|=U(1)<<off;
                    append(next,j,(allowed<<off)&fill82);
                    append(next,j+1,allowed>>(82-off));
                }
                if(pass<0) p.bits[j-p.lo]=kept;
            }
            if(!possible){failed=i;return false;}
            if(pass>0){
                q=std::move(next);
                U values=possible;
                for(int off=1;off<=K;off++) possible|=values>>off;
                if(row>=0 && only>0 && (enabled>>only&1) && (d[only]&possible)!=d[only]){
                    if(!cached) p.each([&](int t){auditCount+=tree.audit(i,t,only,bank);});
                    d[only]&=possible;
                    if(!d[only]){failed=i;return false;}
                }
            }
        }
    }
    return true;
}
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto list=settings();
    ifstream f("generated/work_W724/residual.log");
    string line;
    int id,t,kind,n=0;
    while(f>>id>>t>>kind){
        getline(f,line);
        if(kind) continue;
        if(seconds()>deadline) return 2;
        auto& s=list.at(id);
        const Machine& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        Tree tree(m,s.id,wires);
        tree.back(bank);
        assert(tree.roots()==s.times);
        Proof p(tree,t,t);
        Allowed d;d.fill(fill83);
        int failed=0,sweeps=0;
        while(!failed){
            sweeps++;
            auto prev=d;
            if(!narrow(tree,bank,d,p.arrival,failed) || d==prev) break;
        }
        cout<<id<<' '<<t<<' '<<sweeps<<' '<<failed<<' '<<tree.a[failed].panels
            <<' '<<tree.a[failed].depth<<'\n';
        n++;
    }
    assert(n==57);
    cout<<"cpu "<<seconds()<<" checks "<<auditCount<<endl;
}
