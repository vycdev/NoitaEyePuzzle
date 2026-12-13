#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Matrix=vector<Row>;
using Bits=__uint128_t;
const Bits ALL=(Bits(1)<<83)-1;
bool good(int x){return x<32 || (x>=36 && x<=38) || (x>=41 && x<=43) || x==55 || x==56 || x==60;}
struct Cell{
    int slot;
    Bits ok=0,letter=0;
};
using Seq=vector<Cell>;
Seq make(const Row& row,const string& d,char f){
    Seq v(row.size());
    for(int s=0;s<83;s++){
        Row tape(45,s);
        int heads[5]={};
        for(int t=0;t<int(v.size());t++){
            int j=d[t%d.size()]%5;
            int k=j*9+(heads[j]++%9);
            v[t].slot=k;
            int x=(row[t]+83-tape[k])%83;
            if(good(x))v[t].ok|=Bits(1)<<s;
            if(x<30)v[t].letter|=Bits(1)<<s;
            tape[k]=f=='P'?x:row[t];
        }
    }
    return v;
}
struct Slot{
    Bits ok=ALL;
    Bits exact[7]={ALL};
    int n=0;
    void append(Cell c){
        ok&=c.ok;
        ++n;assert(n<=6);
        for(int i=n;i>=0;i--)
            exact[i]=((exact[i]&c.letter)|(i?exact[i-1]&~c.letter:0))&ok;
    }
};
struct Window{
    int id,t;
    Slot slots[45];
};
using Pt=array<int,3>;
bool feasible(const Window &x,const Window &y,const Window &z,int k){
    int active[45],size=0;
    for(int j=0;j<45;j++){
        auto &a=x.slots[j],&b=y.slots[j],&c=z.slots[j];
        if(!(a.ok&b.ok&c.ok))return false;
        if(!(a.exact[0]&b.exact[0]&c.exact[0])){
            active[size++]=j;
            if(size>3*k)return false;
        }
    }
    // reachable charges on the first two panels -> least third cost
    int dp[6][6];
    for(auto &v:dp)fill(v,v+6,99);
    dp[0][0]=0;
    for(int r=0;r<size;r++){
        int j=active[r];
        auto &a=x.slots[j],&b=y.slots[j],&c=z.slots[j];
        int next[6][6];
        for(auto &v:next)fill(v,v+6,99);
        bool any=false;
        for(int i=0;i<=min(a.n,k);i++)for(int l=0;l<=min(b.n,k);l++){
            Bits left=a.exact[i]&b.exact[l]&c.ok;
            if(!left)continue;
            int o=0;while(!(left&c.exact[o]))o++;
            for(int u=i;u<=k;u++)for(int v=l;v<=k;v++){
                int m=dp[u-i][v-l]+o;
                if(m<=k){next[u][v]=min(next[u][v],m);any=true;}
            }
        }
        if(!any)return false;
        for(int u=0;u<=k;u++)copy(next[u],next[u]+k+1,dp[u]);
    }
    return true;
}
bool pairfit(const Window &x,const Window &y,int bound){
    int n=0;
    for(int j=0;j<45;j++){
        auto &a=x.slots[j],&b=y.slots[j];
        if(!(a.ok&b.ok))return false;
        if(!(a.exact[0]&b.exact[0]) && ++n>2*bound)return false;
    }
    return true;
}
struct Problem{
    vector<Seq> data;
    Pt found;
    long long calls=0;
    bool exists(int m,int k){
        assert(k<=5);
        vector<Window> pool;
        for(int i=0;i<9;i++){
            auto &a=data[i];
            for(int t=0;t+m<=int(a.size());t++){
                Window w;
                w.id=i;w.t=t;
                for(int l=t;l<t+m;l++)w.slots[a[l].slot].append(a[l]);
                int paid=0;
                for(auto &slot:w.slots){
                    if(!slot.ok){paid=99;break;}
                    int p=0;while(!slot.exact[p])p++;
                    paid+=p;
                }
                if(paid<=k)pool.push_back(w);
            }
        }
        int n=pool.size();
        vector<Row> list(n);
        vector<vector<bool>> edges(n,vector<bool>(n));
        for(int i=n-1;i>=0;i--){
            for(int j=i+1;j<n;j++)if(pool[i].id<pool[j].id && pairfit(pool[i],pool[j],k)){
                list[i].push_back(j);edges[i][j]=true;
            }
            for(int j:list[i])for(int l:list[j])if(edges[i][l]){
                calls++;
                if(feasible(pool[i],pool[j],pool[l],k)){
                    found={pool[i].id*1000+pool[i].t,pool[j].id*1000+pool[j].t,pool[l].id*1000+pool[l].t};
                    return true;
                }
            }
        }
        return false;
    }
    void run(int cap,int div){
        for(int k=cap/div;k>=0;k--){
            int lo=max(1,k*div),hi=min(cap+1,(k+1)*div);
            if(!exists(lo,k))continue;
            while(lo+1<hi){
                int m=(lo+hi)/2;
                if(exists(m,k))lo=m;
                else hi=m;
            }
            cout<<" "<<lo;
            for(int x:found)cout<<" "<<x;
            return;
        }
        assert(false);
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    string tag,d,f;
    int r,h;
    int caps[]={29,55,26,50,31,57,32,54};
    while(cin>>tag>>r>>h>>d>>f){
        Matrix rows(r);
        for(auto &v:rows){int n;cin>>n;v.resize(n);for(int &x:v)cin>>x;}
        if(!h){
            Problem test;
            for(auto &row:rows)test.data.push_back(make(row,d,f[0]));
            assert(test.exists(118,0));
            continue;
        }
        if(tag!="012345678")continue;
        int idx=0;
        for(string driver:{"book_s_a","tripping_extreme"})for(int rev=0;rev<2;rev++){
            for(char feedback:{'C','P'}){
                Problem p;
                for(auto &row:rows)p.data.push_back(make(row,driver,feedback));
                cout<<driver<<" "<<feedback;
                for(int div:{20,10})p.run(caps[idx],div);
                cout<<" "<<p.calls<<endl;
                idx++;
            }
            reverse(driver.begin(),driver.end());
        }
        break;
    }
    Window a={},b={},c={};
    for(int k=0;k<5;k++){
        a.slots[k].append({k,ALL,0});
        assert(feasible(a,b,c,k+1) && !feasible(a,b,c,k));
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
