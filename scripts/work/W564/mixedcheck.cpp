// Verify mixture by direct inverse with no E3 differencing.
#define MIX
#include "audit.cpp"

void load(Scan& scan,const Inputs& c,int a,int b,int d,int e){
    for(int j=0;j<9;j++){
        int p[135];
        for(int k=0;k<sizes[j];k++){
            int y=c.values[j][k];
            if(k>=4)y-=a*c.values[j][k-4]+d*p[k-4];
            if(k>=33)y-=b*c.values[j][k-33]+e*p[k-33];
            p[k]=(y+83*328)%83;
            scan.rows[k][j]=p[k];
        }
    }
}

int main(){
    setup();
    Inputs eye;
    Scan scan;
    for(int i=0;i<96;i++){
        int a=get(),b=get(),d=get(),e=get(),s=get();
        Inputs pos;
        load(scan,pos,a,b,d,e);
        assert(scan.check(s,0,true)&&scan.check(s,0,false));
    }
    long long sums[12]={};
    for(int b=82;b>=0;b--){
        for(int a=82;a>=0;a--)for(int e=82;e>=0;e--)for(int d=82;d>=0;d--){
            load(scan,eye,a,b,d,e);
            for(int s=82;s>0;--s){
                if(!scan.check(s,2,true))continue;
                for(int h=0;h<3;h++){
                    if(h<2 && !scan.check(s,h,true))continue;
                    bool full=scan.check(s,h,false);
                    sums[2*h+1]++;
                    sums[2*h]+=full;
                    if((a==0||d==0)&&(b==0||e==0)){
                        sums[2*h+7]++;
                        sums[2*h+6]+=full;
                    }
                }
            }
        }
        printf("done %d\n",83-b);fflush(stdout);
    }
    for(long long z:sums)printf("%lld ",z);
    puts("");
}
