#include "fast.hpp"
// Each row gives the image of slots at elapsed tape time t with holds removed.
struct Calendar {
    vector<Perm> slot,deck;
    int period;
    bool first;
    Calendar(const vector<pair<int,int>>& seq,int events,bool before):period(seq.size()),first(before){
        slot.push_back(identity());
        deck.push_back(identity());
        vector<Perm> prefix{identity()};
        for(auto ab:seq){
            auto [i,j]=ab;
            auto p=prefix.back();
            if(!first || (i && j)) swap(p[i],p[j]);
            prefix.push_back(p);
        }
        // Physical unheld trajectory versus a power of the period gather
        // composed with a partial turn.
        Perm d=identity(),power=d;
        for(int t=1;t<=period*(events-1);t++){
            auto [i,j]=seq[(t-1)%period];
            if(!first || (i && j)) swap(d[i],d[j]);
            slot.push_back(inverse(d));
            if(t%period==0){
                Perm p=power;
                for(int s=0;s<83;s++) power[s]=p[prefix.back()[s]];
            }
            Perm p;
            for(int s=0;s<83;s++){
                p[s]=power[prefix[t%period][s]];
                assert(slot[t][p[s]]==s);
            }
            deck.push_back(p);
        }
    }
};

// Primary route: merge intervals [u,u+L] and locate each demand by its
// original coordinate. Secondary: keep all times, expand by a sliding
// sum, and locate permissible original coordinates from the gather.
struct Answer {int failed; int terminal;};
Answer run(const Calendar& cal,Perm initial,const Wire& line,int A,int L,int size){
    assert(L<=cal.period);
    Perm pos=inverse(initial),d=initial;
    array<bool,83> seen{};
    array<int,83> earliest;
    earliest.fill(10000000);
    array<int,83> lastPossible;
    lastPossible.fill(-1);
    vector<int> times{0};
    vector<Byte> mask{1};
    for(int k=0;k<int(line.size());k++){
        int glyph=line[k];
        int x=pos[glyph];
        int x2=find(d.v,d.v+size,glyph)-d.v;
        assert(x==x2);
        bool repeated=find(line.begin(),line.begin()+k,glyph)!=(line.begin()+k);
        assert(repeated==seen[glyph]);
        if(k){
            vector<int> expanded;
            int last=-1;
            for(int u:times){
                for(int t=max(last+1,u);t<=u+L;t++) expanded.push_back(t);
                last=u+L;
            }
            times.swap(expanded);
            if(!cal.first){
                for(int t:times){
                    int z=cal.deck[t][0];
                    earliest[z]=min(earliest[z],t);
                }
            }
        }
        vector<int> kept;
        for(int t:times){
            int r=cal.slot[t][x];
            if((r>=1 && r<=A) || (!cal.first && (seen[glyph] || earliest[x]<=t)))
                kept.push_back(t);
        }
        // Independent mask route. Include any earlier reachable endpoint
        // before reading this glyph, whether or not its own rank passes.
        vector<Byte> row(1+k*L);
        int mass=0;
        for(int t=0;t<int(row.size());t++){
            if(t<int(mask.size())) mass+=mask[t];
            if(t>L) mass-=mask[t-L-1];
            if(!mass) continue;
            const auto& g=cal.deck[t];
            if(!cal.first && k>0){
                int& z=lastPossible[g[0]];
                if(z==-1 || t<z) z=t;
            }
            bool ok=find(g.v+1,g.v+A+1,x2)!=g.v+A+1;
            row[t]=ok || (!cal.first && (repeated || (lastPossible[x2]>=0 && lastPossible[x2]<=t)));
        }
        int n=0;
        for(int t=0;t<int(row.size());t++) if(row[t]){
            assert(n<int(kept.size()) && kept[n]==t);
            n++;
        }
        assert(n==int(kept.size()));
        if(kept.empty()) return {k,0};
        mask.swap(row);
        times.swap(kept);
        seen[glyph]=true;
        if(cal.first){
            swap(pos[glyph],pos[d[0]]);
            swap(d[0],d[x2]);
        }
    }
    return {-1,int(times.size())};
}

int main(){
    auto start=chrono::steady_clock::now();
    Record rec;
    int ncase;
    cin>>ncase;
    for(int i=0;i<ncase;i++){
        int size,first,A,L,n,q;
        cin>>size>>first>>A>>L>>n>>q;
        vector<pair<int,int>> pairs(q);
        for(auto& ab:pairs) cin>>ab.first>>ab.second;
        Perm d=identity();
        for(int j=0;j<size;j++){int c;cin>>c;d[j]=c;}
        Wire line(n);
        for(int& v:line) cin>>v;
        Calendar cal(pairs,n,first);
        Answer r=run(cal,d,line,A,L,size);
        cout<<"control "<<i<<' '<<r.failed<<' '<<r.terminal<<"\n";
    }
    cout<<"controls "<<ncase<<endl;
    for(int dir:{1,-1}) for(int first:{0,1}){
        for(int origin=0;origin<82;origin++){
            vector<pair<int,int>> pairs;
            int t=origin;
            for(int u=0;u<82;u++){
                pairs.emplace_back(82-t,rec.j[t]);
                t=(t+dir+82)%82;
            }
            Calendar cal(pairs,140,first);
            for(int m=3;m<9;m++) for(int h:{0,1}){
                const auto& w=rec.lines[m];
                Perm d=rec.deck;
                if(h) swap(d[0],*find(d.v,d.v+83,w[2]));
                Wire line(w.begin()+3,w.end());
                for(int A:{27,30,37}){
                    Answer r=run(cal,d,line,A,82,83);
                    cout<<dir<<' '<<first<<' '<<origin<<' '<<m<<' '<<h<<' '<<A<<' '
                        <<(r.failed<0?-1:r.failed+3)<<' '<<r.terminal<<"\n";
                }
            }
        }
        cerr<<"completed "<<dir<<","<<first<<endl;
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
