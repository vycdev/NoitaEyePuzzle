#include <algorithm>
#include <vector>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <map>
using namespace std;
using Row=array<int,83>;
using Packet=vector<vector<int>>;
using Bins=array<int,4>;
using Mask=unsigned __int128;
Mask bit(int i){return Mask(1)<<i;}
struct DSU{
    Row a;
    DSU(){iota(a.begin(),a.end(),0);}
    int find(int x){return x==a[x]?x:a[x]=find(a[x]);}
    void join(int x,int y){x=find(x); y=find(y); a[max(x,y)]=min(x,y);}
};
vector<int> sizes(DSU &d,Mask skip){
    Row c{};
    for(int i=0;i<83;i++) if(!(bit(i)&skip))c[d.find(i)]++;
    vector<int> out;
    for(int i:c)if(i)out.push_back(i);
    sort(out.rbegin(),out.rend());
    return out;
}
bool place(const vector<int>& v,int i,Bins b){
    if(i==int(v.size())||v[i]==1)return true;
    sort(b.begin(),b.end());
    for(int j=0;j<4;j++) if(v[i]<=b[j]&&(!j||b[j]!=b[j-1])){
        b[j]-=v[i];
        if(place(v,i+1,b))return true;
        b[j]+=v[i];
    }
    return false;
}
bool pack(const vector<int>& v){
    if(v[0]>20)return false;
    static map<vector<int>,bool> cache;
    if(cache.count(v)) return cache.at(v);
    bool ok=place(v,0,{20,20,20,20});
    // Labeled bins, first three coordinates explicit, fourth tracked by sum.
    array<unsigned,441> grid{};
    grid[0]=1;
    int total=0;
    for(int w:v){
        array<unsigned,441> next{};
        for(int i=0;i<21;i++)for(int j=0;j<21;j++) {
            unsigned mask=grid[i*21+j];
            if(!mask)continue;
            if(i+w<=20)next[(i+w)*21+j]|=mask;
            if(j+w<=20)next[i*21+j+w]|=mask;
            next[i*21+j]|=(mask<<w)&((1u<<21)-1);
            int k=total-i-j+w-20;
            if(k<=20) next[i*21+j]|=mask&(~0u<<max(0,k));
        }
        total+=w;
        grid=next;
    }
    assert(ok==bool(grid[440]&(1u<<20)));
    return cache[v]=ok;
}
array<bool,4> phase(const Packet& Y,Mask ban,bool filtered){
    // Streaming forward, remembering the previous context.
    DSU d;
    int target[83*83];fill_n(target,83*83,-1);
    vector<int> heads;
    for(auto &y:Y){
        int p=66,ctx=-1;
        for(int r:y){
            if(!(bit(r)&ban)){
                if(ctx==-1)heads.push_back(r);
                else if(target[ctx]==-1)target[ctx]=r;
                else d.join(target[ctx],r);
                ctx=83*p+r;
                p=r;
            }else if(!filtered)p=r;
        }
    }
    // Backward pass on positions, then merge equivalence classes by recoloring.
    Row lab; iota(lab.begin(),lab.end(),0);
    auto link=[&](int a,int b){
        int x=lab[a],z=lab[b];
        if(x==z)return;
        for(int &w:lab)if(w==z)w=x;
    };
    int last[83*83]; fill_n(last,83*83,-1);
    vector<int> first;
    for(auto &y:Y){
        vector<int> idx;
        for(int i=int(y.size())-1;i>=0;i--) if(!(bit(y[i])&ban))idx.push_back(i);
        if(!idx.empty())first.push_back(y[idx.back()]);
        for(int i=1;i<int(idx.size());i++){
            int t=idx[i],a=filtered?(i+1<int(idx.size())?idx[i+1]:-1):t-1;
            int k=y[t]*83+(a<0?66:y[a]);
            if(last[k]>=0)link(last[k],y[idx[i-1]]);
            last[k]=y[idx[i-1]];
        }
    }
    array<bool,4> out;
    for(int reset=0;reset<2;reset++){
        if(reset){
            for(int x:heads)d.join(heads[0],x);
            for(int x:first)link(first[0],x);
        }
        Row rep;
        rep.fill(-1);
        for(int i=0;i<83;i++)if(!(bit(i)&ban)) {
            int &v=rep[lab[i]];
            if(v==-1)v=d.find(i);
            assert(v==d.find(i));
        }
        auto v=sizes(d,ban);
        assert(count_if(rep.begin(),rep.end(),[](int x){return x!=-1;})==int(v.size()));
        out[2*reset]=v.front()<=20;
        out[2*reset+1]=pack(v);
    }
    return out;
}
using Flags=array<bool,6>;
Flags classify(const Packet& Y,const Bins& q){
    Mask g=0;for(int x:q)g|=bit(x);
    int h=-1;
    bool same=true,shared=true,local=true,cycle=true;
    Row next;next.fill(-1);
    for(auto &y:Y){
        vector<int> s;
        for(int x:y)if(bit(x)&g)s.push_back(x);
        if(s.empty())continue;
        if(h<0)h=s[0];
        same&=h==s[0];
        for(int i=0;i<int(s.size());i++){
            for(int j=max(i-3,0);j<i;j++)cycle&=s[i]!=s[j];
            if(i>=4)cycle&=s[i]==s[i-4];
            if(i+1==int(s.size()))continue;
            int &z=next[s[i]];
            if(z<0)z=s[i+1];
            shared&=z==s[i+1];
            for(int j=0;j<i;j++)if(s[j]==s[i])local&=s[j+1]==s[i+1];
        }
    }
    return {shared,shared&&same,local,local&&same,cycle,cycle&&same};
}
struct Project{
    array<vector<pair<int,int>>,83> occ;
    Project(const Packet& Y){
        for(int j=0;j<9;j++)for(int i=0;i<int(Y[j].size());i++)occ[Y[j][i]].push_back({j,i});
    }
    Flags test(const Bins& q){
        array<vector<pair<int,int>>,9> a;
        for(int r=0;r<4;r++)for(auto [j,i]:occ[q[r]])a[j].push_back({i,r});
        int starts=0; Bins pooled{};
        bool local=true,cycle=true;
        for(auto &row:a)if(!row.empty()){
            sort(row.begin(),row.end());
            starts|=1<<row.front().second;
            Bins successors{},first={-1,-1,-1,-1};
            int prev=-1;
            for(int i=0;i<int(row.size());i++){
                int r=row[i].second;
                if(prev>=0)successors[prev]|=1<<r;
                if(first[r]<0)first[r]=i;
                cycle&=(i-first[r])%4==0;
                prev=r;
            }
            for(int r=0;r<4;r++){
                pooled[r]|=successors[r];
                local&=__builtin_popcount(successors[r])<=1;
            }
        }
        bool common=__builtin_popcount(starts)<=1;
        bool shared=true;
        for(int u:pooled)shared&=__builtin_popcount(u)<=1;
        return {shared,shared&&common,local,local&&common,cycle,cycle&&common};
    }
};
int main(){
    int mode;
    while(cin>>mode){
        Packet Y(9);
        for(auto &y:Y){int n;cin>>n;y.resize(n);for(int &x:y)cin>>x;}
        Project alt(Y);
        if(mode>=0){
            if(mode<4){
                int a,b,c;cin>>a>>b>>c;
                assert(phase(Y,bit(a)|bit(b)|bit(c),mode/2)[2*(mode%2)+1]);
            }else{
                for(int j=0;j<20;j++){
                    Bins q;for(int &x:q)cin>>x;
                    auto f=classify(Y,q);
                    assert(f==alt.test(q)&&f[mode-4]);
                }
            }
            cout<<"ok\n";
        }else{
            for(int p=0;p<2;p++){
                Bins totals{};
                for(int x=0;x<81;x++)for(int y=x+1;y<82;y++)for(int z=y+1;z<83;z++){
                    auto a=phase(Y,bit(x)|bit(y)|bit(z),p);
                    for(int k=0;k<4;k++)totals[k]+=a[k];
                }
                for(int t:totals)cout<<t<<" ";
                cout<<endl;
            }
            array<Mask,6> used{};
            array<int,6> totals{};
            for(int a=0;a<80;a++)for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
                Bins q{a,b,c,d};
                auto f=classify(Y,q);
                assert(f==alt.test(q));
                for(int k=0;k<6;k++)if(f[k]){
                    totals[k]++;
                    for(int x:q) used[k]|=bit(x);
                }
            }
            for(int k=0;k<6;k++){
                int free=0;for(int x=0;x<83;x++)free+=!(used[k]&bit(x));
                cout<<totals[k]<<" "<<free<<endl;
            }
        }
    }
}
