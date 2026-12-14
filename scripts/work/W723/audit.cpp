// Final physical audit. Rebuild accepted actions from a fresh generator
// per successful start. Apply each gather by undoing the recorded swaps.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <vector>
using namespace std;
using Row=array<unsigned char,83>;
using Table=array<Row,83>;
using Msg=array<vector<int>,9>;
const string gen="generated/work_W723/";
const int P=2147483647;
struct Draw {
    int x;
    int operator()(int i) {
        int y=16807*(x%127773)-2836*(x/127773);
        x=y<=0?y+P:y;
        int64_t q=int64_t(i)*x;
        return int(q/P + (2*(q%P)>P));
    }
};
Msg read_messages() {
    ifstream in("data/derived/trigrams.csv");
    string line;
    getline(in,line);
    Msg result;
    while(getline(in,line)) {
        replace(line.begin(),line.end(),',',' ');
        istringstream input(line);
        string name,orientation,digits;
        int j,k,x;
        input>>name>>j>>k>>orientation>>digits>>x;
        int panel=2*(name.back()-'1')+(name[0]=='w');
        assert(x==stoi(digits,nullptr,5) && int(result.at(panel).size())==j);
        result[panel].push_back(x);
    }
    return result;
}
int main() {
    auto before=chrono::steady_clock::now();
    auto data=read_messages();
    vector<array<int,83>> menus[2];
    ifstream schedules(gen+"tables.txt");
    int start,first;
    schedules>>start>>first;
    assert(start==234899046);
    vector<int> state(65537);
    Draw roll{first};
    for(int d=65536;d>=0;--d) {
        state[d]=roll.x;
        roll(1);
    }
    assert(state[0]==start);
    int c,k;
    while(schedules>>c>>k) {
        array<int,83> schedule{};
        for(int j=1;j<=82;j++) schedules>>schedule[j];
        assert(k==int(menus[c-82].size()));
        menus[c-82].push_back(schedule);
    }
    ifstream cuts(gen+"cuts.tsv"),panels(gen+"panels.txt"),packets(gen+"packets.txt");
    string line;
    getline(cuts,line);
    int a,d,id;
    map<Table,int> tables;
    long long actions=0,aborts=0,steps=0,rounds=0,missing=0,whole=0,matched=0,successful=0;
    while(cuts>>c>>k>>a>>d>>id) {
        successful++;
        Table table{};
        bool have[83]={};
        Draw rng{state.at(d)};
        int used=0,kept=0;
        while(kept<a) {
            Row swaps{},cards{};
            iota(cards.begin(),cards.end(),0);
            int stop=c;
            bool aborted=false;
            for(int j=1;j<=stop;j++) {
                int i=83-j;
                int v=swaps[i]=rng(i);
                swap(cards[i],cards[v]);
                used++;
                if(i && v==0 && cards[i]==0 && have[i]) {
                    stop=menus[c-82].at(k)[j];
                    assert(stop>=j && stop<=c);
                    aborted=true;
                }
            }
            int site=int(find(cards.begin(),cards.end(),0)-cards.begin());
            assert(used<=d && (aborted==have[site]));
            if(aborted) {aborts++;continue;}
            if(!site) continue;
            table[site]=swaps;
            have[site]=true;
            kept++;
            actions++;
        }
        assert(used==d && rng.x==start);
        steps+=used;
        Row b{},nine{};
        iota(b.begin(),b.end(),0);
        for(int i=82;i;i--) {
            int v=rng(i);
            swap(b[i],b[v]);
            if(i==74) {nine=b;assert(rng.x==1465118639);}
        }
        assert(rng.x==278659395);
        for(int p=0;p<9;p++) assert(b[74+p]==data[p][0] && nine[74+p]==b[74+p]);
        auto fresh=tables.emplace(table,int(tables.size()));
        assert(fresh.first->second==id);
        if(!fresh.second) continue;
        for(string deck:{"D9","D"}) for(int f:{1,3}) {
            string key=to_string(id)+"-"+deck+"-"+to_string(f);
            string row;
            getline(panels,row);
            replace(row.begin(),row.end(),',',' ');
            istringstream str(row);
            string tag;
            str>>tag;
            assert(key==tag);
            int depth[9];
            string miss[9];
            for(int &v:depth) str>>v;
            for(auto &v:miss) str>>v;
            if(a==82) {
                int skip;
                packets>>tag>>skip;
                assert(tag==key && skip==3);
                whole++;
            }
            for(int p=0;p<9;p++) {
                string stream;
                if(a==82) packets>>stream;
                Row hand=deck=="D9"?nine:b;
                int j=f;
                for(;j<int(data[p].size());j++) {
                    int r=int(find(hand.begin(),hand.end(),data[p][j])-hand.begin());
                    if(!have[r]) {
                        assert(to_string(r)==miss[p]);
                        missing++;
                        break;
                    }
                    if(a==82) assert(stoi(stream.substr(2*(j-f),2),nullptr,16)==r-1);
                    for(int i=1;i<=82;i++) swap(hand[i],hand[table[r][i]]);
                    assert(int(hand[0])==data[p][j]);
                    matched++;
                }
                if(j==int(data[p].size())) assert(miss[p]=="-");
                assert(j-f==depth[p]);
                if(a==82) assert(int(stream.size())==2*(j-f));
                rounds++;
            }
        }
    }
    assert(!getline(panels,line) && !(packets>>line));
    double seconds=chrono::duration<double>(chrono::steady_clock::now()-before).count();
    cout<<"{\"cuts\":"<<successful<<",\"draws\":"<<steps<<",\"accepted\":"<<actions
        <<",\"aborts\":"<<aborts<<",\"tables\":"<<tables.size()<<",\"panels\":"<<rounds
        <<",\"matched\":"<<matched<<",\"blocked\":"<<missing<<",\"complete_packets\":"<<whole
        <<",\"seconds\":"<<seconds<<"}\n";
}
