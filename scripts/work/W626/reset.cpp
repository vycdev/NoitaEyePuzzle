#include <algorithm>
#include <vector>
#include <cassert>
using namespace std;

static vector<int> previous(int n,const int *x){
    vector<int> last(4096,-100000),a(n);
    for(int i=0;i<n;++i){
        assert(x[i]>=0 && x[i]<4096);
        a[i]=last[x[i]];last[x[i]]=i;
    }
    return a;
}
// For an interval to satisfy both implications, its start must exceed both
// previous positions whenever they disagree. Store forward segment counts.
extern "C" void resets(int n,int *x,int *cut,int m,int *y,int *out,int *suffix){
    auto a=previous(n,x),b=previous(m,y);
    vector<int> bound(n);
    for(int j=0;j<n;++j)bound[j]=(j==0 || cut[j])?j:bound[j-1];
    for(int d=1-m;d<n;d++){
        int lo=max(0,-d),hi=min(m,n-d);
        bool full=lo==0 && hi==m;
        int sa=0,sb=0,na=1,nb=1,from=lo;
        for(int j=lo;j<hi;j++){
            int u=a[d+j]-d,v=b[j];
            if(u!=v){
                int f=max(u,v);
                from=max(from,f+1);
                if(f>=sa){sa=j;++na;}
                if(f>=sb){
                    sb=bound[d+j]-d;
                    if(sb<=f){nb=0;sb=m;}
                    else ++nb;
                }
            }
            int len=j+1-from;
            if(len>suffix[2*j]){suffix[2*j]=len;suffix[2*j+1]=d+from;}
        }
        if(full){out[2*d]=na;out[2*d+1]=nb;}
    }
}
// Opposite traversal using explicit class-to-class consistency at every step.
// For a failed word extension, restart before the word and test it by itself.
extern "C" void backward(int n,int *x,int *cut,int m,int *y,int *out,int *suffix){
    int seen[4096]={},pos[4096],tag[83]={},ix[83];
    for(int d=1-m;d<n;d++){
        int lo=max(0,-d),hi=min(m,n-d);
        int right=hi,ea=hi,eb=hi,na=1,nb=1,end=hi;
        int id=d+m;
        for(int j=hi-1;j>=lo;j--){
            if(cut[d+j+1])end=j+1;
            int a=x[d+j],b=y[j];
            int i=seen[a]==id?pos[a]:m,k=tag[b]==id?ix[b]:m;
            int stop=m;
            if(i<hi && b!=y[i])stop=i;
            if(k<hi && a!=x[d+k])stop=min(stop,k);
            seen[a]=tag[b]=id;
            pos[a]=ix[b]=j;
            right=min(right,stop);
            if(stop<ea){ea=j+1;na++;}
            if(stop<eb){
                eb=end;
                if(stop<end){nb=0;eb=-1;}
                else nb++;
            }
            suffix[j]=max(suffix[j],right-j);
        }
        if(lo==0 && hi==m){out[2*d]=na;out[2*d+1]=nb;}
    }
}
