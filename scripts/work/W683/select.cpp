#include "selection.h"
struct Proof {
    Mask incompatible;
    int singleton;
};
Proof bound(const Log &lines,char method,bool reorder,const vector<int> &owner={}) {
    // At most nine panels, or use one large stream when ordering is fixed.
    int n=reorder?int(lines.size()):1;
    array<array<vector<int>,9>,82> draws;
    Mask labels=0;
    for(int m=0;m<int(lines.size());m++) for(auto [r,d]:lines[m]) {
        draws[r][reorder?m:0].push_back(d);
        labels|=one(r);
    }
    Mask possible[82]{},neighbours[82]{};
    int lo[82][9]{};
    int singles=0;
    for(int r=0;r<82;r++) if(labels&one(r)) {
        possible[r]=one(81)-1;
        for(int m=0;m<n;m++) if(!draws[r][m].empty()) {
            auto &v=draws[r][m];
            auto mm=minmax_element(v.begin(),v.end());
            lo[r][m]=*mm.first;
            for(int h=2;h<=82;h++) {
                bool agree=bin(*mm.first,h,method)==bin(*mm.second,h,method);
                bool direct=all_of(v.begin(),v.end(),[&](int d){
                    return alternative(d,h,method)==alternative(v[0],h,method);
                });
                assert(direct==agree);
                if(!agree) possible[r]&=~one(h-2);
            }
        }
        singles+=!possible[r];
    }
    for(int r=0;r<82;r++) if(labels&one(r)) for(int u=0;u<r;u++) if(labels&one(u)) {
        Mask sizes=possible[r]&possible[u];
        bool ok=false;
        for(int h=2;sizes && h<=82 && !ok;h++) if(sizes&one(h-2)) {
            ok=true;
            for(int m=0;m<n;m++) if(lo[r][m] && lo[u][m] &&
                    bin(lo[r][m],h,method)==bin(lo[u][m],h,method)) ok=false;
        }
        if(!owner.empty() && owner[r]==owner[u]) assert(ok);
        if(ok) {
            neighbours[r]|=one(u);
            neighbours[u]|=one(r);
        }
    }
    Mask left=labels,cert=0;
    while(left) {
        int best=83,selected=-1;
        for(int r=0;r<82;r++) if(left&one(r)) {
            int degree=sizeOf(left&neighbours[r]);
            if(degree<best) {best=degree;selected=r;}
        }
        cert|=one(selected);
        left &= ~neighbours[selected]&~one(selected);
    }
    assert(sizeOf(cert)>=singles);
    // Recheck the selected non-edges directly from each rank's first
    // observed index, skipping no k even for forced singleton ranks.
    for(int r=0;r<82;r++) if(cert&one(r)) for(int u=0;u<r;u++) if(cert&one(u)) {
        for(int h=2;h<=82;h++) {
            bool conflict=false;
            for(int m=0;m<n && !conflict;m++) {
                int seen[2]={-1,-1};
                for(int q=0;q<2;q++) for(int state:draws[q?r:u][m]) {
                    int y=alternative(state,h,method);
                    if(seen[q]!=-1 && y!=seen[q]) {conflict=true;break;}
                    seen[q]=y;
                }
                conflict|=seen[0]>=0 && seen[0]==seen[1];
            }
            assert(conflict);
        }
    }
    return {cert,singles};
}
string binary(Mask v) {
    string ans;
    for(int i=0;i<82;i++) ans+=v&one(i)?'1':'0';
    return ans;
}

int main() {
    Packet prose(2);
    for(auto &text:prose) {
        int n;
        cin>>n;
        text.resize(n);
        for(int &x:text) cin>>x;
    }
    vector<Rule> menu;
    int stop;
    char base,shuf,order;
    string frame,op;
    while(cin>>stop && stop) {
        cin>>base>>shuf>>order>>frame>>op;
        for(string timing:{"before","after","copy"}) for(int skip:{0,1}) {
            if(skip && frame!="sent" && frame!="skip") continue;
            menu.push_back({stop,base,shuf,order,frame,op,timing,skip});
        }
    }
    int plants=0;
    for(auto &k:menu) for(char picker:{'R','F'}) for(int fi:{0,1}) {
        int letters=fi?30:27;
        Pools pool(letters);
        vector<int> owner(82);
        for(int r=0;r<82;r++) {
            owner[r]=r==0?0:1+(r-1)%(letters-1);
            pool[owner[r]].push_back(r);
        }
        vector<int> wire{50,66,5};
        wire.resize(k.first());
        auto r=physical(k,wire,0,prose[fi],pool,picker);
        assert(r==inverse(k,wire));
        for(size_t j=0;j<r.size();j++) assert(owner[r[j].first]==prose[fi][j]);
        auto proof=bound({r},picker,false,owner);
        assert(sizeOf(proof.incompatible)<=letters);
        plants++;
    }
    Packet wires(9);
    for(auto &w:wires) {
        int n;
        cin>>n;
        w.resize(n);
        for(int &v:w) cin>>v;
    }
    map<Log,int> unique;
    int i=0;
    cout<<"trace_id,setting,stream,sentinel_draw,alias,picker,membership,singleton,lower,certificate\n";
    for(auto &k:menu) {
        Log log;
        for(int m=0;m<9;m++) {
            auto trace=physical(k,wires[m],m);
            assert(trace==inverse(k,wires[m]));
            log.push_back(trace);
        }
        i++;
        auto prior=unique.emplace(log,i);
        for(char picker:{'R','F'}) for(bool relax:{false,true}) {
            auto p=bound(log,picker,relax);
            cout<<i<<','<<k.name()<<','<<k.timing<<','<<k.sentinelDraw<<','
                <<(prior.second?0:prior.first->second)<<','<<picker<<','
                <<(relax?"reorder":"fixed")<<','<<p.singleton<<','<<sizeOf(p.incompatible)
                <<','<<binary(p.incompatible)<<'\n';
        }
    }
    cerr<<"{\"traces\":"<<menu.size()<<",\"unique\":"<<unique.size()<<",\"plants\":"<<plants<<"}\n";
}
