// Existence of normalized paths under predecessor avoidance, with free phases.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Row=vector<int>;
constexpr int M=83;
int seen[136][M][M],stamp=0;
long long work;
bool capped;
int mode; // 0 bump, 1 arbitrary collision, 2/3 sorted, 4/5 cyclic. Odd = index for Y
bool X,legal[M];
int mod;
Row wire,allowed;
int prev_rank[136],index_rank[136],u[136],v[136];
int longest;
bool reverse_mode;

bool visit(int t,int p,int q){
    longest=max(longest,t);
    if(t==(int)wire.size()) return true;
    if(seen[t][p][q]==stamp) return false;
    seen[t][p][q]=stamp;
    if(++work>20000000) {capped=true;return false;}
    int shift=(p*u[t]+q*v[t])%mod;
    int y=wire[t],last=prev_rank[t];
    if(reverse_mode){
        int raw=mode<2?y:index_rank[t];
        int x=(raw+mod-shift)%mod;
        int feedback=(mode>=2 && mode%2)?raw:y%mod;
        if(legal[x] && visit(t+1,q,X?x:feedback)) return true;
        if(mode==1 || (mode==0 && (last+1)%83==y)){
            x=(last+83-shift)%83;
            if(legal[x] && visit(t+1,q,X?x:y)) return true;
        }
    } else {
        for(int x:allowed){
            int raw=(x+shift)%mod;
            int emit=raw;
            if(mode<2){
                if(raw==last) emit=mode==0?(last+1)%83:y;
            }else if(mode<4){
                if(raw>=last) emit++;
            }else emit=(last+1+raw)%83;
            if(emit!=y) continue;
            int next=mode>=2 && mode%2?raw:emit%mod;
            if(visit(t+1,q,X?x:next)) return true;
            if(capped) break;
        }
    }
    return false;
}

int solve(int i,int h,int j,int k,int sw){
    string l="CORPUSHERMETICUM",r="HERMETICMUSEUM";
    if(sw) swap(l,r);
    for(int t=0;t<(int)wire.size();t++){
        u[t]=l[(i+2240+h*t)%int(l.size())]-64;
        v[t]=r[(j+2240+k*t)%int(r.size())]-64;
    }
    longest=0;
    ++stamp;
    visit(0,66,66);
    return longest;
}
int main(){
    int n,m,both;
    while(cin>>mode>>X>>n>>m>>both){
        mod=mode<2?83:82;
        wire.resize(n);
        for(int t=0;t<n;t++){
            cin>>wire[t];
            int last=prev_rank[t]=t?wire[t-1]:66;
            assert(last!=wire[t]);
            index_rank[t]=mode<4?wire[t]-(wire[t]>last):(wire[t]+82-last)%83;
        }
        fill(legal,legal+M,false);
        allowed.resize(m);
        for(int& x:allowed){cin>>x;assert(x<mod);legal[x]=true;}
        if(!both){work=0;capped=false;cout<<"reset\n";continue;}
        int best=-1,full=0,done=0,printed=-1;
        for(int sw:{0,1}) for(int i=0;i<(sw?14:16);i++) for(int h:{1,-1})
        for(int j=0;j<(sw?16:14);j++) for(int k:{1,-1}){
            if(capped) break;
            reverse_mode=true;
            int a=solve(i,h,j,k,sw);
            reverse_mode=false;
            int b=solve(i,h,j,k,sw);
            if(capped) break;
            assert(a==b);
            if(!sw && !i && !j && h==1 && k==1) printed=a;
            best=max(best,a);
            full+=a==n;
            done++;
            if(both==2) goto finish;
        }
        finish:
        cout<<best<<' '<<full<<' '<<done<<' '<<printed<<' '<<work<<' '<<capped<<'\n';
    }
}
