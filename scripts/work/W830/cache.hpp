// The coefficient of each equation depends only on the supplied excerpt.
// Cache the elimination plan per observation and mask of missing rows.
struct Plan {
    uint64_t missing=0;
    int pivot=-2,k=0,scale=0;
    U column[30],coeff[30];
    Vec row;
};
struct Cached {
    int a,p,h=0;
    Plan plans[128];
    int stack[31]{},rhs[31]{},reciprocal[84]{};
    const Plan *lead[31]{};
    Cached(int a,int p):a(a),p(p) {
        for(int i=1;i<p;++i) for(int j=1;j<p;++j) if(i*j%p==1) reciprocal[i]=j;
    }
    void reset(){for(auto &z:plans) z.pivot=-2;}
    void undo(int mark){while(h>mark) lead[stack[--h]]=nullptr;}
    bool add(int id,uint64_t skipped,const Vec &src,int b){
        Plan &z=plans[id];
        if(z.pivot==-2 || z.missing!=skipped){
            z.missing=skipped; z.pivot=-1; z.k=0;
            Vec v=src;
            for(int j=0;j<a;++j) if(v[j]){
                auto w=lead[j];
                if(w){
                    int f=p-v[j];
                    z.column[z.k]=j; z.coeff[z.k++]=f;
                    for(int t=j+1;t<a;++t) v[t]=(v[t]+f*w->row[t])%p;
                } else {
                    z.pivot=j; z.scale=reciprocal[v[j]];
                    for(int t=j+1;t<a;++t) z.row[t]=v[t]*z.scale%p;
                    break;
                }
            }
        }
        for(int k=0;k<z.k;++k) b+=z.coeff[k]*rhs[z.column[k]];
        if(z.pivot<0) return b%p==0;
        lead[z.pivot]=&z;
        rhs[z.pivot]=b*z.scale%p;
        stack[h++]=z.pivot;
        return true;
    }
};
