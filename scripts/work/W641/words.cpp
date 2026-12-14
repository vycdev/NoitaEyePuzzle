// Track only the last two ranks and folded letter context. No traceback.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
constexpr int M=83;
bool grams[30*30*30*30];
int letter[M];
bool ok[M];

int test(const Row& y,const Row& S,const Row& u,const Row& v,bool language,bool inverse){
    // State codec: newest two source ranks, then last three nonzero letter
    // codes, then consecutive nonletter count. 83^2*27000*4 fits int.
    set<int> layer{(66*M+66)*108000},next;
    int work=0;
    for(int t=0;t<(int)y.size();t++){
        int last=t?y[t-1]:66;
        next.clear();
        for(int state:layer){
            if(++work>1000000) return -1;
            int p=state/108000/M,q=state/108000%M;
            int h=state/4%27000,spaces=state%4;
            int shift=(u[t]*p+v[t]*q)%M;
            for(int i=0;i<(inverse?2:(int)S.size());i++){
                int x;
                if(inverse){
                    x=((i?last:y[t])+M-shift)%M;
                    if(!ok[x]) continue;
                }else{
                    x=S[i];
                    int r=(shift+x)%M;
                    if(r!=last && r!=y[t]) continue;
                }
                int tail=0;
                if(language){
                    int g=letter[x];
                    if(!g){
                        if(spaces==3) continue;
                        tail=4*h+spaces+1;
                    }else{
                        int word=30*h+g;
                        if(h>=900 && !grams[word]) continue;
                        tail=4*(word%27000);
                    }
                }
                next.insert((q*M+x)*108000+tail);
            }
        }
        if(next.empty()) return t;
        layer.swap(next);
    }
    return y.size();
}

int main(){
    for(int& code:letter) cin>>code;
    int size;
    cin>>size;
    while(size--){int idx; cin>>idx;grams[idx]=true;}
    int language,n,m,all;
    while(cin>>language>>n>>m>>all){
        Row y(n),S(m);
        for(int& v:y) cin>>v;
        fill(ok,ok+M,false);
        for(int& c:S){cin>>c;ok[c]=true;}
        int best=0,caps=0,passed=0,tests=0;
        string a="CORPUSHERMETICUM",b="HERMETICMUSEUM";
        for(int sw=0;sw<2;sw++,swap(a,b))
        for(int i=0;i<(int)a.size();i++) for(int h:{1,-1})
        for(int j=0;j<(int)b.size();j++) for(int k:{1,-1}){
            if(!all && tests) continue;
            Row u(n),v(n);
            for(int t=0;t<n;t++){
                u[t]=a[(i+2240+t*h)%a.size()]-64;
                v[t]=b[(j+2240+t*k)%b.size()]-64;
            }
            int f=test(y,S,u,v,language,false);
            int g=test(y,S,u,v,language,true);
            assert(f==g);
            best=max(best,f);caps+=f<0;passed+=f==n;tests++;
        }
        cout<<tests<<' '<<passed<<' '<<caps<<' '<<best<<endl;
    }
}
