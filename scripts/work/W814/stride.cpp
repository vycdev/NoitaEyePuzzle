// Both endpoints read from one affine traversal of the generated list.
#include "multiple.cpp"
namespace {
struct Sweep{
    int n;
    Deck stepped{};
    vector<Wide> masks;
    // v and u are intercepts in units of the step, not the original
    // coordinates. Every nonzero step permutes the field.
    Sweep(const Input&p,int a):n(p.n){
        Deck where{};
        for(int i=0;i<n;i++){
            stepped[i]=p.q[a*i%n];
            where[stepped[i]]=i;
        }
        vector<pair<int,Wide>> nodes;
        for(int h=0;h<p.H;h++){
            Deck live{};
            copy(p.b,p.b+n,live.begin());
            int earlier[T];
            Wide set1=0,set2=0;
            for(int t=0;t<p.L;t++){
                int g=p.row[h][t];
                int x=p.where[g];
                for(int j=0;j<t;j++){
                    int r=earlier[j];
                    x=p.inv[x];
                    set1|=bit((where[x]+n-r)%n);
                }
                int r=find(live.begin(),live.begin()+n,g)-live.begin();
                assert(r==x);
                earlier[t]=r;
                // Reverse check, walk the unmarked gather back to
                // the source, testing the intercept at each step.
                int y=r;
                for(int j=t-1;j>=0;j--){
                    int old=p.step[j][p.where[p.row[h][j]]];
                    int ix=find(stepped.begin(),stepped.begin()+n,y)-stepped.begin();
                    set2|=bit((ix+n-old)%n);
                    y=p.s[y];
                }
                assert(set1==set2 && p.b[y]==g);
                if(p.rep[t][h]==h) nodes.emplace_back(r,set1);
                auto prev=live;
                for(int j=0;j<n;j++) live[j]=prev[p.s[j]];
            }
        }
        for(auto [r,U]:nodes) for(auto [j,V]:nodes){
            if(p.s[j]!=r){assert(p.inv[r]!=j);continue;}
            Wide m=U|V|bit((where[j]+n-r)%n);
            if(m==p.all) continue;
            Wide alt=U|V;
            for(int k=0;k<n;k++) if(stepped[(r+k)%n]==p.inv[r]) alt|=bit(k);
            assert(alt==m);
            masks.push_back(m);
        }
        sort(masks.begin(),masks.end(),[](Wide u,Wide v){return sizeOf(u)<sizeOf(v);});
    }
    Wide possible(int u)const{
        Wide ans=bit(n)-bit(u+1);
        for(auto m:masks) if(!(m&bit(u))){
            ans&=m;
            if(!ans) break;
        }
        return ans;
    }
};
}
extern "C" int stride(int n,int H,int L,const Byte*b,const Byte*s,const Byte*q,const Byte*w,
                      int *z,int *residual,int cap,const Byte*known,int a0,int u0,int v0){
    Input p(n,H,L,b,s,q,w);
    int left=0;
    for(int a=1;a<n;a++){
        if(a0 && a0!=a) continue;
        Sweep sweep(p,a);
        for(int u=0;u<n-1;u++){
            if(known && u!=u0) continue;
            Wide mask=sweep.possible(u);
            if(known){
                assert(mask&bit(v0));
                mask=bit(v0);
            }
            z[0]+=n-u-1-sizeOf(mask);
            if(!mask) continue;
            Deck rotated{};
            for(int i=0;i<n;i++) rotated[i]=sweep.stepped[(i+u)%n];
            Input cell=p;
            cell.q=rotated.data();
            // The common powers and panel representatives do not
            // depend on Q. The earlier one-anchor clauses are unused.
            for(;mask;mask&=mask-1){
                int v=first(mask);
                Bound bound(cell,bit(v-u));
                if(bound.quick()){assert(!known);z[1]++;continue;}
                if(bound.test(known)){assert(!known);z[2]++;continue;}
                if(left<cap){
                    residual[3*left]=a;
                    residual[3*left+1]=u;
                    residual[3*left+2]=v;
                }
                left++;
            }
        }
    }
    return left;
}
