#include "scan.cpp"
// Received ranks are zero based. Symbol k is unique sentinel in 0..a.
extern "C" int post(const B* wire,int n,int a,int k,int desc,B* gaps,B* ranks){
    int hits=0;
    assert(a>0 && a<M && n>=0 && n<M);
    for(int g=0;g<=n;g++){
        B list[M],last[M],index=0;
        for(int i=0;i<=a;i++) list[i]=desc?a-i:i;
        bool valid=true;
        for(int j=0;j<=n;j++){
            int u;
            if(j==g){
                u=find(list,list+a+1,k)-list;
                index=u;
            }else{
                u=wire[j-(j>g)];
                assert(u<=a);
                if(list[u]==k){valid=false;break;}
            }
            last[j]=list[u];
            memmove(list+1,list,u);
            list[0]=last[j];
        }
        if(!valid) continue;
        int base[M+1]={},lf[M];
        for(int j=0;j<=n;j++) base[last[j]+1]++;
        for(int j=1;j<=a;j++) base[j]+=base[j-1];
        for(int j=0;j<=n;j++) lf[j]=base[last[j]]++;
        int len=1;
        for(int j=lf[g];j!=g;j=lf[j]) len++;
        if(len==n+1){
            memmove(last+g,last+g+1,n-g);
            rebuild(last,n,g,k,nullptr);
            gaps[hits]=g;
            ranks[hits++]=index;
        }
    }
    return hits;
}
