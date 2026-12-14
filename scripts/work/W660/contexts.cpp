// Index equal cross-panel 4-grams before any letter checks. A/B prefixes
// and suffixes are the only possible copied chunks. Fall back to singles.
#include <vector>
#include <array>
#include <cassert>
#include <iostream>
#include <unordered_map>
#include <string>
using namespace std;
struct Span {int p,s,q,t;};
using Row=string;
using Chart=array<char,83>;
struct Pair {int i,j,pre,post,arm;};
bool valid(Chart& m,const Row& w,const Row& t,int s){
    for(int k=0;k<int(t.size());k++){
        char& b=m[int(w[s+k])];
        if(b && b!=t[k])return false;
        b=t[k];
    }
    return true;
}
Row flag(Row t){
    for(int k=1;k<int(t.size());k++)if(t[k-1]==t[k])t[k]=-t[k];
    return t;
}
vector<Span> copies(const vector<Row>& x,int width){
    vector<Span> result;
    unordered_map<int,vector<pair<int,int>>> seen;
    for(int p=0;p<int(x.size());p++){
        for(int s=0;s+width<=int(x[p].size());s++){
            int h=0;
            for(int j=0;j<width;j++)h=83*h+x[p][s+j];
            auto& prev=seen[h];
            for(auto [q,t]:prev)if(q!=p){
                result.push_back({p,s,q,t});
                result.push_back({q,t,p,s});
            }
            prev.emplace_back(p,s);
        }
    }
    return result;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int m,n;cin>>m>>n;
    vector<Pair> ps(m);
    for(auto& d:ps)cin>>d.i>>d.j>>d.pre>>d.post>>d.arm;
    vector<Row> t(n),f(n),v(n),x(9);
    int change;
    while(cin>>change){
        for(auto& r:x){
            cin>>r;
            for(char& c:r)c-=33;
        }
        if(change)for(int i=0;i<n;i++){cin>>t[i]>>v[i];f[i]=flag(t[i]);}
        auto four=copies(x,4);
        vector<Span> one;
        long long full[2]={},extra[2]={},anchors[2]={};
        for(auto [i,j,pre,post,arm]:ps){
            int a=t[i].size(),b=t[j].size();
            int skip=0;
            while(skip<post && f[i][a-post+skip]!=f[j][b-post+skip])skip++;
            int tail=post-skip;
            for(int h=1;h<=tail;h++)assert(f[i][a-h]==f[j][b-h]);
            int l=pre>=tail?0:a-tail, r=pre>=tail?0:b-tail;
            bool small=max(pre,tail)<4;
            if(small && one.empty())one=copies(x,1);
            assert(max(pre,tail)>0);
            for(auto [p,s0,q,z0]:(small?one:four)){
                int s=s0-l,z=z0-r;
                auto& u=x[p];auto& w=x[q];
                if(s<0||z<0||s+a>int(u.size())||z+b>int(w.size()))continue;
                if(u.compare(s,pre,w,z,pre)!=0||u.compare(s+a-tail,tail,w,z+b-tail,tail)!=0)continue;
                Chart seen{};
                if(!valid(seen,u,t[i],s)||!valid(seen,w,t[j],z))continue;
                anchors[arm]++;
                for(int h=s+a;h+v[i].size()<=u.size();h++){
                    Chart m=seen;
                    if(!valid(m,u,v[i],h))continue;
                    for(int k=z+b;k+v[j].size()<=w.size();k++){
                        Chart y=m;
                        if(!valid(y,w,v[j],k))continue;
                        full[arm]++;
                        for(size_t e=k;e<k+v[j].size();e++){
                            int c=w[e];
                            if(!seen[c] && m[c]){extra[arm]++;break;}
                        }
                    }
                }
            }
        }
        for(int i=0;i<2;i++)cout<<anchors[i]<<' '<<full[i]<<' '<<extra[i]<<' ';
        cout<<'\n'<<flush;
    }
}
