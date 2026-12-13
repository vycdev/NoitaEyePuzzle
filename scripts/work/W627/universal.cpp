#define FIXED
#include "path.cpp"
using Clock=chrono::steady_clock;
struct Universal{
    Matrix wire;
    int n,r;
    V charge;
    Prices q,velocity;
    Universal(Matrix input,int k):wire(input),charge(83,U){
        n=0;r=wire.size();q.resize(r);
        for(int i=0;i<r;i++){n=max(n,int(wire[i].size()));q[i].resize(wire[i].size());}
        velocity=q;
        for(int x=0;x<30;x++)charge[x]=0;
        if(k==41)for(int x:{30,31,36,37,38,41,42,43,55,56,60})charge[x]=0;
        for(auto &row:q)for(auto &cell:row)for(int x=0;x<83;x++)cell[x]=charge[x]/2;
    }
    Dual evaluate(int step){
        Matrix cost(n,V(n*2,INF)),kind(n,V(n));
        V seeds(n);
        for(auto &row:q)for(auto &cell:row){
            int low=*min_element(cell.begin(),cell.end());
            for(int &x:cell)x-=low;
        }
        for(int t=0;t<n;t++){
            int start[83]={};
            V P(t),C(t);
            for(int i=0;i<r;i++)if(t<int(wire[i].size())){
                int c=wire[i][t],delta[83];
                for(int s=0;s<83;s++){
                    int p=sub(c,s);
                    delta[s]=charge[p]-q[i][t][p];
                    start[s]+=delta[s];
                }
                for(int u=0;u<t;u++){
                    int v=INF;
                    for(int s=0;s<83;s++)v=min(v,delta[s]+q[i][u][s]);
                    P[u]+=v;
                    C[u]+=delta[wire[i][u]];
                }
            }
            // One private start per target, hence unlimited starts.
            seeds[t]=min_element(start,start+83)-start;
            cost[t][n+t]=start[seeds[t]];
            for(int u=0;u<t;u++){
                kind[t][u]=P[u]<C[u];cost[t][u]=min(P[u],C[u]);
            }
        }
        V mate;
        auto dual=assignment(cost,mate);
        if(!step)return dual;
        for(int i=0;i<r;i++){
            int len=wire[i].size();
            V incoming(len),outgoing(len,-1);
            for(int t=0;t<len;t++){
                int u=mate[t],c=wire[i][t];
                if(u>=n)incoming[t]=sub(c,seeds[t]);
                else if(!kind[t][u])incoming[t]=sub(c,wire[i][u]);
                else{
                    int v=INF;
                    for(int x=0;x<83;x++){
                        int y=sub(c,x);
                        int z=q[i][u][x]+charge[y]-q[i][t][y];
                        if(z<v || (z==v && x==incoming[u])){
                            v=z;incoming[t]=y;outgoing[u]=x;
                        }
                    }
                }
            }
            for(int t=0;t<len;t++){
                auto &cell=q[i][t];
                auto &v=velocity[i][t];
                if(outgoing[t]<0)outgoing[t]=cell[incoming[t]]==0 ? incoming[t] :
                    int(min_element(cell.begin(),cell.end())-cell.begin());
                for(int x=0;x<83;x++){
                    v[x]=v[x]*8/10+step*((x==outgoing[t])-(x==incoming[t]));
                    cell[x]+=v[x];
                }
            }
        }
        return dual;
    }
};
int main(){
    string tag,d,f;
    int r,h;
    while(cin>>tag>>r>>h>>d>>f){
        Matrix wire(r);
        for(auto &v:wire){int n;cin>>n;v.resize(n);for(int &x:v)cin>>x;}
        for(int k:{30,41}){
            Universal model(wire,k);
            if(!h){assert(model.evaluate(0).val<=0);continue;}
            if(tag!="012345678")continue;
            auto start=Clock::now();
            auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
            int best=-INF,updates=0;
            Prices optimal;
            Dual certificate;
            for(int j=0;j<16000 && elapsed()<600;j++){
                Prices before=model.q;
                auto dual=model.evaluate(max(1,int(250*exp(-j/2500.0))));
                if(dual.val>best){
                    best=dual.val;optimal=before;certificate=dual;
                }
                if(j%2000==0)cerr<<k<<" "<<j<<" "<<best<<" "<<elapsed()<<endl;
                updates++;
            }
            model.q=optimal;
            assert(model.evaluate(0).val==best);
            ofstream fp("results/work/W627/free"+to_string(k)+".txt");
            save(fp,tag,'Q',certificate);
            for(auto &row:model.q)for(auto &cell:row){
                for(int x:cell)fp<<x<<" ";
                fp<<"\n";
            }
            cerr<<k<<" "<<updates<<" "<<best<<" "<<elapsed()<<endl;
        }
        if(tag=="012345678")break;
    }
}
