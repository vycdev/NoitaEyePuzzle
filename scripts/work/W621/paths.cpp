// Independent decision oracle for the scattered-control menu.
// Enumerate occurrences in each repeated class, without solving for singleton
// labels. Complete the two paths by bounded-gap DP, splitting only on collisions.
#include <vector>
#include <array>
#include <cassert>
#include <bitset>
#include <iostream>
#include <algorithm>
#include <numeric>
using namespace std;
struct Problem {
    int cut,n,k;
    vector<int> t;
    vector<vector<int>> groups;
    vector<int> row[2];
    array<int,90> fixed,answer;
    bool used[83]{};
    bitset<160> support[90];
    long long nodes=0;
    int rotation=0;
    void tick(){
        ++nodes;
        if(rotation && nodes>2500)throw 1;
    }
    struct Choice{
        int label;
        vector<int> slots;
    };
    vector<vector<Choice>> options;
    bool in(int i,int p,int j,int q){
        if((i<cut)!=(j<cut))return true;
        if(i>j)return in(j,q,i,p);
        return (q-p>=j-i)&&(q-p<=9*(j-i));
    }
    void enumerate(int v,int label,vector<int>& seq){
        auto& g=groups[v];int m=seq.size();
        if(m==g.size()){
            options[v].push_back({label,seq});
            return;
        }
        int i=g[m],side=i>=cut;
        int offset=i-(side?cut:0);
        int limit=int(row[side].size())-(side?n:cut)+i;
        for(int p=offset;p<=limit;p++)if(row[side][p]==label){
            if(m&&!in(g[m-1],seq[m-1],i,p))continue;
            seq.push_back(p);
            enumerate(v,label,seq);
            seq.pop_back();
        }
    }
    bool feasible(int v,const Choice& c){
        if(used[c.label])return false;
        int h=0;
        for(int i:groups[v]){
            int p=c.slots[h++];
            for(int j=i-1;j>=(i<cut?0:cut);j--)if(fixed[j]>=0){
                if(!in(j,fixed[j],i,p))return false;
                break;
            }
            for(int j=i+1;j<(i<cut?cut:n);j++)if(fixed[j]>=0){
                if(!in(i,p,j,fixed[j]))return false;
                break;
            }
        }
        return true;
    }
    bool path(int side){
        // Reverse reachability for each position. Reconstruct the path from
        // successor links, with the largest step 9 (eight skipped signs).
        int a=side?cut:0,b=side?n:cut;
        auto& y=row[side];int m=y.size();
        short next[90][160];
        for(int i=b-1;i>=a;i--){
            int successor=m+10;
            bool found=false;
            for(int j=m-1;j>=0;j--){
                next[i][j]=-1;
                if((fixed[i]>=0?fixed[i]==j:!used[y[j]]) &&
                   (i==b-1 || successor-j<=9)){
                    next[i][j]=successor;found=true;
                }
                if(i<b-1&&next[i+1][j]>=0)successor=j;
            }
            if(!found)return false;
        }
        for(int i=a;i<b;i++){
            support[i].reset();
            int prev=-10;
            for(int j=0;j<m;j++){
                if(next[i][j]>=0 && (i==a || j-prev<=9))support[i].set(j);
                if(i>a && support[i-1][j])prev=j;
            }
        }
        int j=0;
        while(next[a][j]<0)j++;
        for(int i=a;i<b;i++){answer[i]=j;j=next[i][j];}
        return true;
    }
    bool fill(){
        tick();
        if(!path(0)||!path(1))return false;
        // If the two feasible paths collide, branch on a minimum-domain
        // singleton and test each reachable physical position exactly once.
        bool at[83]={},clash=false;
        int target=-1;
        for(int i=0;i<n;++i)if(fixed[i]<0){
            int x=row[i>=cut][answer[i]];
            if(at[x])clash=true;
            at[x]=true;
            if(target<0 || support[i].count()<support[target].count())target=i;
        }
        if(!clash)return true;
        auto optionsHere=support[target];
        for(int j=0;j<row[target>=cut].size();j++)if(optionsHere[j]){
            int x=row[target>=cut][j];
            fixed[target]=j; used[x]=true;
            if(fill())return true;
            fixed[target]=-1; used[x]=false;
        }
        return false;
    }
    bool search(int left){
        tick();
        if(!left)return fill();
        int count=10000000,who=-1;
        for(int v=0;v<k;v++)if(groups[v].size()>1&&fixed[groups[v][0]]<0){
            int available=0;
            for(auto& c:options[v])if(feasible(v,c)&&++available>=count)break;
            if(!available)return false;
            if(available<count){who=v;count=available;}
        }
        assert(who>=0);
        auto& g=groups[who];
        for(auto& c:options[who])if(feasible(who,c)){
            for(int i=0;i<g.size();i++)fixed[g[i]]=c.slots[i];
            used[c.label]=true;
            if(search(left-1))return true;
            used[c.label]=false;
            for(int i:g)fixed[i]=-1;
        }
        return false;
    }
    bool run(){
        fixed.fill(-1);groups.resize(k);options.resize(k);
        for(int i=0;i<n;i++)groups[t[i]].push_back(i);
        int count=0;
        for(int v=0;v<k;v++)if(groups[v].size()>1){
            vector<int> seq;
            for(int label=0;label<83;label++)enumerate(v,label,seq);
            if(options[v].empty())return false;
            auto& o=options[v];
            if(rotation) rotate(o.begin(),o.begin()+((v+1)*rotation*29)%o.size(),o.end());
            count++;
        }
        if(!search(count))return false;
        for(int i=0;i<n;i++)for(int j=0;j<i;j++){
            assert(in(i,answer[i],j,answer[j]));
            assert((t[i]==t[j])==(row[i>=cut][answer[i]]==row[j>=cut][answer[j]]));
        }
        return true;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int modes,goal;
    while(cin>>goal>>modes){
        vector<vector<int>> rows(9);
        for(auto& row:rows){int z;cin>>z;row.resize(z);for(int& x:row)cin>>x;}
        int tests=0,hits=0;
        long long calls=0;
        for(int mode=0;mode<modes;mode++){
            Problem base;
            cin>>base.cut>>base.n>>base.k;
            base.t.resize(base.n);
            for(auto& t:base.t)cin>>t;
            for(int p=0;p<9;p++)for(int q=0;q<9;q++)if(p!=q && (goal<0 || goal==100*mode+10*p+q)){
                tests++;
                // Try several traversal orders on witness checks only.
                // If they exhaust their preliminary node allowances, make an
                // unrestricted decision from scratch. No timeout is a verdict.
                for(int rotation=goal<0?0:4;rotation>=0;--rotation){
                    Problem b=base;b.rotation=rotation;
                    b.row[0]=rows[p];b.row[1]=rows[q];
                    try{hits+=b.run();calls+=b.nodes;break;}
                    catch(int){calls+=b.nodes;}
                }
            }
        }
        cout<<tests<<' '<<hits<<' '<<calls<<endl;
    }
}
