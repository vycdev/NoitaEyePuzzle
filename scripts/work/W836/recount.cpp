// Independent accounting of short-run records on completed compilations.
// Traverse each path backwards. Two links have the same decoded letter
// exactly when they have the same image. Never construct a permutation.
#include "common.h"
struct Site {
    int up=-1,k=-1,rank=-1;
    Mask base=0;
    vector<int> out;
};
struct Audit {
    Input& d;
    vector<Site> g;
    uint64_t count=0;
    int L, pos[5],r[5],x[4],hist[5]{};
    Mask first,last;
    int val[4][31]{};
    explicit Audit(Input& source):d(source){}
    void reverseRows(int t){
        if(t<0){
            first|=bit(r[0]);last|=bit(r[L]);++count;
            return;
        }
        for(Mask f=g[pos[t]].base;f;f&=f-1){
            int a=low(f),b=val[t][a];
            bool ok=true;
            for(int j=t+1;j<L;j++){
                if((x[j]==b)!=(r[j+1]==r[t+1])){ok=false;break;}
            }
            if(ok){
                x[t]=b;r[t]=a;
                reverseRows(t-1);
            }
        }
    }
    void path(int p,int q){
        pos[0]=p;L=1;pos[1]=q;
        while(L<4 && g[pos[L]].out.size()==1){
            int z=g[pos[L]].out[0];pos[++L]=z;
        }
        hist[L]++;
        for(int t=0;t<L;++t){
            auto& v=g[pos[t]];
            for(Mask f=v.base;f;f&=f-1){
                int a=low(f);
                int row=pos[t]?(a+v.k)%d.A:a;
                val[t][a]=d.D[row][g[pos[t+1]].rank];
                assert(val[t][a]>=0);
            }
        }
        first=last=0;
        for(Mask f=g[pos[L]].base;f;f&=f-1){
            r[L]=low(f);
            reverseRows(L-1);
        }
        assert(first && last);
        g[p].base=first;
        g[pos[L]].base=last;
        int j=pos[L];
        if(g[j].out.size()==1)path(j,g[j].out[0]);
    }
    void run(){
        map<vector<int>,int> id;
        for(int p=0;p<int(d.Y.size());p++){
            vector<int> prev;
            int up=-1;
            for(int t=0;t<int(d.Y[p].size());t++){
                int k=d.K[p][t];
                auto [it,add]=id.emplace(prev,g.size());
                int i=it->second;
                if(add){
                    g.emplace_back();
                    g[i].base=bit(d.A+!t)-1;
                    g[i].k=k;
                    if(t && k<d.A){
                        g[i].up=up;g[i].rank=prev.back();
                        g[up].out.push_back(i);
                    }
                }
                int y=d.Y[p][t];
                for(Mask f=g[i].base;f;f&=f-1){
                    int a=low(f);
                    if(d.D[t?(a+k)%d.A:a][y]<0)g[i].base^=f&-f;
                }
                prev.push_back(y);
                up=i;
            }
        }
        int active=0,links=0;
        for(int i=0;i<int(g.size());i++){
            auto& z=g[i];
            active+=!i || z.up>=0 || !z.out.empty();
            links+=z.up>=0;
            if(z.up<0 || z.out.size()!=1)for(int q:z.out)path(i,q);
        }
        assert(hist[1]+2*hist[2]+3*hist[3]+4*hist[4]==links);
        cout<<d.tag<<" "<<count<<" "<<active;
        for(int i=1;i<=4;i++)cout<<" "<<hist[i];
        cout<<" "<<g.size()<<" "<<links<<" "<<cpu()-d.begin<<"\n";
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(true){
        Input d;
        if(!d.read())break;
        Audit(d).run();
    }
}
