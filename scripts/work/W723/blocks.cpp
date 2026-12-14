#define GROUP_WEIGHTS
#include "types.cpp"
#include "weighted.cpp"

bool initial_bits(Mask pool,const Packet& packet) {
    Mask start=0;
    do {
        bool ok=true;
        for(auto& word:packet) {
            Mask seen=start;
            for(int x:word) {
                if(seen&one(x)) {ok=false;break;}
                seen|=one(x);
                if(seen==pool) seen=0;
            }
        }
        if(ok) return true;
        start=(start-pool)&pool;
    } while(start && start!=pool);
    return false;
}

void common_tests() {
    Packet words;
    for(int l=0,m=1;l<=5;l++,m*=3)
        for(int v=0;v<m;v++) {
            vector<int> w;
            for(int j=0,z=v;j<l;j++,z/=3) w.push_back(z%3);
            words.push_back(w);
        }
    for(auto& u:words) for(auto& v:words) {
        Packet b{u,v};
        assert(common_offset(7,b)==initial_bits(7,b));
        assert(combined(b).fits(7)==initial_bits(7,b));
    }
    for(int n=2;n<=12;n++) for(int left=1;left<=n;left++) {
        Packet b;
        for(int i=0;i<9;i++) {
            vector<int> seq;
            for(int j=0;j<left;j++) seq.push_back((j+i)%left);
            for(int j=0;j<3*n;j++) seq.push_back((j+i)%n);
            if(i%3==1) seq.resize(left-1);
            b.push_back(seq);
        }
        assert(common_offset(one(n)-1,b) && combined(b).fits(one(n)-1));
    }
    cerr<<"common words "<<words.size()*words.size()<<endl;
}

int main() {
    auto before=clock();
    common_tests();
    partitions(511,0,0);
    int completed=0,assignments=0;
    string name;
    cout<<"key,status,extensions,leaves,rounds,pivots,nodes,sum,M,lower,weights\n";
    while(cin>>name) {
        Packet lines(9);
        for(auto& line:lines) {
            string word;
            cin>>word;
            for(size_t j=0;j<word.size();j+=2) line.push_back(stoi(word.substr(j,2),nullptr,16));
        }
        Proof p(lines);
        p.unresolved=[&](const Labels& ids,int n) {
            if(n==9) return;
            assert(n>=6);
            assignments++;
            string key=name+"/"+to_string(n);
            if(double(clock()-before)/CLOCKS_PER_SEC>=1195) {
                cout<<key<<",timeout,,,,,,,,,"<<endl;
                return;
            }
            Blocks b(n);
            for(int j=0;j<9;j++) b[ids[j]].push_back(lines[j]);
            b.erase(remove_if(b.begin(),b.end(),[](auto& v){return v.size()==1;}),b.end());
            try {solve(key,lines,b);}
            catch(Limit&) {cout<<key<<",cap,,,,,,,,,"<<endl;}
        };
        Labels labels{};
        p.visit(labels,0,0,0,p.base);
        if(++completed%25==0)
            cerr<<completed<<" "<<assignments<<" "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
    }
    cerr<<completed<<" "<<assignments<<" "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
}
