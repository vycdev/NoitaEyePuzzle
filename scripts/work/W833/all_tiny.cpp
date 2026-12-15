// Final control. Every ordered pair of 5-symbol panels over Z/6.
// A: normalized rows, exact support union. B: all rows, containment
// counts and subset inversion. Output only aggregate checks.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <ctime>
#include <numeric>
#include <vector>
using namespace std;
using Row=array<int,2>;
using Hist=array<int,64>;
using Total=array<long long,7>;
constexpr int KEYS=288*36*36*36;
struct Tables{
    vector<Row> lines,primitive;
    vector<pair<int,int>> legal,distinct;
    int lift[64][12]{},dot[36][36]{};
    int masks[36][36][6]{};
    int size[64]{};
    Tables(){
        for(int i=0;i<36;i++) for(int j=0;j<36;j++)
            dot[i][j]=(i/6*(j/6)+(i%6)*(j%6))%6;
        for(int p=0;p<=2;p++) for(int q=0;q<=3;q++){
            Row u{p!=2,p==2?1:p},v{q!=3,q==3?1:q};
            lines.push_back({(3*u[0]+4*v[0])%6,(3*u[1]+4*v[1])%6});
        }
        for(int i=0;i<12;i++) for(int j=0;j<i;j++)
            if(i%4!=j%4 && i/4!=j/4) distinct.emplace_back(i,j);
        for(int i=0;i<36;i++)
            if(gcd(gcd(i/6,i%6),6)==1) primitive.push_back({i/6,i%6});
        // Test the matrix by its image on all pairs.
        for(int i=0;i<24;i++) for(int j=0;j<24;j++){
            long long image=0;
            for(int t=0;t<36;t++) image|=1LL<<(6*dot[id(primitive[i])][t]+dot[id(primitive[j])][t]);
            if(image==(1LL<<36)-1) legal.emplace_back(i,j);
        }
        assert(legal.size()==288 && distinct.size()==36);
        for(int m=0;m<64;m++){
            size[m]=__builtin_popcount(m);
            for(int u=0;u<12;u++)
                for(int x=0;x<6;x++) if(m&(1<<x))
                    lift[m][u]|=1<<(((u<6?1:5)*x+u)%6);
        }
        // Masks on the two initial values, for each raw row and offset.
        for(int x=0;x<36;x++) for(int y=0;y<36;y++) for(int b=0;b<6;b++)
            masks[x][y][b]=(1<<((x+b)%6))|(1<<((y+b)%6));
    }
    static int id(Row r){return 6*r[0]+r[1];}
};
const Tables T;
struct Sparse{
    Hist cnt{};
    int keys[64],n=0;
    void add(int v){if(!cnt[v]++) keys[n++]=v;}
};
Hist projected(int u,int v,int w,int x){
    // Panels (u,v,s), (w,x,t), where each of u,v,w,x is a pair.
    Sparse sets[12];
    for(int i=0;i<12;i++){
        auto cur=T.dot[Tables::id(T.lines[i])];
        int initial=(1<<cur[u])|(1<<cur[w]);
        for(int k=0;k<36;k++){
            int m=initial|(1<<((cur[v]+T.dot[k][u])%6))|(1<<((cur[x]+T.dot[k][w])%6));
            for(int b:T.lift[m]) sets[i].add(b);
        }
    }
    Hist hist{};
    for(auto [i,j]:T.distinct){
        auto &a=sets[i],&b=sets[j];
        for(int r=0;r<a.n;r++){
            int left=a.keys[r],n=2*a.cnt[left];
            for(int s=0;s<b.n;s++){
                int right=b.keys[s];
                hist[left|right]+=n*b.cnt[right];
            }
        }
    }
    return hist;
}
Hist raw(int u,int v,int w,int x){
    // No normalization. For each of the 24 primitive current rows
    // and all previous coefficients and offsets, add the letter mask.
    Hist count[24]{};
    for(int i=0;i<24;i++){
        int a=T.primitive[i][0],b=T.primitive[i][1];
        auto f=[&](int z){return a*(z/6)+b*(z%6);};
        auto start=T.masks[f(u)%6][f(w)%6];
        int lv=f(v),rx=f(x);
        for(int c=0;c<6;c++) for(int d=0;d<6;d++){
            int m=(lv+c*(u/6)+d*(u%6))%6;
            int n=(rx+c*(w/6)+d*(w%6))%6;
            auto next=T.masks[m][n];
            for(int e=0;e<6;e++) ++count[i][start[e]|next[e]];
        }
        // For each chart, count rows completely contained in it.
        for(int h=1;h<64;h*=2) for(int j=0;j<64;j+=2*h)
            for(int k=j;k<j+h;k++) count[i][k+h]+=count[i][k];
        assert(count[i][63]==216);
    }
    Hist chart{};
    for(auto [i,j]:T.legal) for(int k=0;k<64;k++) chart[k]+=count[i][k]*count[j][k];
    assert(chart[63]==KEYS);
    for(int h=32;h>0;h/=2) for(int mask=63;mask>=0;mask--)
        if(mask&h) chart[mask]-=chart[mask^h];
    return chart;
}
void print(const Total& t){
    for(auto k:t) printf(" %lld",k);
    puts("");
}
int main(){
    clock_t start=clock();
    Total widths{},base{},keys{},forced{};
    int checked=0;
    for(int u=0;u<36;u++){
        for(int w=0;w<36;w++) for(int v=0;v<36;v++) for(int x=0;x<36;x++){
            Hist a=projected(u,v,w,x),b=raw(u,v,w,x);
            assert(a==b && accumulate(a.begin(),a.end(),0)==KEYS);
            ++checked;
            int best=7;
            for(int h=1;h<64;h++) if(a[h]) best=min(best,T.size[h]);
            base[best]++;
            for(int s=0;s<6;s++) for(int t=0;t<6;t++){
                int extra=(1<<s)|(1<<t);
                int opt=7;
                for(int h=1;h<64;h++) if(b[h]){
                    int k=T.size[h|extra];
                    keys[k]+=b[h];
                    opt=min(opt,k);
                }
                widths[opt]++;
                if(opt>best) forced[opt]++;
            }
        }
        if(u%6==5) fprintf(stderr,"%d paired inputs checked, %.3f CPU s\n",checked,double(clock()-start)/CLOCKS_PER_SEC);
    }
    print(base);print(widths);print(forced);print(keys);
}
