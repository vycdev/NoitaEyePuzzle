// Ordered index sets only. For each symbol repeated in the template,
// precompute legal occurrence vectors by joining consecutive returns.
// Keep the earliest achievable end per start, plus exact suffix hits.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Line=vector<int>;
using Options=vector<Line>;
constexpr int INF=10000;
struct Group {Line pos; Options candidates;};
struct Set {
    int len, size;
    map<int,int> ends;
    int suffix=INF;
    void add(int i,int j){
        if(!ends.count(i)||j<ends[i])ends[i]=j;
        if(j==size-1)suffix=min(suffix,size-i-len);
    }
    int shortest(int first=0) const {
        int cost=INF;
        for(auto [i,j]:ends)if(i>=first)cost=min(cost,j-i+1-len);
        return cost;
    }
};
struct Solve {
    const Line &x;
    int n,m,bound;
    Set out;
    Line v;
    vector<Group> groups;
    bool used[83]={};
    void domain(Group &g,const Line& occ,int k,int lo,Line &chosen){
        int l=g.pos.size();
        if(k==l){g.candidates.push_back(chosen);return;}
        for(int p=lo;p<=int(occ.size())-(l-k);p++){
            int y=occ[p],i=g.pos[k];
            int gap=k?y-chosen.back()-(i-g.pos[k-1]):y-i;
            if(gap<0)continue;
            if(m-y<n-i)continue;
            if(k && gap>bound*(i-g.pos[k-1]))continue;
            chosen.push_back(y);
            domain(g,occ,k+1,p+1,chosen);
            chosen.pop_back();
        }
    }
    // For unconstrained skips branch on the narrowest remaining run.
    // A run with too few distinct available ranks already proves a conflict.
    bool tight(){
        int slot=-1,room=1000,lo=0,hi=0;
        for(int p=1;p<n;){
            if(v[p]>=0){p++;continue;}
            int q=p;
            while(v[q]<0)q++;
            int nfree=0;
            bool present[83]={};
            for(int j=v[p-1]+1;j<v[q];j++)if(!used[x[j]]&&!present[x[j]]){
                present[x[j]]=true;nfree++;
            }
            if(nfree<q-p)return false;
            if(nfree-(q-p)<room){
                slot=p;lo=v[p-1]+1;hi=v[q]-(q-p);room=nfree-(q-p);
            }
            p=q;
        }
        if(slot<0)return true;
        bool tried[83]={};
        for(int j=lo;j<=hi;j++){
            int c=x[j];
            if(used[c]||tried[c])continue;
            tried[c]=true; // first available occurrence leaves the longest suffix
            used[c]=true;v[slot]=j;
            bool ok=tight();
            v[slot]=-1;used[c]=false;
            if(ok)return true;
        }
        return false;
    }
    bool fill(int i){
        if(i==n)return true;
        if(v[i]>=0)return v[i]-v[i-1]<=bound+1 && fill(i+1);
        int q=i+1;
        while(v[q]<0)q++;
        int lo=max(v[i-1]+1,v[q]-(q-i)*(bound+1));
        int hi=min(v[i-1]+bound+1,v[q]-(q-i));
        for(int p=lo;p<=hi;p++)if(!used[x[p]]){
            used[x[p]]=true;
            v[i]=p;
            bool ok=fill(i+1);
            used[x[p]]=false;
            v[i]=-1;
            if(ok)return true;
        }
        return false;
    }
#ifdef HALL
    using Bits=unsigned __int128;
    static int low(Bits b){
        return uint64_t(b)?__builtin_ctzll(uint64_t(b)):64+__builtin_ctzll(uint64_t(b>>64));
    }
    static bool augment(int i,Bits *allowed,int *owner,Bits &seen){
        Bits choices=allowed[i]&~seen;
        while(choices){
            int k=low(choices);
            seen|=Bits(1)<<k;
            if(owner[k]<0||augment(owner[k],allowed,owner,seen)){
                owner[k]=i;
                return true;
            }
            choices&=~seen;
        }
        return false;
    }
    bool distinct(){
        Bits sets[25];
        int total=0;
        for(int i=1;i<n;){
            if(v[i]>=0){i++;continue;}
            int j=i;
            while(v[j]<0)j++;
            Bits candidates=0;
            for(int q=v[i-1]+1;q<v[j];q++)if(!used[x[q]])candidates|=Bits(1)<<x[q];
            if(__builtin_popcountll(uint64_t(candidates))+__builtin_popcountll(uint64_t(candidates>>64))<j-i)
                return false;
            while(i<j){sets[total++]=candidates;i++;}
        }
        int owner[83];
        std::fill(owner,owner+83,-1);
        for(int i=0;i<total;i++){
            Bits seen=0;
            if(!augment(i,sets,owner,seen))return false;
        }
        return true;
    }
#endif
    void endpoints(){
        int a=0,b=n-1;
        while(a<n&&v[a]<0)a++;
        while(b>=0&&v[b]<0)b--;
        int left=a<n?v[a]-a:m-n;
        int right=b>=0?v[b]+n-1-b:n-1;
        int first=v[0],last=v[n-1];
        for(int i=left;i>=(a==0?left:0);i--){
            if(first<0 && used[x[i]])continue;
            if(first<0)used[x[i]]=true;
            v[0]=i;
            int lo=max(i+n-1,right);
            for(int j=lo;j<=(last>=0?last:m-1);j++){
                // Later non-flush endpoints can never improve the earliest end.
                auto at=out.ends.find(i);
                if(at!=out.ends.end() && at->second<=j && j!=m-1){
                    if(last>=0)break;
                    j=m-2;
                    continue;
                }
                if(j==m-1 && at!=out.ends.end() && out.suffix<=m-i-n)continue;
                if(last<0 && used[x[j]])continue;
                if(last<0)used[x[j]]=true;
                v[n-1]=j;
#ifdef HALL
                bool ok=bound>=m?distinct():fill(1);
#else
                bool ok=bound>=m?tight():fill(1);
#endif
                if(last<0)used[x[j]]=false;
                if(ok){
                    out.add(i,j);
                    if(last>=0 || j==m-1)break;
                    j=m-2;
                }
            }
            if(first<0)used[x[i]]=false;
        }
        v[0]=first; v[n-1]=last;
    }
    void visit(int idx){
        if(idx==int(groups.size())){endpoints();return;}
        const Group &g=groups[idx];
        for(const auto &candidate:g.candidates){
            int symbol=x[candidate[0]];
            if(used[symbol])continue;
            bool ok=true;
            for(int k=0;k<int(g.pos.size())&&ok;k++){
                int i=g.pos[k],p=candidate[k];
                int l=i-1,r=i+1;
                while(l>=0&&v[l]<0)l--;
                while(r<n&&v[r]<0)r++;
                if(l>=0 && (p-v[l]<i-l || p-v[l]>(i-l)*(bound+1)))ok=false;
                if(r<n && (v[r]-p<r-i || v[r]-p>(r-i)*(bound+1)))ok=false;
            }
            if(!ok)continue;
            for(int k=0;k<int(g.pos.size());k++)v[g.pos[k]]=candidate[k];
            used[symbol]=true;
            visit(idx+1);
            used[symbol]=false;
            for(int i:g.pos)v[i]=-1;
        }
    }
    Solve(const Line &t,const Line &wire,int gap):x(wire),n(t.size()),m(x.size()),
         bound(gap),out{n,m,{},INF},v(n,-1){
        if(n>m)return;
        array<Line,83> occurrences,slots;
        for(int i=0;i<n;i++)slots[t[i]].push_back(i);
        for(int j=0;j<m;j++)occurrences[x[j]].push_back(j);
        for(auto &s:slots)if(s.size()>1){
            Group g{s,{}};
            Line chosen;
            for(auto &o:occurrences)if(o.size()>=s.size())domain(g,o,0,0,chosen);
            if(g.candidates.empty())return;
            groups.push_back(std::move(g));
        }
        sort(groups.begin(),groups.end(),[](auto &a,auto &b){
            return a.candidates.size()<b.candidates.size();});
        visit(0);
    }
};
Line read(){
    int n;cin>>n;
    Line v(n);
    for(auto &i:v)cin>>i;
    return v;
}
int main(){
    int cases,bound;
    while(cin>>cases>>bound){
        if(cases==0){
            Line t=read(),x=read();
            auto s=Solve(t,x,bound).out;
            cout<<s.suffix;
            for(auto [i,j]:s.ends)cout<<" "<<i<<" "<<j;
            cout<<endl;
            continue;
        }
        array<Line,4> patterns;
        for(auto &t:patterns)t=read();
        vector<Line> panels;
        for(int i=0;i<cases;i++)panels.push_back(read());
        array<vector<Set>,4> results;
        for(int i=0;i<4;i++)for(auto &x:panels)results[i].push_back(Solve(patterns[i],x,bound).out);
        int same=INF,next=INF,flush=INF;
        for(int a=0;a<4;a++)for(int b=0;b<4;b++)if(a/2==b/2){
            for(int j=0;j<cases;j++){
                auto &u=results[a][j];
                for(auto [i,k]:u.ends)
                    same=min(same,k-i+1-u.len+results[b][j].shortest(k+1));
                if(j+1<cases){
                    auto &w=results[b][j+1];
                    next=min(next,u.shortest()+w.shortest());
                    if(w.ends.count(0))flush=min(flush,u.suffix+w.ends.at(0)+1-w.len);
                }
            }
        }
        cout<<same<<" "<<next<<" "<<flush<<endl;
    }
}
