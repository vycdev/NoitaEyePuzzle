// Count-only repertoire obstruction. Each phase pair has its own translation.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

using Digit = array<int,5>;
using Packet = array<vector<int>,9>;
using Cost = array<int,2>;
using Row = array<vector<int>,5>;
constexpr Cost inf{2000,2000};
constexpr Digit base{0,1,2,3,4};
constexpr Digit tip{1,0,2,3,4};
int prose[41],vote[83][41];

Cost plusCost(Cost x,Cost y){return {x[0]+y[0],x[1]+y[1]};}
void relax(Cost &x,Cost y){
    for(int k=0;k<2;k++)x[k]=min(x[k],y[k]);
}
void output(Cost x){ cout<<" "<<x[0]<<" "<<x[1]; }

Cost loss(const vector<int> &r){
    // Rolling 30 consecutive ranks plus explicit punctuation frequencies.
    int counts[166]={},votes[83]={};
    for(int v:r){
        counts[v]++;
        for(int p=0;p<30;p++)votes[vote[v][p]]++;
    }
    copy(counts,counts+83,counts+83);
    int rolling=accumulate(counts,counts+30,0);
    Cost high{};
    for(int a=0;a<83;a++){
        high[0]=max(high[0],rolling);
        int score=rolling;
        for(int p=30;p<41;p++)score+=counts[a+prose[p]];
        high[1]=max(high[1],score);
        rolling+=counts[a+30]-counts[a];
    }
    assert(high[0]==*max_element(votes,votes+83));
    for(int v:r)for(int p=30;p<41;p++)votes[vote[v][p]]++;
    assert(high[1]==*max_element(votes,votes+83));
    return {int(r.size())-high[0],int(r.size())-high[1]};
}

Cost measure(const Row &r){
    Cost total{};
    for(auto &cell:r)total=plusCost(total,loss(cell));
    return total;
}

Packet readpacket(){
    Packet x;
    for(auto &r:x){
        int n; cin>>n;
        assert(cin && n>0 && n<=135);
        r.resize(n);
        for(int &v:r){cin>>v;assert(cin && v>=0 && v<83);}
    }
    return x;
}

// Stable partition from the deepest digit to the units. Keep the first
// (wire residue) level separate so all panels can share a top order.
vector<int> suborder(int n,int depth,const array<Digit,3> &o){
    vector<int> p(n),tmp(n);
    iota(p.begin(),p.end(),0);
    for(int k=depth-1;k>=0;k--){
        int step=k==0?1:k==1?5:25;
        int idx=0;
        for(int j:o[k])for(int i:p)if(i/step%5==j)tmp[idx++]=i;
        swap(p,tmp);
    }
    return p;
}

using Costs = array<array<Cost,32>,5>;
Cost dynamic_min(const Costs &c){
    array<Cost,32> dp;
    dp.fill(inf);
    dp[31]={};
    for(int mask=30;mask>=0;mask--){
        for(int j=0;j<5;j++)if(!(mask&(1<<j)))
            relax(dp[mask],plusCost(c[j][mask],dp[mask|(1<<j)]));
    }
    return dp[0];
}

void controls(const Packet &x){
    for(int punct=0;punct<=1;punct++){
        array<Row,5> bins;
        for(auto &r:x){
            auto p=suborder(r.size(),3,{tip,base,tip});
            int t=0;
            for(int i:p){
                int v=punct && i%4==0 ? prose[30+i%11] : r[i];
                bins[t%5][i%5].push_back((v+7*(t%5)+17*(i%5)+3*(t%5)*(i%5))%83);
                t++;
            }
        }
        for(auto &b:bins)assert(measure(b)[punct]==0);
    }
}

int main(){
    for(int i=0;i<41;i++){
        cin>>prose[i];
        assert(cin && prose[i]>=0 && prose[i]<83 && (i>=30||prose[i]==i));
        for(int v=0;v<83;v++)vote[v][i]=(v-prose[i]+83)%83;
    }
    controls(readpacket());
    controls(readpacket());
    Packet x=readpacket();
    vector<Digit> orders;
    Digit a=base;
    do{orders.push_back(a);}while(next_permutation(a.begin(),a.end()));
    Cost forward=inf;
    int fg[9],relaxed[9][5];
    fill(fg,fg+9,2000);
    for(auto &r:relaxed)fill(r,r+5,2000);
    for(auto &order:orders){
        array<Row,5> bins;
        for(int m=0;m<9;m++){
            int t=0;
            array<Row,5> one;
            for(int j:order)for(int i=j;i<int(x[m].size());i+=5){
                one[j][t%5].push_back(x[m][t]);
                bins[j][t%5].push_back(x[m][t++]);
            }
            int outside=0;
            for(auto &b:one)outside+=measure(b)[0];
            fg[m]=min(fg[m],outside);
        }
        Cost sum{};
        for(auto &b:bins)sum=plusCost(sum,measure(b));
        relax(forward,sum);
    }
    cout<<"F";output(forward);
    for(int v:fg)cout<<" "<<v;
    cout<<endl;
    int starts[9][5][32]={};
    for(int m=0;m<9;m++)for(int j=0;j<5;j++)for(int mask=0;mask<32;mask++){
        for(int i=0;i<int(x[m].size());i++)if(mask&(1<<(i%5)))starts[m][j][mask]++;
    }
    for(int depth=1;depth<=4;depth++){
        Cost best=inf;
        int panel[9];fill(panel,panel+9,2000);
        for(int bi=0;bi<(depth>=2?120:1);bi++)
        for(int ci=0;ci<(depth>=3?120:1);ci++)
        for(int di=0;di<(depth>=4?2:1);di++){
            array<Digit,3> o{orders[bi],orders[ci],di?tip:base};
            vector<int> paths[28];
            for(int n=19;n<=27;n++)paths[n]=suborder(n,depth-1,o);
            int per[9]={};
            Costs costs{};
            for(int j=0;j<5;j++){
                Row slices[9];
                for(int m=0;m<9;m++){
                    int n=(int(x[m].size())+4-j)/5;
                    int u=0;
                    for(int i:paths[n])slices[m][u++%5].push_back(x[m][j+5*i]);
                    int k=measure(slices[m])[0];
                    per[m]+=k;
                    relaxed[m][j]=min(relaxed[m][j],k);
                }
                for(int mask=0;mask<32;mask++)if(!(mask&(1<<j))){
                    Row bins;
                    for(auto &r:bins)r.reserve(64);
                    for(int m=0;m<9;m++)for(int k=0;k<5;k++){
                        auto &dst=bins[(starts[m][j][mask]+k)%5];
                        auto &src=slices[m][k];
                        dst.insert(dst.end(),src.begin(),src.end());
                    }
                    costs[j][mask]=measure(bins);
                }
            }
            for(int m=0;m<9;m++)panel[m]=min(panel[m],per[m]);
            Cost enumerated=inf;
            for(auto &order:orders){
                int mask=0;
                Cost sum{};
                for(int j:order){
                    sum=plusCost(sum,costs[j][mask]);
                    mask|=1<<j;
                }
                relax(enumerated,sum);
            }
            assert(dynamic_min(costs)==enumerated);
            relax(best,enumerated);
        }
        cout<<"I"<<depth;output(best);
        for(int v:panel)cout<<" "<<v;
        cout<<endl;
    }
    cout<<"R";
    for(auto &r:relaxed)for(int v:r)cout<<" "<<v;
    cout<<endl;
}
