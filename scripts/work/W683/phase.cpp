#include "progression.h"
int controls() {
    int count=0;
    for(int n:{6,7,8,9,10}) {
        Check test(n);
        for(int d=1;d*2<n;d++) {
            for(int sub=0;sub<(1<<n);sub++) {
                vector<int> picked;
                for(int i=0;i<n;i++) if(sub>>i&1) picked.push_back(i);
                int seen=0;
                for(int j=0;j<3;j++) for(int a=0;a<n;a++) {
                    int u=0;
                    for(int i=0;i<j+2;i++) u|=1<<((a+i*d)%n);
                    if(__builtin_popcount(u)==j+2 && (u&sub)==sub) seen|=1<<j;
                }
                assert(test.status(picked,d)==seen);
                count++;
            }
        }
    }
    return count;
}
int main() {
    int tiny=controls();
    Check standard;
    // An English and a Finnish plant using row-dependent offsets.
    int plants=0;
    for(int f:{0,1}) {
        int n;
        cin>>n;
        vector<int> text(n);
        for(auto &x:text) cin>>x;
        Visit v[83];
        for(int m=0;m<9;m++) {
            int visited[83]={},g=5;
            for(int t=0;t<n;t++) {
                Event e{0,{t,visited[g]++,m}};
                int d=1+g%40;
                if(g%2) d=82-d;
                e.r=(11*g+text[t]*d+(3*g+4)*e.t[g%3])%82;
                v[g].push_back(e);
                g=(g+e.r+1)%83;
            }
        }
        for(int g=0;g<83;g++) if(!v[g].empty()) {
            assert(standard.drifting(v[g],g%3)&(1<<f));
            plants++;
        }
    }
    cout<<"setting,width,no_drift,event,visit,panel,any,free_panel,fail_any,fail_free\n";
    string key;
    int start;
    long long groups=0;
    while(cin>>key>>start) {
        Visit events[83];
        for(int m=0;m<9;m++) {
            int n;
            cin>>n;
            int visited[83]={};
            for(int t=0;t<n;t++) {
                int g,r;
                cin>>g>>r;
                events[g].push_back({r,{t,visited[g]++,m}});
            }
        }
        Mask fail[3][6]{};
        for(int g=0;g<83;g++) if(!events[g].empty()) {
            groups++;
            int picked[6]{};
            for(int i=0;i<4;i++) picked[i]=standard.drifting(events[g],i-1);
            picked[4]=picked[1]|picked[2]|picked[3];
            picked[5]=standard.jump(events[g]);
            for(int j=0;j<3;j++) for(int i=0;i<6;i++) if(!(picked[i]>>j&1)) fail[j][i]|=one(g);
        }
        for(int j=0;j<3;j++) {
            cout<<key<<','<<standard.thresholds[j];
            for(auto mask:fail[j]) cout<<','<<sizeOf(mask);
            for(int k:{4,5}) {
                cout<<',';
                for(int i=0;i<83;i++) cout<<int((fail[j][k]>>i)&1);
            }
            cout<<'\n';
        }
    }
    cerr<<"{\"tiny\":"<<tiny<<",\"plant_sources\":"<<plants<<",\"sources\":"<<groups<<"}\n";
}
