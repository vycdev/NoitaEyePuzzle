// Necessary six-bit condition. Per clock, every older contribution
// is a multiple of u*2^k, common within a group of shared prefixes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using B=uint32_t;
constexpr int N=1400;
struct Node {
    int t=0;
    B legal=0;
    vector<pair<int,int>> edges;
};
struct Recent {
    int a,n,last=0;
    int D[30][82],F[30][30];
    vector<int> y[9];
    int lcp[9][9]{},order[9];
    B all;
    B charts[82]{};
    Node nodes[N];
    int count=1;
    bool read(){
        if(!(cin>>a>>n)) return false;
        assert(2<=a && a<=30 && n>0 && n<=9);
        all=(1u<<a)-1;
        for(int i=0;i<a;i++){
            for(int j=0;j<a;j++) cin>>F[i][j];
            for(int k=0;k<82;k++) cin>>D[i][k];
        }
        for(int p=0;p<n;p++){
            int len;
            cin>>len;
            last=max(last,len);
            y[p].resize(len);
            for(int &v:y[p]) cin>>v;
        }
        return true;
    }
    void tree(){
        nodes[0].legal=all;
        for(int p=0;p<n;p++){
            int i=0;
            for(int v:y[p]){
                B s=0;
                for(int r=0;r<a;r++) if(D[r][v]>=0) s|=1u<<r;
                nodes[i].legal&=s;
                int next=-1;
                for(auto e:nodes[i].edges) if(e.first==v) next=e.second;
                if(next<0){
                    assert(count<N);
                    next=count++;
                    nodes[i].edges.push_back({v,next});
                    nodes[next].t=nodes[i].t+1;
                    nodes[next].legal=all;
                }
                i=next;
            }
        }
    }
    B residue(B s,int g) const {
        B v=0;
        while(s){
            v|=s;
            s>>=g;
        }
        return v&((1u<<g)-1);
    }
    // A: evaluate all clocks at once, extending subtrees one edge per pass.
    pair<int,int> backward(int u){
        B cur[N],result[161],simple[161];
        fill_n(result,last,all);
        fill_n(simple,last,all);
        for(int i=0;i<count;i++){
            cur[i]=nodes[i].legal;
            if(nodes[i].t<last) simple[nodes[i].t]&=residue(cur[i],gcd(u,a));
        }
        for(int k=1;k<=6;k++){
            int shift=(u<<(k-1))%a;
            for(int i=0;i<count;i++){
                B s=all;
                for(auto edge:nodes[i].edges){
                    B b=cur[edge.second];
                    s&=b|(b>>shift)|((b<<(a-shift))&all);
                }
                // Children have larger indices, still holding level k-1.
                cur[i]=s;
                int t=nodes[i].t+k;
                if(t<last && (k==6 || i==0)) result[t]&=residue(s,gcd(a,u<<k));
            }
        }
        return {int(find(simple+1,simple+last,0)-simple),
                int(find(result+1,result+last,0)-result)};
    }
    void direct(){
        for(int r=0;r<a;r++) for(int j=0;j<a;j++) charts[F[r][j]]|=1u<<r;
        iota(order,order+n,0);
        sort(order,order+n,[&](int i,int j){return y[i]<y[j];});
        for(int i=0;i<n;i++) for(int j=0;j<n;j++){
            int &v=lcp[i][j];
            while(v<int(min(y[i].size(),y[j].size())) && y[i][v]==y[j][v]) v++;
        }
    }
    // B: sorted panels grouped by common prefix lengths, one target
    // clock at a time. Use individual rows, no mask rotations.
    int first(int u,bool recent){
        for(int t=1;t<last;t++){
            B rows[9];
            int who[9],used=0;
            for(int i=0;i<n;i++){
                int p=order[i];
                if(t>=int(y[p].size())) continue;
                if(used && lcp[p][who[used-1]]>=t) rows[used-1]&=charts[y[p][t]];
                else { who[used]=p; rows[used++]=charts[y[p][t]]; }
            }
            int depth=recent ? min(t,6) : 0;
            for(int step=0;step<depth;step++){
                int number=0,delta=(u<<step)%a;
                for(int i=0;i<used;i++){
                    int p=who[i];
                    B v=rows[i];
                    for(B b=rows[i];b;b&=b-1) v|=1u<<((__builtin_ctz(b)+a-delta)%a);
                    if(number && lcp[p][who[number-1]]>=t-step-1) rows[number-1]&=v;
                    else { who[number]=p; rows[number++]=v; }
                }
                used=number;
            }
            B common=all;
            int g=gcd(a,u<<depth);
            for(int i=0;i<used;i++){
                B possible=0;
                for(B b=rows[i];b;b&=b-1) possible|=1u<<(__builtin_ctz(b)%g);
                common&=possible;
            }
            if(!common) return t;
        }
        return last;
    }
    void run(){
        auto t0=clock();
        tree();
        vector<pair<int,int>> a1;
        for(int u=1;u<a;u++) a1.push_back(backward(u));
        auto t1=clock();
        direct();
        for(int u=1;u<a;u++){
            int s=first(u,false),t=first(u,true);
            assert(a1[u-1]==make_pair(s,t));
            assert(t<=s && a1[a-u-1]==a1[u-1]);
        }
        auto t2=clock();
        cout<<double(t1-t0)/CLOCKS_PER_SEC<<' '<<double(t2-t1)/CLOCKS_PER_SEC;
        for(auto q:a1) cout<<' '<<q.first<<' '<<q.second;
        cout<<endl;
    }
};
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(;;){
        Recent o;
        if(!o.read()) break;
        o.run();
    }
}
