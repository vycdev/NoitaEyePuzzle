#define ROTOR_INCLUDE
#include "rotor.cpp"

#include <ctime>
#include <sstream>
struct Search: Rotor{
    int target,nodes=0,leaves=0;
    clock_t start=clock();
    bool cap=false;
    mt19937 gen{607};
    I choice,solution;
    Search(I y,int a,int t):Rotor(y,a),target(t),choice(n,-1){}
    int upper(const I& p,I& dem,I& keep){
        int score=0;
        fill(dem.begin(),dem.end(),0);
        fill(keep.begin(),keep.end(),0);
        for(int i=0;i<n;i++){
            score+=p[i];
            if(x[i]==20&&choice[i]!=0){
                score+=scale-p[i];dem[i]++;keep[i]=1;
            }
        }
        for(int j=0;j<20;j++){
            D f={0,neg,neg,neg};
            unsigned char action[nmax]{};
            unsigned r=gen();
            for(int i=0;i<n;i++){
                if(choice[i]==1){
                    if(x[i]==j){
                        int w=v[i],z=f[w]+scale-p[i];
                        if(f[w]<neg/2)return neg;
                        f.fill(neg);f[(w+1)%4]=z;
                        action[i]=1<<((w+1)%4);
                    }
                    continue;
                }
                D h=f;
                for(int s=0;s<4;s++)if(f[s]>neg/2){
                    int t=(s+1)&3;
                    int z=f[s]-p[i]+(x[i]==j&&v[i]==s&&choice[i]!=0?scale:0);
                    if(z>h[t]||(z==h[t]&&((r>>(i%32))&1))){
                        h[t]=z;action[i]|=1<<t;
                    }
                }
                f=h;
            }
            int u=max_element(f.begin(),f.end())-f.begin();
            score+=f[u];
            for(int i=n-1;i>=0;i--)if(action[i]&(1<<u)){
                dem[i]++;u=(u+3)%4;
                if(x[i]==j&&v[i]==u&&choice[i]!=0)keep[i]=1;
            }
            assert(u==0);
        }
        return score;
    }
    string dfs(I p){
        if(++nodes>15000 || double(clock()-start)/CLOCKS_PER_SEC>=180){cap=true;return "";}
        I dem(n),keep(n),freq(n),bestp=p,all(n);
        int best=10000000;
        for(int k=0;k<512;k++){
            int score=upper(p,dem,keep);
            if(score<target*scale){
                if(++leaves>4096){cap=true;return "";}
                ostringstream out;out<<"L";
                for(int x:p)out<<" "<<x;
                return out.str()+"\n";
            }
            if(score<best){best=score;bestp=p;}
            if(accumulate(keep.begin(),keep.end(),0)>=target&&feasible(keep)){
                solution=keep;return "";
            }
            int step=max(1,int(0.20*scale/pow(k+6,0.64)));
            for(int i=0;i<n;i++){
                if(k>=128){freq[i]+=keep[i];all[i]+=dem[i]>1;}
                if(choice[i]!=1)p[i]=clamp(p[i]+step*(dem[i]-1),0,scale);
            }
        }
        int j=-1,high=-1;
        for(int i=0;i<n;i++)if(choice[i]<0){
            int value=5*min(freq[i],384-freq[i])+all[i];
            if(value>high){high=value;j=i;}
        }
        if(j<0){
            if(accumulate(choice.begin(),choice.end(),0)>=target&&feasible(choice)){solution=choice;return "";}
            leaves++;return "F\n";
        }
        choice[j]=1;
        string l=dfs(bestp);
        if(cap||!solution.empty())return "";
        choice[j]=0;
        string r=dfs(bestp);
        choice[j]=-1;
        return "S "+to_string(j)+"\n"+l+r;
    }
};
#ifndef BRANCH_INCLUDE
int main(){
    int n,a,t;
    while(cin>>n>>a>>t){
        I y(n),p(n);
        for(int &x:y)cin>>x;
        for(int &x:p)cin>>x;
        Search z(y,a,t);
        string cert=z.dfs(p);
        if(z.cap||z.leaves>4096)cout<<"CAP\n";
        else if(!z.solution.empty()){
            cout<<"W ";
            for(int x:z.solution)cout<<x;
            cout<<"\n";
        }else cout<<cert;
        cout<<"END "<<z.nodes<<" "<<z.leaves<<" "<<double(clock()-z.start)/CLOCKS_PER_SEC<<endl;
    }
    return 0;
}
#endif
