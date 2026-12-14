// First-zero traversal. A path is a box of phase domains. Remove each possible
// separator when continuing the current word as letters. No letter-count cutoff.
#include "breaks.hpp"
struct Forward:Tally{
#ifdef W749_EDIT
    int exception;
#endif
    struct Test{int r,v;bool fault;};
    struct Word{
        Test check[33];
        int len;
        unsigned char hit[MAXD][82];
    };
    Word words[9][200];
    Bits dom[MAXD];
    int value[MAXD];
    void book(const vector<vector<int>>& dict){
        U id=0;
        for(const auto& w:dict)for(int sp=0;sp<82;sp++,id++){
            for(int i=0;i<data->n;i++){
                auto &b=data->p[order[i]];
                int j=0,t=0;
                for(;t<b.n;t++){
                    int a=b.table[t-j][j];
                    if((a<0?~a:a)==(w[j%w.size()]+sp)%82){
                        if(j==0)break;
                        j=0;
                    }else if(j==32||a<0)break;
                    else ++j;
                }
                if(t<b.n)break;
                pass[i].single(id);
            }
        }
        visits=id;
    }
    void search(){
        for(int i=0;i<data->n;i++){
            const auto& p=data->p[order[i]];
            for(int t=0;t<p.n;t++){
                Word &row=words[i][t];
                row.len=min(p.n-t,data->w+1);
                for(int r=0;r<d;r++)fill(row.hit[r],row.hit[r]+data->m,63);
                for(int j=0;j<row.len;j++){
                    int a=p.table[t][j];
#ifdef W749_EDIT
                    int r=j==exception?d-1:j%(d-1);
                    int off=j==exception?0:step*(j/(d-1));
                    int v=((a<0?~a:a)-off%data->m+data->m)%data->m;
                    row.check[j]={r,v,a<0};
                    if(row.hit[r][v]==63)row.hit[r][v]=j;
#else
                    int v=((a<0?~a:a)-(j/d)*step%data->m+data->m)%data->m;
                    row.check[j]={j%d,v,a<0};
                    if(row.hit[j%d][v]==63)row.hit[j%d][v]=j;
#endif
                    if(a<0)row.len=j+1;
                }
            }
        }
        for(int r=0;r<d;r++)dom[r]=bit(data->m)-1;
        split(0,0,0,0);
    }
    void exact(int i,int t,U id){
        for(;i<data->n;i++,t=0){
            int n=data->p[order[i]].n;
            while(t<n){
                const Word &row=words[i][t];
                int j=63;
                for(int r=0;r<d;r++)j=min(j,int(row.hit[r][value[r]]));
                if(!j)return;
                if(j==63){
                    if(row.len>data->w || row.check[row.len-1].fault)return;
                    break;
                }
                t+=j+1;
            }
            pass[i].single(id);
        }
    }
    void split(int i,int t,int fixed,U id){
        poll();
        if(fixed+1==(1<<d)){exact(i,t,id);return;}
        int n=data->p[order[i]].n;
        if(t==n){
            U count=1,total=id;
            for(int r=0;r<d;r++)if(!(fixed>>r&1)){
                U s=0;
                for(Bits m=dom[r];m;m&=m-1)s+=low(m);
                total=total*pop(dom[r])+count*strides[r]*s;
                count*=pop(dom[r]);
            }
            pass[i].n+=count;pass[i].sum+=total;
            if(i+1<data->n)split(i+1,0,fixed,id);
            return;
        }
        const Word& row=words[i][t];
        Bits before[MAXD];copy(dom,dom+d,before);
        for(int j=0;j<row.len;j++){
            auto [r,v,fault]=row.check[j];
            if(fixed>>r&1){
                if(value[r]==v){
                    if(j)split(i,t+j+1,fixed,id);
                    goto back;
                }
            }else if(dom[r]&bit(v)){
                if(j){
                    value[r]=v;
                    split(i,t+j+1,fixed|(1<<r),id+v*strides[r]);
                }
                dom[r]^=bit(v);
                if(!dom[r])goto back;
            }
            if(j==data->w || fault)goto back;
        }
        split(i,n,fixed,id);
    back:
        copy(before,before+d,dom);
    }
};
#ifdef W749_EDIT
#include "one.hpp"
int main(int argc,char**argv){return one<Forward>(false,argc,argv);}
#else
int main(int argc,char**argv){return driver<Forward>(false,argc,argv);}
#endif
