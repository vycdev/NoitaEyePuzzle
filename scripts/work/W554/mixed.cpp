// Gray-code traversal of all two-step mixtures. Scores from linked inversions.
#include <iostream>
#include <array>
#include <algorithm>
#include <cassert>
using namespace std;
using I=long long;
constexpr int K=32*29*2;
using Scores=array<I,K>;
Scores parts[32][9];
int hist[5][6];
struct Choice {
    I gap=-1000000000000LL;
    int a=0,b=0,mask=0,win=0;
    void print(){cout<<gap<<" "<<a+1<<" "<<b+1<<" "<<mask<<" "<<win+1<<"\n";}
};
int main(){
    for(auto& step:parts) for(auto& panel:step) for(I& v:panel) cin>>v;
    static bool invalid[32][32][512];
    int num;cin>>num;
    while(num--){
        int a,b,m;cin>>a>>b>>m;
        invalid[a][b][m]=true;
    }
    assert(cin);
    Choice selected,check[5];
    constexpr I inf=1000000000000LL;
    for(int a=0;a<32;a++) for(int b=a+1;b<32;b++){
        Scores current{};
        for(auto& panel:parts[a]) for(int i=0;i<K;i++) current[i]+=panel[i];
        for(int t=1;t<512;t++){
            int mask=t^(t>>1),j=__builtin_ctz(t);
            bool on=(mask>>j)&1;
            auto& plus=parts[on?b:a][j];
            auto& minus=parts[on?a:b][j];
            for(int i=0;i<K;i++) current[i]+=plus[i]-minus[i];
            if(mask==511||invalid[a][b][mask]) continue;
            int n=__builtin_popcount(mask),k=min(9-n,n),minor=n<5?b:a,major=n<5?a:b;
            I top=-inf,runner=-inf,besthead=-inf,secondhead=-inf,minorval=-inf;
            int win=-1;
            for(int s=0;s<32;s++){
                I high=-inf,next=-inf;
                for(int h=0;h<29;h++){
                    int i=s*58+2*h;
                    I v=max(current[i],current[i+1]);
                    if(v>high) next=high,high=v;
                    else next=max(next,v);
                }
                if(s==minor) minorval=high;
                if(high>top){
                    runner=top;top=high;win=s;besthead=high;secondhead=next;
                }else runner=max(runner,high);
            }
            int label=top-runner<=2000?3:win==major?0:win==minor?1:2;
            hist[k][label]++;
            if(label!=3 && besthead-secondhead<=2000) hist[k][4+(besthead!=secondhead)]++;
            if(!check[k].mask) check[k]={top-runner,a,b,mask,win};
            I gap=minorval-(win==minor?runner:top);
            if(k==3 && (gap>selected.gap || (gap==selected.gap &&
                a==selected.a && b==selected.b && mask<selected.mask)))
                selected={gap,a,b,mask,win};
        }
    }
    for(int k=1;k<=4;k++){
        for(int n:hist[k]) cout<<n<<" ";
        check[k].print();
    }
    selected.print();
}
