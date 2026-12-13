// Independent block DP. Store simultaneous window sets as a union of boxes.
// Each box B denotes the union over panel triples i,j,k of B_i x B_j x B_k.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using B=bitset<136>;
using Box=array<B,9>;
constexpr int M=15,F=(1<<M)-1;
int key[M],rot[M],shiftval[M],endat[9][F+1],height[9][M];
B local[9][M][M][136]; // panel, key slot, physical column, end of wire segment
Box possible[F+1];
vector<Box> simultaneous[F+1];
vector<int> choices[F+1];
int first[M+1];
bool changed[M+1];

void precompute(int p,int n,int k,const string& good){
    int w[136];
    for(int s=0;s<n;++s)cin>>w[s];
    for(int c=0;c<M;++c){
        int h=height[p][c]=(n+M-1-c)/M;
        for(int word=0;word<M;++word){
            for(int e=h;e<=n;++e){
                vector<int> bad;
                int start=e-h;
                for(int r=0;r<h;++r)
                    if(good[(w[start+(r+h*200-rot[word])%h]+83-shiftval[word])%83]=='0')
                        bad.push_back(r*M+c);
                bad.push_back(n);
                int past=-1;
                B bits;
                for(int x:bad){
                    for(int i=past+1;i+k<=x;++i)bits.set(i);
                    past=x;
                }
                local[p][word][c][e]=bits;
            }
        }
    }
    for(int s=1;s<=F;++s)endat[p][s]=endat[p][s&(s-1)]+height[p][__builtin_ctz(s)];
}
template<class Fn> void transitions(int mask,int t,Fn process){
    // Remove one entire equal-sort block. All permutations of rotation values
    // are possible in that block, assigned to columns in physical order.
    int a=first[t];
    for(int selected:choices[mask]){
        int prev=mask^selected;
        int idx[15];
        for(int j=a;j<t;++j)idx[j]=j;
        do{
            Box b=possible[prev];
            for(int p=0;p<9;++p){
                int end=endat[p][mask],j=t;
                for(int u=selected;u && b[p].any();){
                    int col=31-__builtin_clz(u);
                    b[p]&=local[p][idx[--j]][col][end];
                    end-=height[p][col];
                    u^=1<<col;
                }
            }
            process(prev,b);
        }while(changed[t] && next_permutation(idx+a,idx+t,
                    [](int i,int j){return rot[i]<rot[j];}));
    }
}

int main(){
    int k;
    string good;
    cin>>k>>good;
    for(int i=0;i<M;++i)cin>>key[i]>>shiftval[i]>>rot[i];
    for(int p=0;p<9;++p){
        int n;cin>>n;
        precompute(p,n,k,good);
        possible[0][p].set();
    }
    vector<int> stages;
    for(int a=0,t;a<M;a=t){
        t=a+1;
        while(t<M && key[t]==key[a])++t;
        first[t]=a;
        changed[t]=rot[t-1]!=rot[a];
        stages.push_back(t);
        for(int s=1;s<=F;++s)if(__builtin_popcount(s)==t){
            for(int v=s;v;v=(v-1)&s)
                if(__builtin_popcount(v)==t-a)choices[s].push_back(v);
            transitions(s,t,[&](int,const Box& b){
                for(int p=0;p<9;++p)possible[s][p]|=b[p];
            });
        }
    }
    simultaneous[F].push_back(possible[F]);
    long long boxes=0;
    for(auto stage=stages.rbegin();stage!=stages.rend();++stage){
        int t=*stage;
        for(int s=F;s>0;--s)if(__builtin_popcount(s)==t && !simultaneous[s].empty()){
            transitions(s,t,[&](int prev,const Box& b){
                for(auto& tail:simultaneous[s]){
                    int count=0;
                    Box x;
                    for(int p=0;p<9;++p){
                        x[p]=tail[p]&b[p];
                        count+=x[p].any();
                    }
                    if(count>=3){
                        if(++boxes>4000000){cout<<"cap"<<endl;exit(2);}
                        simultaneous[prev].push_back(x);
                    }
                }
            });
            vector<Box>().swap(simultaneous[s]);
        }
    }
    cout<<!simultaneous[0].empty()<<" "<<boxes;
    for(auto& b:possible[F])cout<<" "<<b.count();
    cout<<endl;
}
