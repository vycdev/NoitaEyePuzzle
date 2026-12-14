// Independent replay: a word starts from the actual card under h (or reset).
// Anchor angles depend only on this card, never on the preceding word speeds.
#include "search.hpp"
#include <bitset>
using Sites=bitset<83>;
struct Word {
    int speed,end;
    Sites sites,distances;
};
struct Words:Search {
    vector<vector<vector<Word>>> table;
    vector<vector<int>> mark;
    Sites nbr[83][83], all;
    int dist(int x,int y)const {int d=abs(x-y);return min(d,n-d);}
    void add(Sites &sites,Sites &gaps,int r)const{
        if(sites[r])return;
        for(int x=0;x<n;x++) if(sites[x])gaps.set(dist(x,r));
        sites.set(r);
    }
    void prepare() override {
        table.clear();table.resize(packets.size());mark.resize(packets.size());
        for(int p=0;p<int(packets.size());p++){
            table[p].resize(packets[p].size());
            mark[p].assign(packets[p].size(),-1);
        }
        all.reset();
        for(int i=0;i<n;i++){
            all.set(i);
            for(int d=1;d<=n/2;d++){
                nbr[i][d].reset();
                nbr[i][d].set((i+d)%n);nbr[i][d].set((i+n-d)%n);
            }
        }
    }
    vector<Word>& arcs(int p,int start){
        auto &out=table[p][start];
        if(mark[p][start]==h)return out;
        out.clear();mark[p][start]=h;
        const Panel &msg=packets[p];
        auto index=[&](int c){return int(find(deck.begin(),deck.end(),c)-deck.begin());};
        int anchor=start?start-1:0;
        int offset=start?h-index(msg[anchor]):0;
        for(int step=1;step<n;step++){
            Word w{step,0,{},{}};
            w.sites.set(h);
            for(int t=start;t<int(msg.size());t++){
                int x=(index(msg[t])+offset-(t-anchor)*step)%n;
                if(x<0)x+=n;
                if(x==h && t==start)break;
                add(w.sites,w.distances,x);
                if(w.distances[dist(step,0)] || int(w.sites.count())>A)break;
                if(x==h || t+1==int(msg.size())){
                    w.end=t+1;
                    out.push_back(w);
                    break;
                }
            }
        }
        if(!hint.empty()){
            int d=guide(p,start);
            auto it=find_if(out.begin(),out.end(),[&](const Word &w){return w.speed==d;});
            if(it!=out.end())iter_swap(out.begin(),it);
        }
        return out;
    }
    Sites neighbors(int i,const Sites &speeds){
        Sites res;
        for(int d=1;d<=n/2;d++)if(speeds[d])res|=nbr[i][d];
        return res;
    }
    Sites allowed(const Sites &bank,const Sites &speeds){
        Sites cand=all&~bank;
        for(int i=0;i<n;i++)if(bank[i])cand&=~neighbors(i,speeds);
        return cand;
    }
    // A matching in the residual conflict graph gives a vertex-cover lower bound.
    bool possible(Sites cand,const Sites &speeds,int need){
        int upper=int(cand.count());
        for(int i=0;upper>need && i<n;i++){
            if(!cand[i])continue;
            cand.reset(i);
            Sites adj=cand&neighbors(i,speeds);
            for(int k=i+1;k<n;k++)if(adj[k]){cand.reset(k);upper--;break;}
        }
        return upper>=need;
    }
    bool extend(Sites bank,Sites cand,const Sites &speeds){
        tick(true);
        if(int(bank.count())==A){
            Mask T=0;
            for(int i=0;i<n;i++)if(bank[i])T|=bit(i);
            verify(T);return true;
        }
        if(!possible(cand,speeds,A-int(bank.count())))return false;
        int best=-1,mx=-1;
        for(int i=0;i<n;i++)if(cand[i]){
            int k=int((cand&neighbors(i,speeds)).count());
            if(k>mx){mx=k;best=i;}
        }
        cand.reset(best);
        if(extend(bank|Sites().set(best),cand&~neighbors(best,speeds),speeds))return true;
        return mx>0 && extend(bank,cand,speeds);
    }
    bool path(int j,int start,Sites bank,Sites gaps,Sites speeds){
        int p=group[j];
        Mask sites=0;
        for(int i=0;i<n;i++)if(bank[i])sites|=bit(i);
        if(again(j,start,sites,speeds.to_ullong()))return false;
#ifdef AHEAD
        if(j+1<int(group.size())){
            Mask ds=0,bad=0,banned=0;
            for(int i=1;i<=n/2;i++){
                if(gaps[i])banned|=bit(i)|bit(n-i);
                if(speeds[i])ds|=bit(i)|bit(n-i);
            }
            for(Mask s=sites;s;s&=s-1){
                int i=first(s);
                bad|=((ds<<i)&(bit(n)-1))|(ds>>(n-i));
            }
            if(!ahead(j,sites,bad,ds,banned))return false;
        }
#endif
        for(auto &w:arcs(p,start)){
            tick();
            int d=dist(0,w.speed);
            if(gaps[d] || (speeds&w.distances).any() || int((bank|w.sites).count())>A){
                s.fail++;continue;
            }
            Sites ns=speeds;ns.set(d);
            Sites nb=bank,ng=gaps;
            for(int i=0;i<n;i++)if(w.sites[i])add(nb,ng,i);
            if((ns&ng).any()){s.fail++;continue;}
            Sites free=allowed(nb,ns);
            if(!possible(free,ns,A-int(nb.count()))){s.bound++;continue;}
            s.depth=max(s.depth,w.end);
            fill(steps[p].begin()+max(0,start-1),steps[p].begin()+w.end,w.speed);
            if(w.end<int(packets[p].size())){
                if(path(j,w.end,nb,ng,ns))return true;
            }else if(j+1<int(group.size())){
                if(path(j+1,0,nb,ng,ns))return true;
            }else {
                s.leaves++;
                if(extend(nb,free,ns))return true;
            }
        }
        return false;
    }
    bool solve()override{
        seen.clear();
        Sites bank,gaps;
        bank.set(h);
#ifndef ORIGINAL
        for(int p:group){
            int x=int(find(deck.begin(),deck.end(),packets[p][0])-deck.begin());
            if(x==h)return false;
            add(bank,gaps,x);
        }
#endif
        return path(0,0,bank,gaps,{});
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Words search;
    while(search.run()){}
}
