#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using M=unsigned __int128;
using Clock=chrono::steady_clock;
int bits(M x){
    return __builtin_popcountll((unsigned long long)x)+__builtin_popcountll((unsigned long long)(x>>64));
}
int low(M x){
    auto l=(unsigned long long)x;
    return l?__builtin_ctzll(l):64+__builtin_ctzll((unsigned long long)(x>>64));
}
bool extend=false, last=false, bijection=false;
struct Count{
    int n,k,limit;
    M full;
    vector<vector<int>> values;
    vector<int> lengths;
    vector<vector<M>> rotations;
    long long nodes=0;
    Clock::time_point start;
    M shifts(int idx,M u,int room){
        if(room>=lengths[idx]) return full;
        // For each possible translation, track <=j misses at all j.
        // Bit t passes a member v iff v+t is already in the union.
        M mask[84];
        fill(mask,mask+room+1,full);
        for(int v:values[idx]){
            M cover=((u>>v)|(u<<(n-v)))&full;
            for(int j=room;j>0;--j) mask[j]=(mask[j]&cover)|mask[j-1];
            mask[0]&=cover;
            if(!mask[room]) break;
        }
        return mask[room];
    }
    bool over(){
        return ++nodes>(last?100000000:5000000) || (nodes%4096==0 && chrono::duration<double>(Clock::now()-start).count()>=(last?180:30));
    }
    int visit(M u,int i,M taken){
        if(over()) return -1;
        int room=k-bits(u);
        if(bijection && i==limit && int(values.size())==n){
            M cover=taken;
            for(int j=limit;j<n;++j){
                M candidates=shifts(j,u,room)&~taken;
                if(!candidates) return 0;
                cover|=candidates;
            }
            return cover==full;
        }
        if(!room || (extend && i==limit)) for(int j=limit;j<(int)values.size();++j)
            if(!shifts(j,u,room)) return 0;
        if(i==limit) return 1;
        M valid=shifts(i,u,room)&~taken;
        while(valid){
            int t=low(valid);
            int ret=visit(u|rotations[i][t],i+1,taken|(M(1)<<t));
            if(ret) return ret;
            valid&=valid-1;
        }
        return 0;
    }
    int verify(M u,int i,M taken){
        if(over()) return -1;
        int cap=bits(u);
        if(bijection && i==limit && int(rotations.size())==n){
            M usable=taken;
            for(int j=limit;j<n;++j){
                bool fits=false;
                for(int t=0;t<n;++t) if(!((taken>>t)&1) && bits(u|rotations[j][t])<=k){
                    usable|=M(1)<<t;
                    fits=true;
                }
                if(!fits) return 0;
            }
            return usable==full;
        }
        if(cap==k || (extend && i==limit)){
            for(int j=limit;j<(int)rotations.size();++j){
                bool fits=false;
                for(auto x:rotations[j]) if(bits(x&~u)<=k-cap){fits=true;break;}
                if(!fits) return 0;
            }
        }
        if(i==limit) return 1;
        int target=cap+lengths[i]-k;
        for(int t=n-1;t>=0;--t){
            if((taken>>t)&1) continue;
            M x=rotations[i][t];
            if(bits(u&x)<target) continue;
            int ret=verify(u|x,i+1,taken|(M(1)<<t));
            if(ret) return ret;
        }
        return 0;
    }
    void run(vector<M> groups,int mod,int size,int selected,bool reverse){
        n=mod;
        k=size;
        limit=selected;
        full=(M(1)<<n)-1;
        if(reverse) swap(groups[0],groups[1]);
        for(M g:groups){
            lengths.push_back(bits(g));
            vector<int> members;
            for(int i=0;i<n;++i) if((g>>i)&1) members.push_back(i);
            values.push_back(members);
            vector<M> row(n);
            for(int t=0;t<n;++t){
                if(reverse) for(int j:members) row[t]|=M(1)<<((j+n-t)%n);
                else row[t]=((g<<t)|(g>>(n-t)))&full;
            }
            rotations.push_back(row);
        }
        start=Clock::now();
        int ret=bits(groups[0])>k?0:(reverse?verify(groups[0],1,1):visit(groups[0],1,1));
        cout<<ret<<" "<<nodes<<" ";
    }
};
int main(int argc,char** argv){
    extend=argc>1; last=argc>2; bijection=argc>3;
    int mod,size,m,selected;
    while(cin>>mod>>size>>m>>selected){
        vector<M> groups;
        for(int i=0;i<m;++i){
            string s;cin>>s;
            M x=0;
            for(char ch:s) x=2*x+(ch=='1');
            groups.push_back(x);
        }
        Count().run(groups,mod,size,selected,false);
        Count().run(groups,mod,size,selected,true);
        cout<<endl;
    }
}
