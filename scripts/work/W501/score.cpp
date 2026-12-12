// Greedy scan and independent bit-map refit. Input supplied by source.py.
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
using Bits = unsigned __int128;
using Row = vector<int>;
struct Panel {
    Row x,free;
    vector<pair<int,int>> runs;
};
using Packet = array<Panel,9>;
constexpr double eps=1e-13;
double e[140][140],alt[140][140];
long double choose(int n,int k){
    if(k<0 || k>n) return 0;
    long double v=1;
    for(int i=1;i<=k;i++) v=v*(n-i+1)/i;
    return v;
}
void init(){
    for(int n=2;n<=136;n++) for(int k=2;k<=n;k++){
        // Uniform internal gap has P(D>=d) = C(n-d+1,k)/C(n,k).
        e[n][k]=(k-1)*(choose(n-2,k)-choose(n-9,k))/choose(n,k);
        for(int d=3;d<=9 && d<n;d++)
            alt[n][k]+=(n-d)*choose(n-d-1,k-2)/choose(n,k);
        if(abs(e[n][k]-alt[n][k])>eps) throw runtime_error("expectation");
    }
}
struct Score {
    int gaps=0,good=0;
    double expected=0;
    double value()const{return gaps?(good-expected)/gaps:-2;}
};
bool late=false;
struct Fit {
    Row ranks;
    Score train,held;
    double value()const{return ranks.size()==6 && held.gaps>=10?held.value():-2;}
};
struct Run {
    int n;
    array<Row,83> pos;
    Bits bitmap[83]={};
    Bits current=0;
    Row base;
    void add(int x){
        current |= bitmap[x];
        Row out;
        merge(base.begin(),base.end(),pos[x].begin(),pos[x].end(),back_inserter(out));
        base.swap(out);
    }
    void direct(int x,Score& s)const{
        auto &extra=pos[x];
        int k=base.size()+extra.size();
        if(k<2)return;
        s.gaps+=k-1;
        s.expected+=e[n][k];
        int last=-20;
        auto a=base.begin(),b=extra.begin();
        while(a!=base.end() || b!=extra.end()){
            int u=(b==extra.end() || (a!=base.end() && *a<*b))?*a++:*b++;
            s.good+= u-last>=3 && u-last<=9;
            last=u;
        }
    }
    void bits(int x,Score& s)const{
        auto b=current|bitmap[x];
        int k=__builtin_popcountll(b)+__builtin_popcountll(b>>64);
        if(k<2)return;
        s.gaps+=k-1;
        s.expected+=alt[n][k];
        // End points reached after crossing d-1 empty cells.
        Bits live=(b<<1)&~b;
        live=(live<<1)&~b;
        Bits endpoints=0;
        for(int d=3;d<=9;d++){
            live<<=1;
            endpoints|=live&b;
            live&=~b;
        }
        s.good+=__builtin_popcountll(endpoints)+__builtin_popcountll(endpoints>>64);
    }
};
template<bool replay>
Fit solve(const Packet& p){
    vector<Run> runs;
    runs.reserve(32);
    int cut=0;
    for(int i=0;i<9;i++){
        if(i==4)cut=runs.size();
        for(auto ab:p[i].runs){
            auto& seg=runs.emplace_back();
            seg.n=ab.second-ab.first;
            if(seg.n>128)throw runtime_error("bitmap length");
            for(int j=0;j<seg.n;j++){
                int x=p[i].x[ab.first+j];
                if(replay)seg.bitmap[x]|=Bits(1)<<j;
                else seg.pos[x].push_back(j);
            }
        }
    }
    Fit fit;
    bool used[83]={};
    for(int step=0;step<6;step++){
        int pick=-1;
        Score best;
        for(int x=0;x<83;x++)if(!used[x]){
            Score s;
            for(int j=0;j<cut;j++){
                if(replay)runs[j].bits(x,s);
                else runs[j].direct(x,s);
            }
            if(s.gaps>=(late && step<5?1:6) && (pick<0 || s.value()>best.value()+eps)){
                best=s;
                pick=x;
            }
        }
        if(pick<0)return fit;
        used[pick]=true;
        fit.ranks.push_back(pick);
        fit.train=best;
        for(auto& run:runs)run.add(pick);
    }
    for(int j=cut;j<(int)runs.size();j++){
        if(replay)runs[j].bits(fit.ranks[0],fit.held);
        else {
            // Scan positions literally, without a gap across boundaries.
            const auto& b=runs[j].base;
            if(b.size()<2)continue;
            fit.held.gaps+=b.size()-1;
            fit.held.expected+=e[runs[j].n][b.size()];
            for(size_t t=1;t<b.size();t++)
                fit.held.good+=b[t]-b[t-1]>=3 && b[t]-b[t-1]<=9;
        }
    }
    return fit;
}
bool same(Score a,Score b){
    return a.good==b.good && a.gaps==b.gaps && abs(a.expected-b.expected)<1e-11;
}
Fit supplied(const Packet& p,bool replay){
    Fit z;
    z.ranks={0,1,2,3,4,5};
    for(int j=0;j<9;j++)for(auto [l,r]:p[j].runs){
        auto &s=j<4?z.train:z.held;
        if(!replay){
            int k=0,last=l-100;
            for(int i=l;i<r;i++)if(p[j].x[i]<6){
                ++k;
                s.good+=i-last>=3 && i-last<=9;
                last=i;
            }
            s.gaps+=max(0,k-1);
            s.expected+=e[r-l][k];
        }else{
            Run a;
            a.n=r-l;
            for(int i=l;i<r;i++)if(p[j].x[i]<6)a.current|=Bits(1)<<(i-l);
            a.bits(0,s);
        }
    }
    if(z.train.gaps<6)z.ranks.clear();
    return z;
}
int main(int argc,char** argv){
    bool known=argc>1 && string(argv[1])=="known";
    late=argc>1 && string(argv[1])=="late";
    init();
    string name;
    int id,reps;
    cout<<setprecision(16);
    while(cin>>name>>id>>reps){
        int seeds[32];
        for(auto &x:seeds)cin>>x;
        seed_seq seed(begin(seeds),end(seeds));
        mt19937_64 gen(seed);
        Packet p;
        for(auto& line:p){
            int n,m; cin>>n;
            line.x.resize(n);
            for(auto& x:line.x)cin>>x;
            cin>>m;
            while(m--){
                int a,b;cin>>a>>b;
                line.runs.emplace_back(a,b);
                for(int j=a;j<b;j++)line.free.push_back(j);
            }
            if(!cin || adjacent_find(line.x.begin(),line.x.end())!=line.x.end())
                throw runtime_error("packet");
        }
        Packet base=p;
        long attempts=0;
        int worst=0,ge=0,valid=0,none=0;
        Fit obs;
        for(int z=0;z<=reps;z++){
            if(z)for(int j=0;j<9;j++){
                auto& row=p[j];
                Row idx=row.free;
                for(int t=1;;t++){
                    if(t>100000)throw runtime_error("cap");
                    attempts++;
                    worst=max(worst,t);
                    shuffle(idx.begin(),idx.end(),gen);
                    for(size_t k=0;k<idx.size();k++)row.x[row.free[k]]=base[j].x[idx[k]];
                    if(adjacent_find(row.x.begin(),row.x.end())==row.x.end())break;
                }
            }
            auto a=known?supplied(p,false):solve<false>(p),b=known?supplied(p,true):solve<true>(p);
            if(a.ranks!=b.ranks || !same(a.train,b.train) || !same(a.held,b.held))
                throw runtime_error("replay");
            if(!z)obs=a;
            else{
                ge+=a.value()+eps>=obs.value();
                valid+=a.value()>-2;
                none+=a.ranks.empty();
            }
        }
        cout<<name<<" "<<id;
        for(int j=0;j<6;j++)cout<<" "<<(j<(int)obs.ranks.size()?obs.ranks[j]:-1);
        for(auto s:{obs.train,obs.held})cout<<" "<<s.gaps<<" "<<s.good<<" "<<s.expected;
        cout<<" "<<ge<<" "<<valid<<" "<<none<<" "<<attempts<<" "<<worst<<endl;
    }
}
