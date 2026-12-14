#include "selection.h"
#include "progression.h"
#include <set>

using Fail=array<int,3>;
Fail test(const map<int,vector<int>> &groups,const Check &ap) {
    Fail missed{};
    for(auto &item:groups) {
        auto &values=item.second;
        if(values.size()<2) continue;
        int possible=0;
        for(int d=1;d<=40 && possible!=7;d++) possible|=ap.status(values,d);
        for(int i=0;i<3;i++) if(!(possible>>i&1)) missed[i]++;
    }
    return missed;
}

vector<int> unmask(const Line &line,char mode,int sign) {
    vector<int> out;
    for(auto [r,state]:line) out.push_back((r+82-sign*bin(state,82,mode))%82);
    return out;
}
Pools adders(int sign) {
    Pools books(82);
    for(int x=0;x<82;x++) for(int u=0;u<82;u++)
        books[x].push_back((x+82+sign*u)%82);
    return books;
}
int main() {
    Check ap;
    vector<Rule> menu;
    int stop;
    char base,shuffle,order;
    string frame,op;
    while(cin>>stop && stop) {
        cin>>base>>shuffle>>order>>frame>>op;
        for(string policy:{"before","after","copy"}) for(int dummy:{0,1}) {
            if(dummy && frame!="sent" && frame!="skip") continue;
            menu.push_back({stop,base,shuffle,order,frame,op,policy,dummy});
        }
    }
    Packet prose(2);
    for(auto &text:prose) {
        int n;
        cin>>n;
        text.resize(n);
        for(int &x:text) cin>>x;
    }
    auto minus=adders(-1),plus=adders(1);
    int plants=0;
    for(auto &r:menu) for(auto &text:prose) for(int sign:{-1,1}) for(char pick:{'R','F'}) {
        vector<int> panel{50,66,5};
        panel.resize(r.first());
        auto given=physical(r,panel,0,text,sign==1?plus:minus,pick);
        auto observed=inverse(r,panel);
        assert(given==observed && unmask(observed,pick,sign)==text);
        plants++;
    }
    Packet wires(9),recheck(9);
    for(Packet *q:{&wires,&recheck}) for(auto &w:*q) {
        int n;
        cin>>n;
        w.resize(n);
        for(int &x:w) cin>>x;
    }
    assert(wires==recheck);
    map<vector<int>,int> packets;
    int i=0,legal=0;
    cout<<"id,setting,stream,sentinel_draw,picker,sign,alias,ranks,hi,"
          "E1,W1,E2,W2,E3,W3,E4,W4,E5,state27,state30,state37,event27,event30,event37\n";
    for(auto &r:menu) {
        Log log;
        map<int,vector<int>> state,tick;
        for(auto &w:wires) {
            log.push_back(inverse(r,w));
            int j=0;
            for(auto [rank,s]:log.back()) {
                state[s].push_back(rank);
                tick[j++].push_back(rank);
            }
        }
        auto bystate=test(state,ap),bytime=test(tick,ap);
        for(char pick:{'R','F'}) for(int sign:{-1,1}) {
            i++;
            vector<int> serialized;
            Mask used=0;
            vector<int> counts;
            int hi=0;
            for(int m=0;m<9;m++) {
                auto p=unmask(log[m],pick,sign);
                auto &w=recheck[m];
                vector<int> actual(w.begin(),w.begin()+r.first());
                auto generated=physical(r,actual,m,p,sign==1?plus:minus,pick);
                assert(actual==w && generated==log[m]);
                int top=*max_element(p.begin(),p.end());
                if(top<30) {
                    cout.flush();
                    cerr<<"LEGAL "<<i<<' '<<m<<' ';
                    for(int c:p) cerr<<c<<' ';
                    cerr<<'\n';
                    legal++;
                }
                hi=max(hi,top);
                serialized.insert(serialized.end(),p.begin(),p.end());
                serialized.push_back(83);
                Mask seen=0;
                for(int c:p) seen|=one(c);
                counts.push_back(sizeOf(seen));
                used|=seen;
            }
            auto entry=packets.emplace(serialized,i);
            cout<<i<<','<<r.name()<<','<<r.timing<<','<<r.sentinelDraw<<','
                <<pick<<','<<sign<<','<<(entry.second?0:entry.first->second)
                <<','<<sizeOf(used)<<','<<hi;
            for(int a:counts) cout<<','<<a;
            for(int a:bystate) cout<<','<<a;
            for(int a:bytime) cout<<','<<a;
            cout<<'\n';
        }
    }
    cerr<<"{\"plants\":"<<plants<<",\"packets\":"<<i<<",\"unique\":"<<packets.size()
        <<",\"in_range\":"<<legal<<"}\n";
}
