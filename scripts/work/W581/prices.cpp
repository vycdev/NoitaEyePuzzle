#define JOINT_LIB
#include "joint.cpp"
// Bounds use integer arithmetic throughout. No rank-to-letter decoding.
constexpr int S=32;
using Cost=array<int,20>;
int rankAt[160];
long long nodes,certs,checks;
int incumbent;
double deadline=600;
struct DomainLine{
    vector<int> pos;
    vector<const V*> live;
};
using State=vector<DomainLine>;
struct Matrix{
    Cost price[160],residual[83];
    Mask mask[160];
    int total=0;
};
int upper(Matrix &a,const State &l,const Groups &g){
    int u=0;
    for(int r=0;r<int(g.size());r++)
        u+=*max_element(a.residual[r].begin(),a.residual[r].end());
    for(auto &b:l){
        int hi=0;
        for(auto v:b.live){
            int x=0;
            for(int j=0;j<int(b.pos.size());j++)x+=a.price[b.pos[j]][(*v)[j]];
            hi=max(hi,x);
        }
        u+=hi;
    }
    return u;
}
// Direct audit from the options, independent of maintained masks,
// incremental residuals, and the rankAt index.
void check(const Matrix &a,const State &l,const Groups &g,int expected){
    certs++;
    int sum=0,cells=0;
    Mask masks[160]={};
    for(auto &b:l){
        int best=0;
        for(auto v:b.live){
            int t=0;
            for(int j=int(b.pos.size())-1;j>=0;j--){
                int p=b.pos[j],c=v->at(j),z=a.price[p][c];
                assert(z>=0&&z<=S);
                t+=z;masks[p]|=1u<<c;
            }
            best=max(best,t);
        }
        sum+=best;
    }
    for(auto &s:g){
        int best=0;
        cells+=s.size();
        for(int c=0;c<20;c++){
            int t=0;
            for(int p:s)if(masks[p]>>c&1)t+=S-a.price[p][c];
            best=max(best,t);
        }
        sum+=best;
    }
    assert(cells==a.total && sum==expected && sum<(cells-incumbent+1)*S);
}
int value(const V &v,const Groups &g){
    int err=0,alt=0;
    for(auto &s:g){
        int counts[20]={},mx=0;
        for(int p:s)mx=max(mx,++counts[v[p]]);
        err+=s.size()-mx;
        int z=s.size();
        for(int p:s){
            int c=0;
            for(int j:s)c+=v[p]!=v[j];
            z=min(z,c);
        }
        alt+=z;
    }
    assert(alt==err);checks++;
    return err;
}
bool prune(Matrix &a,const State &l,const Groups &g){
    int u=upper(a,l,g);
    if(u<(a.total-incumbent+1)*S){check(a,l,g,u);return true;}
    return false;
}
// Send price changes one occurrence at a time. A is the class term
// with that occurrence free, B the line term with its price removed.
void sweep(Matrix &a,const State &l,bool rev){
    vector<int> score;
    for(int h=0;h<int(l.size());h++){
        auto &b=l[rev?l.size()-1-h:h];
        if(b.live.size()<2)continue;
        score.assign(b.live.size(),0);
        for(int t=0;t<int(b.live.size());t++)
            for(int j=0;j<int(b.pos.size());j++)score[t]+=a.price[b.pos[j]][(*b.live[t])[j]];
        for(int i=0;i<int(b.pos.size());i++){
            int j=rev?b.pos.size()-1-i:i,p=b.pos[j];
            Mask mask=a.mask[p];
            if(!(mask&(mask-1)))continue;
            auto &A=a.residual[rankAt[p]],&P=a.price[p];
            Cost B;B.fill(-10000);
            for(int t=0;t<int(b.live.size());t++){
                int c=(*b.live[t])[j];
                score[t]-=P[c];B[c]=max(B[c],score[t]);
            }
            int N=0,M=0,missing=0,both=0;
            for(int c=0;c<20;c++){
                if(B[c]<0){missing=max(missing,A[c]);continue;}
                A[c]+=P[c];
                M=max(M,A[c]);N=max(N,B[c]);both=max(both,A[c]+B[c]);
            }
            int lo=max(missing,M-S),opt=max(lo+N,both);
            int U=(lo+min(max(M,missing),opt-N))/2;
            for(Mask z=mask;z;z&=z-1){
                int c=__builtin_ctz(z);
                int lower=max(0,A[c]-U),higher=min(S,opt-U-B[c]);
                assert(lower<=higher);
                P[c]=(lower+higher)/2;
                A[c]-=P[c];
            }
            for(int t=0;t<int(b.live.size());t++)score[t]+=P[(*b.live[t])[j]];
        }
    }
}
void solve(State &l,const Groups &g){
    nodes++;
    if(nodes%4096==0 && elapsed()>deadline){cout<<"UNKNOWN "<<incumbent<<" "<<nodes<<" "<<elapsed()<<endl;exit(0);}
    Matrix a;
    for(int i=0;i<int(g.size());i++)a.residual[i].fill(0);
    for(auto &b:l){
        for(int p:b.pos)a.mask[p]=0;
        for(auto w:b.live)for(int j=0;j<int(b.pos.size());j++)a.mask[b.pos[j]]|=1u<<(*w)[j];
        for(int p:b.pos){
            a.price[p].fill(0);
            for(Mask z=a.mask[p];z;z&=z-1)a.residual[rankAt[p]][__builtin_ctz(z)]+=S;
            a.total++;
        }
    }
    if(prune(a,l,g))return;
    for(int t=0;t<6;t++){
        sweep(a,l,t%2);
        if(prune(a,l,g))return;
    }
    V v(160);
    int which=-1,split=-1,letter=-1;
    double best=-1;
    for(int i=0;i<int(l.size());i++){
        auto &b=l[i];int mx=-1;const V *choice=nullptr;
        for(auto w:b.live){
            int s=0;
            for(int j=0;j<int(b.pos.size());j++)s+=a.price[b.pos[j]][(*w)[j]];
            if(s>mx){mx=s;choice=w;}
        }
        for(int j=0;j<int(b.pos.size());j++){
            int p=b.pos[j],c=(*choice)[j];v[p]=c;
            int n=0;
            for(auto w:b.live)n+=(*w)[j]==c;
            if(n==int(b.live.size()))continue;
            double f=double(n)/b.live.size();
            double merit=f*(1-f)*b.pos.size()/log(1.+b.live.size());
            if(merit>best){best=merit;which=i;split=j;letter=c;}
        }
    }
    incumbent=min(incumbent,value(v,g));
    if(prune(a,l,g))return;
    assert(which>=0);
    auto &live=l[which].live;
    auto save=live;
    for(int yes:{1,0}){
        live.clear();
        for(auto w:save)if(((*w)[split]==letter)==yes)live.push_back(w);
        assert(!live.empty() && live.size()<save.size());
        solve(l,g);
    }
    live.swap(save);
}
void run(Lines &l,const Groups &g){
    State state;
    for(auto &b:l){
        auto &z=state.emplace_back();z.pos=b.pos;
        for(auto &w:b.choices)z.live.push_back(&w);
    }
    for(int i=0;i<int(g.size());i++)for(int p:g[i])rankAt[p]=i;
    solve(state,g);
}
int main(){
    for(int h=0;h<256;h++){
        Lines l;
        V x;
        Mask copy[8];
        for(int j=0;j<4;j++){
            B u=(h>>(2*j))&1,w=(h>>(2*j+1))&1;
            l.push_back({{2*j,2*j+1},{{u,w},{w,u}}});
            x.push_back((j+u)%3);x.push_back((2*j+w)%3);
        }
        auto g=group(x);
        // Keep only repeated positions, as in build().
        for(auto &a:l)for(int j=int(a.pos.size())-1;j>=0;j--){
            if(count(x.begin(),x.end(),x[a.pos[j]])==1){
                a.pos.erase(a.pos.begin()+j);
                for(auto &w:a.choices)w.erase(w.begin()+j);
            }
        }
        int z=brute(g,l,0,copy);
        incumbent=9;run(l,g);assert(incumbent==z);
    }
    Book b(0);
    vector<Masks> m;
    for(int r=0;r<50;r++)m.push_back(possible(b.runs[r][0],b.lengths[r]));
    for(auto &x:eyes()){
        int k=x.size();
        auto g=group(x);
        vector<vector<pair<int,int>>> list(k+1);
        for(int r=0;r<50;r++)for(int p=0;p+k<=int(m[r].size());p++){
            auto a=m[r].data()+p;
            int lb=viaSubsets(g,a);
            assert(lb==viaLetters(g,a));
            list[lb].emplace_back(r,p);
        }
        incumbent=k;nodes=certs=checks=0;
        for(int lb=0;lb<incumbent;lb++){
            for(auto [r,p]:list[lb]){
                auto l=build(b,r,p,k,g);
                run(l,g);
            }
            cout<<k<<" "<<lb<<" "<<incumbent<<" "<<list[lb].size()<<" "<<nodes<<" "<<certs<<" "<<checks<<" "<<elapsed()<<endl;
        }
        cout<<"minimum "<<k<<" "<<incumbent<<" "<<elapsed()<<endl;
    }
}
