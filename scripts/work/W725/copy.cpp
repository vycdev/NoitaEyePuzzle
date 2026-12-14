// Conditional paired automaton. At non-branching first use the rank still costs one.
// Beyond the prefix, project candidate sets into cost-residue-history bins.
#include <cstdint>
#include <vector>
#include <cassert>
#include <algorithm>
#include <iostream>
using namespace std;
using Mask=unsigned __int128;
using I=int64_t;
struct Rule {int rank,to[2];};
struct Layer {
    vector<Rule> table;
    int bits=0;
};
struct Box {
    Mask absent,zero,one;
};
struct Bucket {
    vector<int> lookup,keys;
    vector<Box> boxes;
    int used=0;
    void put(int code,const Box &value,I &joins) {
        int pos=lookup[code];
        if(pos<0) {
            lookup[code]=used++;
            if(int(keys.size())<used) {
                keys.push_back(code);boxes.push_back(value);
            }else{
                keys[used-1]=code;boxes[used-1]=value;
            }
        }else{
            ++joins;
            Box &a=boxes[pos];
            a.absent|=value.absent;
            a.zero|=value.zero;
            a.one|=value.one;
        }
    }
    void clear() {
        for(int i=0;i<used;++i)lookup[keys[i]]=-1;
        used=0;
    }
};
struct Proof {
    vector<Layer> layers;
    int count,capacity,depth,base,cap;
    I nodes=0,questions=0,reads=0,updates=0,merges=0,left=0,shorts=0,rounds[3]{},dead=0;
    int far=0;
    unsigned mix[82][2];
    Bucket buffers[2];
    bool project(int j,int state,Mask active,Mask ones,int used,int bits) {
        int field=(1<<bits)-1;
        int stop=(capacity-used)<<bits;
        Bucket *cur=buffers,*next=buffers+1;
        cur->put(state,{~active,active^ones,ones},merges);
        while(j<count && cur->used) {
            int take=layers[j].bits,shift=layers[j+1].bits;
            int pick=(1<<take)-1;
            const Rule *table=layers[j].table.data();
            reads+=cur->used;
            for(int i=0;i<cur->used;++i) {
                int id=cur->keys[i];
                cur->lookup[id]=-1;
                Rule a=table[id&pick];
                int high=id>>take;
                int r=a.rank;
                Mask f=Mask(1)<<r;
                Box v=cur->boxes[i];
                bool fresh=(v.absent&f) && high<stop;
                if(!fresh) {
                    if(a.to[0]>=0&&(v.zero&f)){
                        ++updates;
                        next->put((high<<shift)+a.to[0],{v.absent&~f,v.zero,v.one&~f},merges);
                    }
                    if(a.to[1]>=0&&(v.one&f)){
                        ++updates;
                        next->put((high<<shift)+a.to[1],{v.absent&~f,v.zero&~f,v.one},merges);
                    }
                } else {
                    if(a.to[0]>=0) {
                        ++updates;
                        Box z{v.absent&~f,v.zero|f,v.one&~f};
                        int addr=(high&~field)+(field+1)+((high+mix[r][0])&field);
                        next->put((addr<<shift)+a.to[0],z,merges);
                        if(v.zero&f){++updates;next->put((high<<shift)+a.to[0],z,merges);}
                    }
                    if(a.to[1]>=0) {
                        ++updates;
                        Box z{v.absent&~f,v.zero&~f,v.one|f};
                        int addr=(high&~field)+(field+1)+((high+mix[r][1])&field);
                        next->put((addr<<shift)+a.to[1],z,merges);
                        if(v.one&f){++updates;next->put((high<<shift)+a.to[1],z,merges);}
                    }
                }
            }
            cur->used=0;
            swap(cur,next);
            ++j;
        }
        far=max(far,j);
        bool alive=cur->used;
        cur->clear();
        return alive;
    }
    int solve(int j,int state,Mask active,Mask ones,int used,int d) {
        if(nodes>=cap)return -1;
        ++nodes;
        while(j<count) {
            const Rule &a=layers[j].table[state];
            Mask f=Mask(1)<<a.rank;
            if(active&f) {
                state=a.to[bool(ones&f)];
                if(state<0){++dead;return 0;}
                ++j;
            }else if(used==capacity){++dead;return 0;}
            else if(a.to[0]<0 || a.to[1]<0){
                int b=a.to[0]<0;
                active|=f;
                if(b)ones|=f;
                ++used;
                state=a.to[b];
                ++j;
            }else if(d==depth) {
                ++questions;
                for(int pass=0;pass<3;++pass) {
                    ++rounds[pass];
                    if(!project(j,state,active,ones,used,base+2*pass))return 0;
                }
                ++left;
                return 1;
            }else{
                int l=solve(j+1,a.to[0],active|f,ones,used+1,d+1);
                if(l<0)return l;
                int r=solve(j+1,a.to[1],active|f,ones|f,used+1,d+1);
                return r<0?r:max(l,r);
            }
        }
        ++shorts;
        return 1;
    }
    void run() {
        layers.resize(count+1);
        unsigned seed=725;
        for(auto &row:mix)for(auto &v:row) {
            seed=seed*22695477u+1u;
            v=seed>>12;
        }
        int largest=0;
        for(int k=0;k<count;++k) {
            auto &layer=layers[k];
            int len;cin>>len;
            while((1<<layer.bits)<len)++layer.bits;
            largest=max(largest,layer.bits);
            layer.table.resize(len);
            for(auto &a:layer.table)cin>>a.rank>>a.to[0]>>a.to[1];
        }
        assert(cin);
        for(auto &b:buffers)b.lookup.assign((capacity-depth+1)<<(base+4+largest),-1);
        int result=count?solve(0,0,0,0,0,0):0;
        cout<<result<<' '<<nodes<<' '<<questions<<' '<<reads<<' '<<updates<<' '<<merges
            <<' '<<left<<' '<<shorts<<' '<<far;
        for(I x:rounds)cout<<' '<<x;
        cout<<' '<<dead<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Proof a;
        if(!(cin>>a.count>>a.capacity>>a.depth>>a.base>>a.cap))break;
        a.run();
    }
}
