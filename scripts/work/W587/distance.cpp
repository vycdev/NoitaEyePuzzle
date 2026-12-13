// Anonymous equality-pattern deletion distance. Rows and columns are local
// equality classes. Discard all work arrays after certifying a scalar count.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>
using Byte=unsigned char;
constexpr int N=84;
struct Score {
    int retained,ties,run,start;
    void update(int value,int r,int i){
        if(value>retained){retained=value;ties=0;run=r;start=i;}
        if(value==retained)++ties;
    }
};
struct Work {
    int weight[N][N]={},neighbor[N][N],degree[N]={};
    int left[N],right[N],to[N],from[N],n;
    int rows[N],cols[N],rmax[N],nc=0;
    bool seen[N];
    int via[N],slack[N],prev[N],queue[N],tight[N];
    void augment(int root){
        // Maintain a tree of tight edges. Decrease row prices until we
        // reach a free column, or can release a zero-price row.
        std::fill_n(seen,N,false);
        std::fill_n(slack,N,10000);
        int tail=1,head=0,t=0;
        queue[0]=root;
        int finish=-1,empty=-1;
        while(true){
            while(head<tail){
                int a=queue[head++];
                if(!left[a]){empty=a;break;}
                for(int j=0;j<degree[a];++j){
                    int b=neighbor[a][j];
                    if(seen[b])continue;
                    int d=left[a]+right[b]-weight[a][b];
                    if(d<slack[b]){slack[b]=d;via[b]=a;}
                    if(d==0){
                        seen[b]=true;
                        tight[t++]=b;
                        if(from[b]<0){finish=b;break;}
                        queue[tail++]=from[b];
                    }
                }
                if(finish>=0)break;
            }
            if(finish>=0 || empty>=0)break;
            int delta=10000;
            for(int i=0;i<tail;++i)delta=std::min(delta,left[queue[i]]);
            for(int i=0;i<nc;++i){
                int b=cols[i];
                if(!seen[b])delta=std::min(delta,slack[b]);
            }
            assert(delta>0);
            for(int i=0;i<tail;++i){
                int a=queue[i];
                left[a]-=delta;
                if(!left[a])empty=a;
            }
            for(int i=0;i<t;++i)right[tight[i]]+=delta;
            if(empty>=0)break;
            for(int i=0;i<nc;++i){
                int b=cols[i];
                if(!seen[b] && (slack[b]-=delta)==0){
                    seen[b]=true;
                    tight[t++]=b;
                    if(from[b]<0){finish=b;break;}
                    queue[tail++]=from[b];
                }
            }
            if(finish>=0)break;
        }
        if(empty>=0){
            finish=to[empty];
            to[empty]=-1;
        }
        while(finish>=0){
            int a=via[finish],old=to[a];
            to[a]=finish;
            from[finish]=a;
            finish=old;
        }
    }
    int solve(){
        std::fill_n(from,N,-1);
        std::fill_n(right,N,0);
        for(int i=0;i<n;++i){
            int a=rows[i];
            to[a]=-1;
            for(int j=0;j<degree[a];++j){
                int b=neighbor[a][j];
                if(from[b]<0 && left[a]==weight[a][b]){
                    to[a]=b;from[b]=a;break;
                }
            }
        }
        for(int i=0;i<n;++i)if(to[rows[i]]<0)augment(rows[i]);
        int primal=0,dual=0;
        for(int i=0;i<n;++i){
            int a=rows[i],b=to[a];
            if(b>=0){
                assert(from[b]==a && weight[a][b]>0);
                primal+=weight[a][b];
            }
            assert(left[a]>=0);
            dual+=left[a];
            for(int j=0;j<degree[a];++j){
                int v=neighbor[a][j];
                assert(left[a]+right[v]>=weight[a][v]);
            }
        }
        for(int i=0;i<nc;++i){
            assert(right[cols[i]]>=0);
            dual+=right[cols[i]];
        }
        assert(primal==dual);
        return primal;
    }
    void visit(const Byte *x,const Byte *y,int width,int r,int s,Score *scores,uint64_t *solved){
        n=nc=0;
        std::fill_n(rmax,N,0);
        int row=0,col=0;
        for(int j=0;j<width;++j){
            int a=x[j],b=y[j];
            assert(a<N && b<N);
            if(!degree[a]){rows[n++]=a;left[a]=0;}
            if(!rmax[b])cols[nc++]=b;
            int w=++weight[a][b];
            if(w==1)neighbor[a][degree[a]++]=b;
            if(w>left[a]){left[a]=w;++row;}
            if(w>rmax[b]){rmax[b]=w;++col;}
        }
        scores[1].update(row,r,s);scores[2].update(col,r,s);
        if(std::min(row,col)>=scores[0].retained){
            ++*solved;
            scores[0].update(solve(),r,s);
        }
        for(int i=0;i<n;++i){
            int a=rows[i];
            for(int j=0;j<degree[a];++j)weight[a][neighbor[a][j]]=0;
            degree[a]=0;
        }
    }
};
extern "C" void distance_scan(const Byte *x,int n,const Byte *y,int m,int run,Score *scores,uint64_t *solved){
    Work w{};
    for(int i=0;i<=n-m;++i)w.visit(x+i,y,m,run,i,scores,solved);
}
