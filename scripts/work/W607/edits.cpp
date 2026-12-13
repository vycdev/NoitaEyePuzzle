#include <array>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cassert>
#include <iostream>
using namespace std;
using Row=array<int,9>;
using Mask=unsigned __int128;
struct Q { Row v; Mask mask; int total; };
vector<int> F[9];
int cost[9][136][136],again[9][136][136];
int pos(int x){return max(0,x);}
int main(){
    int n;
    while(cin>>n){
        bool stop=n<0;
        if(stop)n=-n;
        Row count[83]{};
        int maxcell=0;
        for(int j=0;j<9;j++){
            int m,l; cin>>m;
            F[j].resize(m);
            for(auto &b:F[j]) cin>>b;
            cin>>l;
            maxcell=max(maxcell,l);
            for(int i=0;i<l;i++){int x; cin>>x; count[x][j]++;}
            for(int a=0;a<=l;a++)for(int b=0;b<=l;b++){
                int d=a+b;
                for(int k=0;k<m;k++) d=min(d,pos(a-k)+pos(b-F[j][k]));
                cost[j][a][b]=d;
                // Alternative dynamic program: remove one G or Ö at a time.
                int w=0;
                if(a>=m||b>F[j][a]){
                    w=a+b;
                    if(a) w=min(w,1+again[j][a-1][b]);
                    if(b) w=min(w,1+again[j][a][b-1]);
                }
                again[j][a][b]=w;
                assert(w==d);
            }
        }
        assert(maxcell<=135);
        vector<Q> groups;
        for(int a=0;a<n;a++) for(int b=0;b<a;b++) for(int c=0;c<b;c++) for(int d=0;d<c;d++){
            Row v{};
            Mask mask=0;
            for(int i:{a,b,c,d}){
                mask|=Mask(1)<<i;
                for(int j=0;j<9;j++) v[j]+=count[i][j];
            }
            groups.push_back({v,mask,accumulate(v.begin(),v.end(),0)});
        }
        assert(groups.size()==size_t(n*(n-1)*(n-2)*(n-3)/24));
        sort(groups.begin(),groups.end(),[](auto &a,auto &b){return a.total<b.total;});
        vector<int> h={0};
        for(auto &f:F){
            vector<int> z(f.size()+h.size()-1);
            for(int i=0;i<int(f.size());i++) for(int j=0;j<int(h.size());j++)
                z[i+j]=max(z[i+j],f[i]+h[j]);
            h=z;
        }
        auto maxB=[&](int a,int cap){
            int b=-1;
            for(int i=0;i<int(h.size());i++)if(pos(a-i)<=cap)b=max(b,h[i]+cap-pos(a-i));
            return b;
        };
        int best=2000;
        long long ways=0;
        for(auto &g:groups){
            if(g.total>=int(h.size())+best) break;
            int base=0;
            for(int j=0;j<9;j++) base+=cost[j][g.v[j]][0];
            if(base>best) continue;
            int limit=maxB(g.total,best);
            for(auto &o:groups){
                if(o.total>limit) break;
                if(o.mask&g.mask) continue;
                int v=0;
                for(int j=0;j<9&&v<=best;j++) v+=cost[j][g.v[j]][o.v[j]];
                if(v<best) {best=v; ways=0; limit=maxB(g.total,best);}
                ways+=v==best;
                if(stop&&!best){
                    for(int j=0;j<9;j++) assert(g.v[j]<int(F[j].size()) && o.v[j]<=F[j][g.v[j]]);
                    break;
                }
            }
            if(stop&&!best) break;
        }
        if(stop&&!best){cout<<0<<" -1"<<endl;continue;}
        // Independent threshold count. Grow Ö group one rank at a time.
        long long exact=0;
        auto visit=[&](auto &&self,const Q &g,int x,int left,Row o)->void{
            int v=0;
            for(int j=8;j>=0;j--) v+=again[j][g.v[j]][o[j]];
            if(v>best) return;
            if(!left){assert(v==best);exact++;return;}
            for(int i=x;i<=n-left;i++) if(!(g.mask>>i&1)){
                Row w=o;
                for(int j=0;j<9;j++) w[j]+=count[i][j];
                self(self,g,i+1,left-1,w);
            }
        };
        for(auto &g:groups) visit(visit,g,0,4,{});
        assert(ways>0 && exact==ways);
        cout<<best<<" "<<ways<<endl;
    }
}
