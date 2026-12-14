#define main census_main
#include "windows.cpp"
#undef main
#include <stdexcept>
using States=array<Bits,N>;
using Groups=array<int,N>;
Long nodes,solutions;
int scale,best;
string word,example;
void dfs(int t,int n,const States& state,const Groups& ids,int size){
    if(++nodes>500000000)throw runtime_error("prefix cap");
    if(t==n){
        int upper=0;
        for(int i=0;i<N;i++){
            int j=0;
            while(j<i && (ids[i]!=ids[j] || state[i]!=state[j]))j++;
            upper+=j==i;
        }
        if(upper<N && upper<=best)return;
    }
    int seen[N*82]={},value[N*82];
    for(int x=0;x<scale;x++){
        States child;
        Groups group;
        int num=0;
        for(int k=0;k<N;k++){
            int y=encode(state[k],x);
            int id=ids[k]*82+y;
            if(seen[id]!=x+1){seen[id]=x+1;value[id]=num++;}
            group[k]=value[id];
            child[k]=state[k]^delta[k][t][x];
        }
        assert(num>=size);
        word.push_back('A'+x);
        if(t<n)dfs(t+1,n,child,group,num);
        else {
            if(num>best){best=num;example=word;}
            solutions+=num==N;
        }
        word.pop_back();
    }
}
int main(){
    for(int b=1;b<=8;b++)for(int a=1;a<=min(8,b+1);a++)keys.emplace_back(a,b);
    setup();
    for(int nletters:{26,29}){
        scale=nletters; nodes=0;
        for(int n=1;n<=7;n++){
            best=0;solutions=0;
            try {dfs(1,n,{}, {},1);}
            catch(runtime_error& e){cout<<scale<<" "<<n<<" cap"<<endl;break;}
            cout<<scale<<" "<<n<<" "<<best<<" "<<solutions<<" "<<example<<" "<<nodes<<endl;
            if(solutions)break;
        }
    }
}
