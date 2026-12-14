// Parameter plane x=a,y=p*b. Enumerate every cell once where it opens
// at its left end. Classify just above the lower line, just to the right.
#include "region.hpp"
#include <numeric>
using namespace report;
using LL=long long;
constexpr int G=16807;
struct Line {LL slope,offset;int low;}; // y=offset-slope*x
std::vector<Line> lines;
std::vector<Perm> perms;
Perm d9,unit;
int want[9];
struct Corner {
    LL n,d;
    Line bottom;
    bool high(const Line& line)const{
        LL v=(bottom.offset-line.offset)*d+(line.slope-bottom.slope)*n;
        if(v!=0) return v>0;
        return line.slope>=bottom.slope;
    }
};
void read(Num h,int inv,int k,int size,const Perm& bank){
    for(int dk=0;dk<2;dk++) for(int f:{1,3}) for(int m=0;m<9;m++){
        auto deck=dk?perms[0]:d9;
        int idx=f,pt[256],missing=-1;
        for(;idx<int(data[m].size());idx++){
            int r=std::find(deck.begin(),deck.end(),data[m][idx])-deck.begin();
            int b=bank[r];
            if(b==0){missing=r;break;}
            pt[idx-f]=b;
            const auto& q=perms[b];
            auto old=deck;
            if(inv) for(int j=0;j<83;j++) deck[q[j]]=old[j];
            else for(int j=0;j<83;j++) deck[j]=old[q[j]];
        }
        result(h,inv,k,size,dk,f,m,idx-f,missing,pt);
    }
}
void evaluate(Corner c){
    // Nine c0 constraints before materializing any rows.
    for(int j=0;j<9;j++)
        if(lines[j].low+int(c.high(lines[j]))!=want[j]) return;
    if(!c.high({0,0,0})||c.high({P,P,0})) return;
    Num h=0;
    for(int k=0;k<=horizon;k++){
        auto& deck=perms[k];
        deck=unit;
        for(int i=82;i>0;i--){
            int z=k*82+82-i;
            const Line& l=lines[z];
            bool b=c.high(l);
            if(b) h^=hash(z+1);
            std::swap(deck[i],deck[l.low+b]);
            if(!k&&i==74) d9=deck;
        }
    }
    enter(perms[0],h);
    if(control&&h!=selected) return;
    for(int inv=0;inv<2;inv++){
        // Each earlier occurrence displaces the later row for this reader.
        Perm bank{};
        int count=0,last=-1,k;
        for(k=1;k<=horizon;k++){
            const auto& q=perms[k];
            int top=inv?std::find(q.begin(),q.end(),0)-q.begin():q[0];
            if(top==last) break;
            if(k==1){
                if(!top) break;
                last=top;
            }
            if(top){
                count+=!bank[top];
                bank[top]=k;
            }
            if(count>37) break;
            cut(inv,k,count);
            read(h,inv,k,count,bank);
        }
        cap+=k>horizon;
        maxrows=std::max(maxrows,std::min(k,horizon));
    }
}
int main(int argc,char**argv){
    init(argc,argv);
    assert(horizon<=255);
    std::iota(unit.begin(),unit.end(),0);
    Perm d=unit;
    for(int i=0;i<9;i++){
        int pos=std::find(d.begin(),d.end(),data[8-i][0])-d.begin();
        assert(pos<=82-i);
        want[i]=pos;
        std::swap(d[82-i],d[pos]);
    }
    LL inv=1,g=G;
    for(int t=P-2;t;t>>=1,g=g*g%P) if(t&1) inv=inv*g%P;
    LL v=S;
    perms.resize(horizon+1);
    for(int k=0;k<=horizon;k++){
        if(k) for(int i=0;i<stride;i++) v=v*inv%P;
        LL u=v;
        for(int i=82;i>0;i--){
            u=u*G%P;
            lines.push_back({u,P-i*u%P,int(i*u/P)});
        }
    }
    // All candidate lower edges. At the left wall of the triangle
    // or when a lower line passes below another, a face is born.
    std::vector<Line> all=lines;
    all.push_back({0,0,0});
    std::sort(all.begin(),all.end(),[](auto a,auto b){return a.slope<b.slope;});
    for(int i=0;i<int(all.size());i++){
        auto a=all[i];
        evaluate({0,1,a});
        std::vector<std::pair<LL,LL>> events;
        for(int j=0;j<i;j++){
            auto b=all[j];
            LL n=a.offset-b.offset,d=a.slope-b.slope;
            assert(d>0);
            if(n<=0||n>=d) continue;
            LL y=a.offset*d-a.slope*n;
            if(y<=0||y>=P*(d-n)) continue;
            // Keep each multiple intersection once on this lower line.
            Corner point{n,d,a};
            bool ok=true;
            for(int z=0;z<9;z++)
                if(lines[z].low+int(point.high(lines[z]))!=want[z]){ok=false;break;}
            if(ok) events.emplace_back(n,d);
        }
        std::sort(events.begin(),events.end(),[](auto x,auto y){
            return x.first*y.second<y.first*x.second;
        });
        LL pn=0,pd=1;
        for(auto [n,d]:events){
            if(n*pd!=pn*d) evaluate({n,d,a});
            pn=n;pd=d;
        }
    }
    finish();
}
