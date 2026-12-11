// Reverse construction. For each end triple bound uncovered *positions*
// in both directions. Use a prefix dynamic program on the projected stream.
#include <iostream>
#include <vector>
#include <array>
#include <map>
#include <algorithm>
#include <cassert>
#include <tuple>
using namespace std;
using Tri=array<int,3>;
using Key=tuple<int,int,Tri,Tri>;
using Mask=unsigned long long;
constexpr int L=83, N=512;
int id[L],ranked[L],freq[L],total[L],tape[N],n;
vector<int> occ[L];
Mask incoming[L][L],outgoing[L][L];
struct Counts{
    int all=0;
    int one[L]={};
    int two[L][L]={};
    void add(Tri t){
        all++;
        for(int i:t){
            one[i]++;
            for(int j:t)if(j>i)two[i][j]++;
        }
    }
    void merge(const Counts& rhs){
        all+=rhs.all;
        for(int i=0;i<n;i++){
            one[i]+=rhs.one[i];
            for(int j=i+1;j<n;j++)two[i][j]+=rhs.two[i][j];
        }
    }
    int disjoint(int i,int j,int k) const{
        return all-one[i]-one[j]-one[k]+two[i][j]+two[i][k]+two[j][k]-1;
    }
};
struct Fit{
    long long menu=0,admitted=0;
    Key best={0,0,{-1,-1,-1},{-1,-1,-1}};
    void update(int hit,int skip,Tri a,Tri b){
        Key candidate={-hit,skip,a,b};
        if(!admitted || candidate<best)best=candidate;
        admitted++;
    }
    void print(){
        auto [p,d,a,b]=best;
        cout<<" "<<menu<<" "<<admitted<<" "<<-p<<" "<<d;
        for(int i:a)cout<<" "<<(i<0?-1:ranked[i]);
        for(int j:b)cout<<" "<<(j<0?-1:ranked[j]);
    }
};
bool compatible(int a,int b){
    int budget=2;
    for(int q=0;q<3;q++){
        int gap=abs(a%128-b%128);
        if(gap>1)return false;
        budget-=gap;
        a/=128;b/=128;
    }
    return budget>=0;
}
int dp(Tri a,Tri b){
    // Prefix optimum ending strictly before each projected position.
    pair<int,bool> stream[N];
    int len=0;
    for(int i:a)for(int p:occ[i])stream[len++]={p,false};
    for(int j:b)for(int p:occ[j])stream[len++]={p,true};
    sort(stream,stream+len);
    int f[N+1]={0};
    for(int t=0;t<len;t++){
        f[t+1]=f[t];
        if(!stream[t].second)continue;
        for(int u=t-1;u>=0;u--){
            int dist=stream[t].first-stream[u].first;
            if(dist>4)break;
            if(dist>=2 && !stream[u].second)f[t+1]=max(f[t+1],f[u]+1);
        }
    }
    return f[len];
}
void check(){
    map<int,vector<Tri>> bucket;
    map<int,Counts> margins;
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++){
        int code=freq[i]+freq[j]+freq[k];
        bucket[code].push_back({i,j,k});
        margins[code].add({i,j,k});
    }
    Fit exact,relax;
    long long comparisons=0;
    for(auto &[code,group]:bucket){
        comparisons+=(long long)group.size()*(group.size()-1)/2;
        Counts neighborhood;
        for(auto &[r,h]:margins)if(compatible(r,code))neighborhood.merge(h);
        auto &eq=margins[code];
        for(auto b:group){
            auto [i,j,k]=b;
            exact.menu+=eq.disjoint(i,j,k);
            relax.menu+=neighborhood.disjoint(i,j,k);
            int size=total[i]+total[j]+total[k];
            assert(size<64);
            int labels[L],loss[L],m=0;
            Mask reach[L];
            for(int x=0;x<n;x++){
                int miss=total[x]-__builtin_popcountll(outgoing[x][i]|outgoing[x][j]|outgoing[x][k]);
                if(miss>2 || x==i || x==j || x==k)continue;
                labels[m]=x;
                loss[m]=miss;
                reach[m++]=((incoming[i][x]<<total[j]|incoming[j][x])<<total[k])|incoming[k][x];
            }
            // Partition by lower bound on lost A occurrences.
            int order[L],limits[3],p=0;
            for(int l=0;l<=2;l++){
                for(int q=0;q<m;q++)if(loss[q]==l)order[p++]=q;
                limits[l]=p;
            }
            for(int h=0;h<m;h++){
                int x=order[h];
                for(int t=h+1;t<limits[2-loss[x]];t++){
                    int y=order[t],left=2-loss[x]-loss[y];
                    Mask hit=reach[x]|reach[y];
                    for(int u=t+1;u<limits[left];u++){
                        int z=order[u];
                        int uncovered=size-__builtin_popcountll(hit|reach[z]);
                        if(uncovered>left-loss[z])continue;
                        Tri a={labels[x],labels[y],labels[z]};
                        int len=total[a[0]]+total[a[1]]+total[a[2]];
                        if(abs(size-len)>2 || !compatible(code,freq[a[0]]+freq[a[1]]+freq[a[2]]))continue;
                        sort(a.begin(),a.end());
                        int pairs=dp(a,b),waste=size+len-2*pairs;
                        if(waste<=2)relax.update(pairs,waste,a,b);
                        if(!waste)exact.update(pairs,0,a,b);
                    }
                }
            }
        }
    }
    cout<<comparisons;
    exact.print();relax.print();cout<<endl;
}
int main(){
    int h;
    while(cin>>h){
        assert(h==3);
        n=0;
        fill(tape,tape+N,-1);
        for(int i=0;i<L;i++){
            id[i]=-1;freq[i]=0;occ[i].clear();
            fill(incoming[i],incoming[i]+L,0);
            fill(outgoing[i],outgoing[i]+L,0);
        }
        int index=5;
        for(int s=0;s<3;s++){
            int len;cin>>len;
            assert(len<128);
            for(int p=0;p<len;p++){
                int x;cin>>x;
                if(id[x]<0)ranked[n]=x,id[x]=n++;
                tape[index]=id[x];occ[id[x]].push_back(index++);
                freq[id[x]]+=1<<(7*s);
            }
            index+=5;
        }
        for(int i=0;i<n;i++){
            total[i]=occ[i].size();
            assert(total[i]<64);
            for(int t=0;t<total[i];t++){
                int p=occ[i][t];
                for(int d:{2,3,4}){
                    if(tape[p-d]>=0)incoming[i][tape[p-d]]|=1ULL<<t;
                    if(tape[p+d]>=0)outgoing[i][tape[p+d]]|=1ULL<<t;
                }
            }
        }
        check();
    }
}
