// Two joins on the independently verified instances. One uses posting lists
// of conflicts, the other recursively divides on common token membership.
#define main borders_main
#include "borders.cpp"
#undef main
#include <sstream>
#include <map>
#include <algorithm>
#include <array>
#include <numeric>
#include <chrono>
#include <set>
using namespace std;
using U=unsigned long long;
struct Pair{
    int p,j;
    long long m,g;
    bool cross;
    unsigned char at[100]{},out[100]{};
    unsigned char list[46]{};
    int count=0;
    U signs[2]{},types[2]{};
};
map<int,int> ids;
using Group=vector<Pair>;
Group read(int which){
    Borders worker;
    ostringstream packet;
    auto old=cout.rdbuf(packet.rdbuf());
    worker.run();
    cout.rdbuf(old);
    istringstream input(packet.str());
    int l,r;
    cin>>l>>r;
    int m;cin>>m;
    vector<vector<int>> rows(m);
    for(auto& row:rows){int n;cin>>n;row.resize(n);for(int& x:row)cin>>x;}
    Group items;
    items.reserve(600000);
    int p,j;
    long long mask,g;
    while(input>>p>>j>>mask>>g){
        Pair a{};
        a.p=p;a.j=j;a.m=mask;a.g=g;
        int last=0,f=0;
        for(int i=0;i<worker.s.size();){
            int w=1+(mask>>i&1);
            if(g>>i&1)j++;
            int tok=worker.s[i]-'A'+1;
            if(w==2){
                tok=tok*27+worker.s[i+1]-'A'+1;
                if(worker.before[i+1])a.cross=true;
            }
            f=tok==last?1-f:0;last=tok;
            int v=ids.emplace(tok*2+f,ids.size()).first->second;
            assert(v<100);
            int x=rows[p][j++];
            if(!a.at[v])a.list[a.count++]=v;
            a.at[v]=x+1;
            a.out[v]+=i+w<=l||i>=r;
            a.types[v/64]|=1ULL<<(v%64);a.signs[x/64]|=1ULL<<(x%64);
            i+=w;
        }
        items.push_back(a);
    }
    return items;
}
Group a,b;
vector<int> order;
struct Summary{
    long long total=0,eligible=0,noSkip=0,noCross=0,both=0;
    void add(const Pair& x,const Pair& y){
        int n=0;
        for(int i=0;i<x.count;i++){
            int t=x.list[i];
            if(x.out[t])n+=y.out[t];
        }
        ++total;eligible+=n>=4;
        noSkip+=!x.g&&!y.g;noCross+=!x.cross&&!y.cross;
        both+=!x.g&&!y.g&&!x.cross&&!y.cross;
        if(total<=3)cout<<"example "<<x.p<<' '<<x.j<<' '<<x.m<<' '<<x.g<<' '
                       <<y.p<<' '<<y.j<<' '<<y.m<<' '<<y.g<<' '<<n<<'\n';
    }
    void dump(){cout<<total<<' '<<eligible<<' '<<noSkip<<' '<<noCross<<' '<<both<<endl;}
} summary;
bool ok(const Pair& x,const Pair& y){
    if(x.p==y.p)return false;
    int common=0;
    for(int h=0;h<2;h++){
        U mask=x.types[h]&y.types[h];
        while(mask){
            int v=64*h+__builtin_ctzll(mask);
            if(x.at[v]!=y.at[v])return false;
            common++;mask&=mask-1;
        }
    }
    return common==__builtin_popcountll(x.signs[0]&y.signs[0])+__builtin_popcountll(x.signs[1]&y.signs[1]);
}
using V=vector<int>;
long long pairs=0;
void divide(const V& x,const V& y,int z){
    if(x.empty()||y.empty())return;
    if(z==order.size()||x.size()*y.size()<12000){
        pairs+=x.size()*y.size();
        for(int i:x)for(int j:y)if(ok(a[i],b[j]))summary.add(a[i],b[j]);
        return;
    }
    int t=order[z];
    V absent,present,other;
    for(int i:x)(a[i].at[t]?present:absent).push_back(i);
    divide(absent,y,z+1);
    if(present.empty())return;
    for(int j:y)if(!b[j].at[t])other.push_back(j);
    divide(present,other,z+1);
    V u[84],v[84];
    for(int i:present)u[a[i].at[t]].push_back(i);
    for(int j:y)if(b[j].at[t])v[b[j].at[t]].push_back(j);
    for(int h=1;h<=83;h++)if(!u[h].empty()&&!v[h].empty())divide(u[h],v[h],z+1);
}
void packed(){
    // Work in blocks to bound the cache. Build only (type,rank) conflicts
    // requested by the left records, with a vector of masks per 64-column block.
    int n=ids.size();
    constexpr int width=128;
    using Bits=array<U,width>;
    vector<Bits> allow(n*83);
    for(int start=0;start<b.size();start+=width*64){
        int end=min<int>(start+width*64,b.size()),words=(end-start+63)/64;
        vector<Bits> tok(n),rank(83),exact(n*83);
        for(int j=start;j<end;j++){
            auto& w=b[j];int h=(j-start)/64;
            U bit=1ULL<<(j%64);
            for(int i=0;i<w.count;i++){
                int v=w.list[i],r=w.at[v]-1;
                tok[v][h]|=bit;rank[r][h]|=bit;exact[83*v+r][h]|=bit;
            }
        }
        for(int t=0;t<n;t++)for(int x=0;x<83;x++)for(int k=0;k<words;k++)
            allow[83*t+x][k]=~(tok[t][k]|rank[x][k])|exact[83*t+x][k];
        for(auto& w:a){
            Bits live;
            int v=w.list[0];
            live=allow[83*v+w.at[v]-1];
            if((end-start)%64)live[words-1]&=(1ULL<<((end-start)%64))-1;
            for(int i=1;i<w.count;i++){
                v=w.list[i];auto& row=allow[83*v+w.at[v]-1];U any=0;
                for(int k=0;k<words;k++){live[k]&=row[k];any|=live[k];}
                if(!any)break;
            }
            for(int k=0;k<words;k++)while(live[k]){
                int j=start+k*64+__builtin_ctzll(live[k]);live[k]&=live[k]-1;
                if(w.p!=b[j].p)summary.add(w,b[j]);
            }
        }
    }
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    a=read(0);b=read(1);
#ifdef PLANT
    // Isolate the specified planted coordinates. Alternate parses are allowed.
    for(auto group:{&a,&b}){
        int p,j;long long mask,g;
        cin>>p>>j>>mask>>g;
        group->erase(remove_if(group->begin(),group->end(),[&](const Pair& item){
            return item.p!=p||item.j!=j||item.m!=mask||item.g!=g;
        }),group->end());
        assert(group->size()==1);
    }
#endif
    vector<long long> x(ids.size()),y(ids.size());
    for(auto& w:a)for(int i=0;i<w.count;i++)x[w.list[i]]++;
    for(auto& w:b)for(int i=0;i<w.count;i++)y[w.list[i]]++;
    for(int i=0;i<ids.size();i++)if(x[i]&&y[i])order.push_back(i);
    sort(order.begin(),order.end(),[&](int i,int j){return x[i]*y[i]>x[j]*y[j];});
    cout<<a.size()<<' '<<b.size()<<' '<<order.size()<<endl;
    if(argc>1){
        for(auto& w:a)sort(w.list,w.list+w.count,[&](int i,int j){return y[i]>y[j];});
        packed();
    }else{
        V l(a.size()),r(b.size());
        iota(l.begin(),l.end(),0);iota(r.begin(),r.end(),0);
        divide(l,r,0);
    }
    summary.dump();
    cout<<"leaf "<<pairs<<endl;
}
