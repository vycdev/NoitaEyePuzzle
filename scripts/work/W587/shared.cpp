#include <cassert>
#include <vector>
#include <algorithm>
using B=unsigned char;
extern "C" void shared(const B *x,int n,const B *y,int m,int mod,B *status){
    int last[128],rank[128],code[128],mark[128],seen[128];
    std::fill_n(last,128,-1);
    std::fill_n(mark,128,-1);
    std::fill_n(seen,128,-1);
    std::vector<int> pos,prev;
    for(int j=0;j<n;++j)if(x[j]>=128){
        int a=(x[j]-128)%mod;
        pos.push_back(j);prev.push_back(last[a]);
        last[a]=j;
    }
    pos.push_back(n);
    int h=0;
    for(int s=0;s<=n-m;++s){
        while(pos[h]<s)++h;
        bool ok=true,inj=true,repeat=false;
        for(int i=h;pos[i]<s+m;++i){
            int a=(x[pos[i]]-128)%mod,b=y[pos[i]-s];
            if(mark[a]==s){
                repeat=true;
                if(rank[a]!=b){ok=false;break;}
            }
            if(seen[b]==s && code[b]!=a)inj=false;
            mark[a]=seen[b]=s;rank[a]=b;code[b]=a;
        }
        // Independent equality check via consecutive occurrences.
        bool accept=true,unique=true,again=false;
        for(int i=h;pos[i]<s+m;++i){
            if(prev[i]>=s){
                again=true;
                if(y[prev[i]-s]!=y[pos[i]-s]){accept=false;break;}
            }
        }
        if(accept){
            for(int i=h;pos[i]<s+m;++i)for(int j=h;j<i;++j)
                if(y[pos[i]-s]==y[pos[j]-s] && (x[pos[i]]-128)%mod!=(x[pos[j]]-128)%mod)unique=false;
        }
        assert(accept==ok && (!accept || (unique==inj && repeat==again)));
        status[s]=ok?(1+2*inj+4*repeat):0;
    }
}
