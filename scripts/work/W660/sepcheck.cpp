// Second separator census. Build a single vector with wildcards between words.
// Gather the relevant glyphs first, then test compatibility by pair equality.
#include <iostream>
#include <vector>
#include <array>
#include <map>
#include <cassert>
#include <algorithm>
using namespace std;
using Row=vector<int>;
using Chart=array<int,83>;
struct Window {int panel,start,end,mask;Row glyphs;};
struct Line {Row letters,cuts;};
Line readLine(){
    Line a;int m;cin>>m;
    for(int k=0;k<m;k++){
        if(k)a.cuts.push_back(a.letters.size());
        int n;cin>>n;
        for(int i=0;i<n;i++){int v;cin>>v;a.letters.push_back(v);}
    }
    return a;
}
Row flag(Row v){
    int prev=-1,phase=0;
    for(int& c:v){phase=(c==prev)?1-phase:0;prev=c;c+=phase*32;}
    return v;
}
vector<Row> X;
vector<Window> collect(const Line& line,int p,int begin){
    vector<Window> out;
    auto& x=X[p];
    for(int m=0;m<(1<<line.cuts.size());m++){
        Row seq=line.letters;
        for(int k=int(line.cuts.size())-1;k>=0;k--)if(m&(1<<k))seq.insert(seq.begin()+line.cuts[k],-1);
        for(int s=begin;s+seq.size()<=x.size();s++){
            Chart seen{};
            Row y;bool pass=true;
            for(int j=0;j<int(seq.size());j++)if(seq[j]!=-1){
                int v=x[s+j];
                if(seen[v] && seen[v]!=seq[j]){pass=false;break;}
                seen[v]=seq[j];y.push_back(v);
            }
            if(pass)out.push_back({p,s,s+int(seq.size()),m,std::move(y)});
        }
    }
    return out;
}
bool merge(Chart& m,const Window& x,const Line& a){
    for(int k=0;k<int(x.glyphs.size());k++){
        int& v=m[x.glyphs[k]];
        if(v && v!=a.letters[k])return false;
        v=a.letters[k];
    }
    return true;
}
int main(){
    X.resize(9);
    for(auto& row:X){int n;cin>>n;row.resize(n);for(int& v:row)cin>>v;}
    for(int arm=0;arm<2;arm++){
        int n;cin>>n;
        long long anchor=0,unspaced=0,pairs=0;
        map<Row,long long> hist;
        for(int k=0;k<n;k++){
            Line a=readLine(),c=readLine(),b=readLine(),d=readLine();
            int left,right;cin>>left>>right;
            Row f=flag(a.letters),g=flag(b.letters);
            Row L,R;
            for(int j=0;j<left;j++){L.push_back(j);R.push_back(j);}
            for(int j=1;j<=right;j++)if(f[f.size()-j]==g[g.size()-j]){
                L.push_back(f.size()-j);R.push_back(g.size()-j);
            }
            map<Row,vector<Window>> index;
            for(int p=0;p<9;p++)for(const auto& y:collect(b,p,0)){
                Row r;
                for(int h:R)r.push_back(y.glyphs[h]);
                index[r].push_back(y);
            }
            for(int p=0;p<9;p++)for(const auto& x:collect(a,p,0)){
                Row l;
                for(int h:L)l.push_back(x.glyphs[h]);
                auto it=index.find(l);if(it==index.end())continue;
                for(const auto& y:it->second){
                    if(p==y.panel)continue;
                    Chart seen{};
                    if(!merge(seen,x,a)||!merge(seen,y,b))continue;
                    anchor++;if(!x.mask&&!y.mask)unspaced++;
                    vector<Window> U,V;
                    for(auto& u:collect(c,p,x.end)){
                        Chart z=seen;if(merge(z,u,c))U.push_back(std::move(u));
                    }
                    for(auto& v:collect(d,y.panel,y.end)){
                        Chart z=seen;if(merge(z,v,d))V.push_back(std::move(v));
                    }
                    pairs+=U.size()*V.size();
                    for(const auto& u:U)for(const auto& v:V){
                        Chart z=seen;
                        assert(merge(z,u,c));
                        bool extra=false;
                        for(int h:v.glyphs)if(!seen[h]&&z[h])extra=true;
                        if(!merge(z,v,d))continue;
                        Chart load{};int peak=0;
                        for(int h:z)if(h)peak=max(peak,++load[h]);
                        hist[{max(u.start-x.end,v.start-y.end)<=1,extra,min(x.start,y.start)>=23,
                            !(x.mask||y.mask||u.mask||v.mask),peak}]++;
                    }
                }
            }
        }
        cout<<anchor<<' '<<unspaced<<' '<<pairs<<' '<<hist.size()<<'\n';
        for(const auto& [key,v]:hist){for(int z:key)cout<<z<<' ';cout<<v<<'\n';}
    }
}
