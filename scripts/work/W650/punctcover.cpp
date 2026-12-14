#define PUNCT_COVER
#include "punctuation.cpp"
#include <chrono>
#include <numeric>
using Clock=chrono::steady_clock;
Clock::time_point begin_;
#ifdef POSITIVE
constexpr int time_limit=60;
#else
#ifdef CONTROL_REPLAY
constexpr int time_limit=180;
#else
constexpr int time_limit=600;
#endif
#endif
bool timed(){return chrono::duration<double>(Clock::now()-begin_).count()>=time_limit;}
using T=array<int,9>;
struct Candidate{T start;int j;};
vector<T> tuples;
vector<Candidate> rows;
int cap_[10],left_[10],nodes,largest;
bool taken[9][135];
bool enumerate(int depth,int j,State masks,int alt){
    if(depth==9){
        if(tuples.size()>=2000000)return false;
        T row;copy_n(pos,9,row.begin());tuples.push_back(row);return true;
    }
    int i=seq[alt][depth];
    for(int t:options[i]){
        if(attempts==100000000||(!(attempts%65536)&&timed()))return false;
        attempts++;
        State next=masks;
        pos[i]=t;
        if(!alt){
            bool feasible=true;
            for(int d=h[i][j]-1;d>=0;--d)if(!(next[d]&=origins[0][c[i][t+d]])){
                feasible=false;break;
            }
            if(!feasible)continue;
        }else if(!replay(depth,j))continue;
        if(!enumerate(depth+1,j,next,alt))return false;
    }
    return true;
}
bool clash(int a,int b){
    auto &u=rows[a],&v=rows[b];
    for(int i=0;i<9;i++)
        if(max(u.start[i],v.start[i])<min(u.start[i]+h[i][u.j],v.start[i]+h[i][v.j]))return true;
    return false;
}
void mark(const Candidate& r,bool flag){
    left_[r.j]+=flag?-1:1;
    for(int i=0;i<9;i++)for(int x=0;x<h[i][r.j];x++){
        bool& slot=taken[i][r.start[i]+x];assert(slot!=flag);slot=flag;
    }
}
int exact(const vector<int>& active,int depth){
    if(nodes>=5000000||timed())return -1;
    nodes++;largest=max(largest,depth);
    if(depth==10)return 1;
    int difference[9][136]={},multiplicity[10]={};
    for(int a:active){
        auto &r=rows[a];multiplicity[r.j]++;
        for(int i=0;i<9;i++){
            difference[i][r.start[i]]++;difference[i][r.start[i]+h[i][r.j]]--;
        }
    }
    for(int j=0;j<10;j++)if(multiplicity[j]<left_[j])return 0;
    int few=100000000,p=-1,t=-1;
    for(int i=0;i<9;i++){
        int count=0;
        for(int x=0;x<n[i];x++){
            count+=difference[i][x];
            if(!taken[i][x]&&count<few){p=i;t=x;few=count;}
        }
    }
    assert(p>=0);
    if(!few)return 0;
    for(int a:active){
        auto &r=rows[a];
        if(!(r.start[p]<=t&&t<r.start[p]+h[p][r.j]))continue;
        mark(r,true);
        vector<int> next;
        for(int b:active)if(left_[rows[b].j]&&!clash(a,b))next.push_back(b);
        int result=exact(next,depth+1);
        mark(r,false);
        if(result)return result;
    }
    return 0;
}
// Independently maintain free wire segments from the right. Every
// rightmost free position must end a residual block.
int frontier(const vector<int>& active,int depth){
    if(nodes>=5000000||timed())return -1;
    nodes++;largest=max(largest,depth);
    if(depth==10)return 1;
    T end={},counts={};
    for(int i=0;i<9;i++){
        end[i]=n[i];
        while(end[i]&&taken[i][end[i]-1])end[i]--;
    }
    for(int a:active){
        auto& r=rows[a];
        for(int i=0;i<9;i++)if(r.start[i]+h[i][r.j]==end[i])counts[i]++;
    }
    int i=min_element(counts.begin(),counts.end())-counts.begin();
    if(counts[i]==0)return 0;
    for(auto it=active.rbegin();it!=active.rend();it++){
        auto &r=rows[*it];
        if(r.start[i]+h[i][r.j]!=end[i])continue;
        mark(r,true);
        vector<int> next;
        for(int b:active){
            auto& w=rows[b];
            if(!left_[w.j])continue;
            bool free=true;
            for(int z=0;z<9&&free;z++)
                for(int d=0;d<h[z][w.j];d++)if(taken[z][w.start[z]+d]){free=false;break;}
            if(free)next.push_back(b);
        }
        int result=frontier(next,depth+1);
        mark(r,false);
        if(result)return result;
    }
    return 0;
}
#ifndef AFFINE_COVER
int main(){
    int m;cin>>m;
    for(int z=0;z<m;z++){
        int v;cin>>v;palette[0].push_back(v);ok[0][v]=true;
        for(int x=0;x<83;x++)origins[0][x]|=M(1)<<((83+x-v)%83);
    }
    for(int p=0;p<2;p++){
        rows.clear();
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
            for(int j=0;j<10;j++)h[i][j]=(n[i]+9-j)/10;
        }
        State all;all.fill((M(1)<<83)-1);
        for(int j=0;j<10;j++){
            int b=(j==3||j==4)?2:(j==9?8:j);
            if(!p)cap_[b]++;
            if(p)continue;
            T x;
            for(int i=0;i<9;i++){cin>>x[i];options[i]={x[i]};}
            for(int alt=0;alt<2;alt++){
                begin_=Clock::now();tuples.clear();attempts=0;
                assert(enumerate(0,j,all,alt)&&tuples.size()==1);
            }
            rows.push_back({x,b});
        }
        vector<vector<T>> saved(10);
        int prior=-2;
        for(int alt=0;alt<2;alt++){
            begin_=Clock::now();bool complete=true;
            if(p){
                rows.clear();
                for(int j:{0,1,2,5,6,7,8}){
                    for(int i=0;i<9;i++){
                        set<int> offsets;
                        if(!alt){
                            for(int s=0;s<1024;s++)if(!(s>>j&1)){
                                int pos=0;
                                for(int l=0;l<10;l++)if(s>>l&1)pos+=h[i][l];
                                offsets.insert(pos);
                            }
                        }else{
                            int r=n[i]%10-(j<n[i]%10);
                            for(int a=0;a<=r;a++)for(int b=0;b<=9-r;b++)
                                offsets.insert(n[i]-h[i][j]-a*(n[i]/10+1)-b*(n[i]/10));
                        }
                        options[i].assign(offsets.begin(),offsets.end());
                    }
                    attempts=0;tuples.clear();
                    complete=enumerate(0,j,all,alt);
                    cout<<p<<" "<<alt<<" "<<j<<" "<<attempts<<" "<<(complete?int(tuples.size()):-1)<<endl;
                    if(!complete)break;
                    sort(tuples.begin(),tuples.end());
                    if(!alt)saved[j]=tuples;
                    else if(prior>=0)assert(tuples==saved[j]);
                    for(auto& row:tuples)rows.push_back({row,j});
                }
            }
            vector<int> active(rows.size());iota(active.begin(),active.end(),0);
            copy_n(cap_,10,left_);
            nodes=largest=0;
            int value=complete?(alt?frontier(active,0):exact(active,0)):-1;
            cout<<p<<" "<<alt<<" -1 "<<value<<" "<<nodes<<" "<<largest<<endl;
            if(!p)assert(value==1);
            if(alt&&prior>=0&&value>=0)assert(value==prior);
            prior=value;
        }
    }
}
#endif
