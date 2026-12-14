#define main census_main
#include "windows.cpp"
#undef main
#include <random>
#include <stdexcept>
#include <limits>
struct Rival{Bits bits;int k;};
struct Row{Bits state;Rival rivals[N];int size;};
void init(Row& r,int k){
    r.state=0;r.size=0;
    for(int j=0;j<N;j++)if(j!=k)r.rivals[r.size++]={0,j};
}
bool advance_row(const Row& r,Row& next,int k,int t,int x,bool last){
    int z=encode(r.state,x);
    next.size=0;
    next.state=r.state^delta[k][t][x];
    for(int i=0;i<r.size;i++){
        auto [b,j]=r.rivals[i];
        int y=decode(b,z);
        if(y>=29)continue;
        if(last)return false;
        next.rivals[next.size++]={b^delta[j][t][y],j};
    }
    return true;
}
bool works(const string& s,int k){
    Row rows[2];
    init(rows[0],k);
    int t=0;
    for(char c:s){
        advance_row(rows[t&1],rows[(t+1)&1],k,t+1,c-'A',false);
        if(!rows[++t&1].size)return true;
    }
    return false;
}
int k,n,limit,nodes;
bool universal;
Long count_ok;
string word,example;
void dfs(int t,const Row& r){
    if(++nodes>limit)throw runtime_error("nodes");
    if(!(nodes%65536) && clock()>600.*CLOCKS_PER_SEC)throw runtime_error("time");
    if(t==n)for(int z=0;z<r.size;z++)if(r.rivals[z].bits==r.state)return;
    for(int x=0;x<26;x++){
        Row child;
        if(!advance_row(r,child,k,t,x,t==n))continue;
        word.push_back('A'+x);
        if(t<n)dfs(t+1,child);
        else{
            bool ok=true;
            if(universal)for(int j=0;j<N;j++)if(j!=k && !works(word,j)){ok=false;break;}
            if(ok && ++count_ok==1)example=word;
        }
        word.pop_back();
    }
}
int search(int key,int lower,bool all){
    k=key;nodes=0;limit=all?100000000:50000000;universal=all;
    Row row;
    init(row,k);
    for(n=lower;n<=8;n++){
        word.clear();example.clear();count_ok=0;
        try{dfs(1,row);}
        catch(runtime_error& e){
            cout<<(all?"all":"one")<<" "<<key<<" "<<n<<" "<<nodes-1<<" "<<e.what()<<endl;
            count_ok=numeric_limits<Long>::max();
            return n;
        }
        cout<<(all?"all":"one")<<" "<<key<<" "<<n<<" "<<nodes<<" "<<count_ok<<" "<<example<<endl;
        if(count_ok)return n;
    }
    count_ok=numeric_limits<Long>::max();
    return 9;
}
void greedy(unsigned long long seed){
    mt19937_64 g(seed);
    for(int trial=1;trial<=10000 && clock()<600.*CLOCKS_PER_SEC;trial++){
        Row rows[N],other;
        for(int i=0;i<N;i++)init(rows[i],i);
        word.clear();
        for(int t=1;t<=32;t++){
            pair<int,int> best={N*N,0};
            int win=-1,ties=0;
            for(int x=0;x<26;x++){
                int live=0,kill=0;
                for(int i=0;i<N;i++){
                    advance_row(rows[i],other,i,t,x,false);
                    live+=other.size;
                    for(int j=0;j<other.size;j++){
#ifdef DIRECT
                        kill+=((other.state^other.rivals[j].bits)>>41)&1;
#else
                        kill+=(other.state^other.rivals[j].bits)&1;
#endif
                    }
                }
                pair<int,int> score={live,-kill};
                if(score<best){best=score;ties=0;}
                if(score==best && g()%(++ties)==0)win=x;
            }
            word.push_back('A'+win);
            if(!best.first){cout<<"greedy "<<trial<<" "<<word<<endl;return;}
            for(int i=0;i<N;i++){
                advance_row(rows[i],other,i,t,win,false);
                rows[i].size=other.size;rows[i].state=other.state;
                copy(other.rivals,other.rivals+other.size,rows[i].rivals);
            }
        }
    }
    cout<<"greedy unknown"<<endl;
}
int main(){
    for(int b=1;b<=8;b++)for(int a=1;a<=min(b+1,8);a++)keys.emplace_back(a,b);
    setup();
    int hardest=0,lower=0;
    Long amount=0;
    for(int i=0;i<N;i++){
        int bound=search(i,1,false);
        if(bound>lower || (bound==lower && count_ok<amount)){
            lower=bound;amount=count_ok;hardest=i;
        }
        if(clock()>=600.*CLOCKS_PER_SEC)return 2;
    }
    search(hardest,lower,true);
    if(count_ok==numeric_limits<Long>::max()){
        unsigned long long seed;cin>>seed;
        greedy(seed);
    }
    cerr<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
