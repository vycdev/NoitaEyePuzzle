// Degree and marginal-frequency certificates. No assignment of chart names.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <numeric>
#include <vector>
using namespace std;
using Line = array<int,83>;
using Matrix = array<int,6889>;
using State = array<int,10000>;
struct Graph {
    Line out{},in{};
    void edge(int a,int b){out[a]++;in[b]++;}
    Line projection(int a,int b) const {
        Line v;
        for(int i=0;i<83;i++) v[i]=a*out[i]+b*in[i];
        return v;
    }
};
struct Check {
    int a,b,top;
    Line target;
    array<int,1400> tails{};
    Check(const Graph &g,int x,int y):a(x),b(y),target(g.projection(a,b)){
        sort(target.begin(),target.end());
        top=target.back();
        for(int n:target) for(int j=1;j<=n;j++) tails[j]++;
    }
    int bound(const Graph &g) const {
        Line v=g.projection(a,b);
        // Independent integration of threshold deficits, using unsorted bins.
        int freq[1400];
        fill(freq,freq+top+1,0);
        for(int t:v) ++freq[min(top,t)];
        int sum=0,supply=0;
        for(int j=top;j>=1;j--){
            supply+=freq[j];
            sum+=max(0,tails[j]-supply);
        }
        sort(v.begin(),v.end());
        int direct=0;
        for(int i=0;i<83;i++) direct+=max(0,target[i]-v[i]);
        assert(sum==direct);
        return (sum+a+b-1)/(a+b);
    }
};
int support(const Line &d){return 83-count(d.begin(),d.end(),0);}
using Triple=array<int,3>;
Triple compare(const Graph &observed,const vector<Check>& checks,const Graph &g){
    Triple ans={max({0,support(observed.out)-support(g.out),support(observed.in)-support(g.in)}),0,0};
    for(auto &c:checks){
        int n=c.bound(g);
        if(!c.a || !c.b) ans[1]=max(ans[1],n);
        ans[2]=max(ans[2],n);
    }
    assert(ans[0]<=ans[1] && ans[1]<=ans[2]);
    return ans;
}
array<int,4> endpoint(Line counts){
    const int top=*max_element(counts.begin(),counts.end());
    vector<int> tail(top+1);
    for(int v:counts) for(int j=1;j<=v;j++) tail[j]++;
    sort(counts.begin(),counts.end());
    array<int,4> answer={support(counts),0,0,0};
    int i=1;
    for(int q:{30,52,67,83}){
        int excess=0;
        for(int t:tail) excess+=max(0,t-q);
        assert(excess==accumulate(counts.begin(),counts.end()-q,0));
        if(q<83) answer[i++]=excess;
        else assert(excess==0);
    }
    return answer;
}
// Forward walk by independent 2-place components and inverse by single digits.
State translation(int k,bool digit){
    State perm;
    for(int x=0;x<10000;x++){
        int y=(x+k)%10000;
        if(digit){
            y=0;
            for(int d:{1,100}){
                int a=x/d%100,b=k/d%100;
                y+=d*((a%10+b%10)%10+10*((a/10+b/10)%10));
            }
        }
        int z=(y-k+10000)%10000;
        if(digit){
            z=0;
            for(int d:{1,10,100,1000}) z+=d*((10+y/d%10-k/d%10)%10);
        }
        assert(z==x);
        perm[x]=y;
    }
    return perm;
}
template<size_t N> array<int,N> image(const State &perm){
    array<int,N> f{};
    array<bool,N> used{};
    for(int x=0;x<(int)N;x++){
        int y=perm[x];
        while(y>=(int)N)y=perm[y];
        assert(!used[y]);
        used[y]=true;
        f[x]=y;
    }
    return f;
}
int main(){
    Matrix weights;
    Line cls,tails;
    for(int &x:cls) if(scanf("%d",&x)!=1) return 1;
    for(int &x:weights) if(scanf("%d",&x)!=1) return 1;
    for(int &x:tails) if(scanf("%d",&x)!=1) return 1;
    Graph observed;
    for(int x=0;x<6889;x++) if(weights[x]){
        assert(x/83!=x%83);
        observed.edge(x/83,x%83);
    }
    vector<Check> checks;
    for(int a=0;a<=8;a++) for(int b=0;b<=8;b++)
        if(gcd(a,b)==1) checks.emplace_back(observed,a,b);
    // All non-coprime projections are positive multiples.
    for(bool digit:{true,false}) for(int k=0;k<10000;k++){
        State step=translation(k,digit);
        Matrix f=image<6889>(step);
        Line single=image<83>(step);
        Matrix classes;
        Line normal{},reverse{};
        for(int x=0;x<6889;x++){
            int a=x/83,b=x%83,y=f[x],r=y%83*83+y/83;
            classes[y]=max(cls[a],cls[b]);
            normal[a]+=weights[y]; normal[b]+=weights[y];
            reverse[a]+=weights[r]; reverse[b]+=weights[r];
        }
        for(int i=0;i<83;i++){
            normal[i]+=tails[single[i]];
            reverse[i]+=tails[single[i]];
        }
        for(auto counts:{normal,reverse})
            for(int n:endpoint(counts)) printf("%d ",n);
        for(int p=0;p<3;p++){
            Graph g,h,both;
            for(int y=0;y<6889;y++){
                int a=y/83,b=y%83;
                if(a==b) continue;
                if(classes[y]<=p){
                    g.edge(a,b);
                    h.edge(b,a);
                }
                if(classes[y]<=p || classes[b*83+a]<=p) both.edge(a,b);
            }
            for(const auto &candidate:{g,h,both})
                for(int v:compare(observed,checks,candidate)) printf("%d ",v);
        }
        puts("");
    }
}
