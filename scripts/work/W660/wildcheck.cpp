// Brute flank placements via normalized inverse maps, independent of outer indexing.
#include <vector>
#include <array>
#include <iostream>
#include <cassert>
using namespace std;
using Row=vector<int>;
using Chart=array<signed char,83>;
struct Hit{int panel,start,end;Chart inv;Row ranks;};
int main(){
    vector<Row> X(9);
    for(auto& row:X){
        int n;cin>>n;
        row.resize(n);
        for(auto& v:row)cin>>v;
    }
    int p,q,f,whole;
    while(cin>>p>>q>>f>>whole){
        vector<Row> form(f,Row(p+q));
        vector<vector<Hit>> local(f);
        for(int z=0;z<f;z++){
            auto& a=form[z];
            for(int& v:a)cin>>v;
            for(int h=0;h<9;h++){
                auto& row=X[h];
                for(int s=0;s+p+q<=int(row.size());s++){
                    for(int t=s+p;t+q<=int(row.size());t++){
                        if((!p||!q)&&t>s+p)break;
                        Chart inv,fw;inv.fill(-1);fw.fill(-1);
                        bool pass=true;
                        for(int k=0;k<p+q;k++){
                            int w=row[k<p?s+k:t+k-p],c=a[k];
                            if((fw[c]>=0 && fw[c]!=w)||(inv[w]>=0 && inv[w]!=c)){pass=false;break;}
                            inv[w]=c;fw[c]=w;
                        }
                        if(pass){
                            Row r(row.begin()+s,row.begin()+s+p);
                            r.insert(r.end(),row.begin()+t,row.begin()+t+q);
                            local[z].push_back({h,s,t+q,inv,r});
                        }
                    }
                }
            }
        }
        long long all=0,late=0,same=0;
        for(int z=0;z<f;z++)for(int l=0;l<f;l++){
            const auto& a=form[z];const auto& b=form[l];
            int i=-1,j=-1;
            for(int k=0;k<p+q;k++)for(int r=0;r<p+q;r++)if(a[k]==b[r]){i=k;j=r;}
            assert(i>=0);
            vector<const Hit*> bins[83];
            for(auto& v:local[l])bins[v.ranks[j]].push_back(&v);
            for(auto& u:local[z])for(auto v:bins[u.ranks[i]]){
                if(u.panel==v->panel)continue;
                bool ok=true;
                for(int k=0;k<p+q;k++){
                    int w=v->ranks[k];
                    if(u.inv[w]!=-1 && u.inv[w]!=b[k]){ok=false;break;}
                    if(u.inv[w]==-1){
                        for(int c:a)if(b[k]==c){ok=false;break;}
                    }
                    if(!ok)break;
                }
                if(ok){
                    if(whole||(u.start>=23&&v->start>=23))cout<<u.panel<<' '<<u.start<<' '<<u.end<<' '<<v->panel<<' '<<v->start<<' '<<v->end<<' ';
                    all++;late+=u.start>=23 && v->start>=23;same+=z==l;
                }
            }
        }
        cout<<all<<' '<<late<<' '<<same<<'\n';
    }
}
