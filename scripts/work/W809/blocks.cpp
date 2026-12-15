// Simultaneous minima for all small subsets of rows.
#define LONG_LIBRARY
#include "long.cpp"
struct Block : Fast {
    int minima[256], blocks[8];
    long long sizes[256]={};
    void init(){
        assert(L>=4 && L<=8);
        fill(minima,minima+256,U*n+1);
        for(int i=0;i<L;i++){
            blocks[i]=0;
            for(int j=0;j<4;j++)blocks[i]|=1<<((i+j)%L);
            order[i]=rev?L-1-i:i;
        }
    }
    void visit(int d,int mask,int next){
        if(cap || d==4)return;
        for(int pos=next;pos<L;pos++){
            int r=rev?L-1-pos:pos;
            int S=mask|(1<<r);
            if(d==3 && find(blocks,blocks+L,S)==blocks+L)continue;
            order[d]=r;
            for(int j=0;j<d;j++) compile(order[j],r);
            int k=d?n:1;
            for(int j=0;j<k;j++){
                if(((++nodes)&65535)==0 && late())return;
                w[r]=rev?k-1-j:j;
                int q=step(d,w[r]);
                minima[S]=min(minima[S],q);sizes[S]++;
                if(d<3) visit(d+1,S,pos+1);
                if(cap)return;
            }
        }
    }
};
int main(){
    ios_base::sync_with_stdio(false);cin.tie(nullptr);
    cout.precision(12);
    while(true){
        Block p;
        int nv;
        double budget;
        if(!(cin>>p.n>>p.L>>p.A>>p.rev>>p.rounding>>nv>>budget))break;
        double start=cpu();
        p.maxA=p.A;p.supplied=0;
        p.M=p.n+1-p.A;p.until=start+budget;
        p.read(nv);p.init();p.visit(0,0,0);
        cout<<(p.cap?"CAP":"OK")<<" "<<p.nodes;
        if(!p.cap)for(int S=1;S<(1<<p.L);S++)if(p.sizes[S])
            cout<<" "<<S<<" "<<p.sizes[S]<<" "<<p.minima[S];
        cout<<" "<<cpu()-start<<endl;
    }
}
