// Exact threshold search. Vertices are supplied in descending cover frequency.
#include <bitset>
#include <cassert>
#include <cstdio>
#include <chrono>
#include <algorithm>
#include <vector>
#include <array>
using Clock=std::chrono::steady_clock;
using namespace std;
constexpr int N=116;
int n,d,target,upper;
unsigned char src[N],r[3403][N],covering[3403][N];
Clock::time_point start;
long long visits=0;
double elapsed(){return chrono::duration<double>(Clock::now()-start).count();}
int byte_in(){int x=getchar();assert(x>=0);return x;}
int number(){int a=byte_in(),b=byte_in();return a+256*b;}

template<int M>
struct Search {
    using Mask=bitset<M>;
    Mask edge[N][N],charge[N][N+1],possible[N+1],gain[N+1][N];
    int path[N],solution[N],answer,pruned[3]={};
    void prepare(){
        for(int i=n-1;i>=0;--i){
            possible[i]=possible[i+1];
            for(int j=i+1;j<n;++j){
                for(int v=0;v<d;++v){
                    if((src[i]==src[j])!=(r[v][i]==r[v][j])){
                        edge[i][j].set(v);
                        assert(covering[v][i]||covering[v][j]);
                        if(covering[v][i])charge[i][j].set(v);
                        if(covering[v][j])charge[j][i].set(v);
                    }
                }
                possible[i]|=edge[i][j];
            }
        }
        for(int j=0;j<n;++j)for(int i=n-1;i>=0;--i)charge[j][i]|=charge[j][i+1];
        if(n==116)assert(int(possible[0].count())==d);
    }
    bool done(int k,int score){
        if(score<target)return false;
        answer=score;
        copy(path,path+k,solution);
        return true;
    }
    bool dfs(int depth,int from,int left,Mask covered,Mask cross){
        ++visits; if(elapsed()>90)throw 1;
        const int need=target-int(covered.count());
        if(need<=0)return done(depth,int(covered.count()));
        if(int((covered|possible[from]|cross).count())<target){++pruned[0];return false;}
        if(left==1){
            for(int i=from;i<n;++i){
                path[depth]=i;
                if(done(depth+1,int((covered|gain[depth][i]).count())))return true;
            }
            return false;
        }
        // Every newly killed alternative has a cross edge or a future pair.
        // Its cost is covered by gain[j] or the charged endpoint of that pair.
        Mask miss=~covered;
        int top[N+1]={},total=0;
        for(int j=from;j<n;++j){
            int x=int(((gain[depth][j]|charge[j][from])&miss).count());
            if(x>top[left-1]){
                total+=x-top[left-1];
                int h=left-1;
                while(h>0&&top[h-1]<x){top[h]=top[h-1];--h;}
                top[h]=x;
                if(total>=need)break;
            }
        }
        if(total<need){++pruned[1];return false;}
        if(left==2){
            for(int i=from;i<n-1;++i){
                path[depth]=i;
                Mask c=covered|gain[depth][i];
                for(int j=i+1;j<n;++j){
                    path[depth+1]=j;
                    if(done(depth+2,int((c|gain[depth][j]|edge[i][j]).count())))return true;
                }
            }
            return false;
        }
        // Exclude the next vertex by skipping it in the loop. Rebound each
        // suffix before pursuing more expensive children.
        Mask all[N+1];
        for(int i=n-1;i>=from;--i)all[i]=all[i+1]|gain[depth][i];
        for(int i=from;i<=n-left;++i){
            if(int((covered|possible[i]|all[i]).count())<target){++pruned[2];break;}
            path[depth]=i;
            Mask next;
            for(int j=i+1;j<n;++j){
                gain[depth+1][j]=gain[depth][j]|edge[i][j];
                next|=gain[depth+1][j];
            }
            if(dfs(depth+1,i+1,left-1,covered|gain[depth][i],next))return true;
        }
        return false;
    }
    void run(){
        prepare();
        for(int k=2;k<=upper;++k){
            bool found=false;
            try {found=dfs(0,0,k,Mask(),Mask());}
            catch(int){printf("cap %d %lld %.6f\n",k,visits,elapsed());return;}
            printf("%s %d %lld %.6f",found?"sat":"unsat",k,visits,elapsed());
            if(found){
                printf(" %d",answer);
                for(int j=0;j<k;++j)printf(" %d",solution[j]);
            }
            puts("");
            if(found)return;
        }
    }
};
template<int M>void launch(){auto *s=new Search<M>();s->run();delete s;}
int main(){
    n=number();d=number();target=number();upper=number();
    assert(n<=N&&d<=3403&&upper<=n&&target>0);
    for(int i=0;i<n;++i)src[i]=byte_in();
    for(int j=0;j<d;++j)for(int i=0;i<n;++i)r[j][i]=byte_in();
    for(int j=0;j<d;++j)for(int i=0;i<n;++i)covering[j][i]=byte_in();
    start=Clock::now();
    if(d<=512)launch<512>();
    else if(d<=1024)launch<1024>();
    else if(d<=1536)launch<1536>();
    else if(d<=2048)launch<2048>();
    else launch<3456>();
}
