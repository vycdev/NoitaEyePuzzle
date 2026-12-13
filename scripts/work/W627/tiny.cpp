// Exhaust all ten-clock strings of five lane choices for a synthetic
// three-panel wire. For ten visits the order relaxation is exact.
#define main order_main
#include "order.cpp"
#undef main
int main(){
    init();
    Matrix rows(3,V(10)),w(10,V(45)),fb(10,V(11,INF));
    for(int t=0;t<10;t++){
        for(int i=0;i<3;i++)rows[i][t]=(11*t*t+6*t+17*i)%83;
        for(int j=0;j<5;j++)for(int k=0;k<9;k++)
            for(auto &row:rows)w[t][9*j+k]+=(row[t]+166-(string("eyespot_")+char('a'+j))[k])%83>=30;
    }
    fb[9][0]=0;
    for(auto &row:rows)fb[9][0]+=(row[9]+83-row[0])%83>=30;
    for(int mask:{0,6,31}){
        V depth(5);
        int best=INF;
        long long calls=0;
        auto visit=[&](auto &self,int t,int cost)->void{
            if(t==10){best=min(best,cost);calls++;return;}
            for(int j=0;j<5;j++){
                string name=string("eyespot_")+char('a'+j);
                int extra=0;
                for(auto &row:rows){
                    int y=depth[j]==9?row[0]:name[mask>>j&1?8-depth[j]:depth[j]]%83;
                    extra+=(row[t]+83-y)%83>=30;
                }
                depth[j]++;
                self(self,t+1,cost+extra);
                depth[j]--;
            }
        };
        visit(visit,0,0);
        assert(dp(w,fb,mask)==best);
        cout<<mask<<" "<<best<<" "<<calls<<endl;
    }
}
