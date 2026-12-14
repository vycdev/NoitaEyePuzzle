#pragma once
#include "data.hpp"
#include <unordered_set>

namespace coupled {
using Code=std::vector<int>;
using Limits=std::array<int,9>;
struct Input {
    Paths y{};
    int panels=9, end=137, begin=3;
    Limits stop{};
};
struct Law {
    // 0..3 previous-clock digit, 4..7 current-clock digit,
    // low bit z instead of y, bit 1 minus instead of plus. 8 rank.
    int id;
    bool current()const {return id>=4&&id<=7;}
    bool use_z()const {return id%2==1;}
    int sign()const {return id&2?-1:1;}
};
inline std::array<Code,3> shapes(){
    std::array<Code,3> c;
    for(int j=0;j<30;++j){
        c[0].push_back(j); if(j<27)c[1].push_back(82*j/27); c[2].push_back(82*j/30);
    }
    return c;
}
struct Record {
    int empty;  // 0 complete, -1 capped, otherwise first bad c
    u64 visits=0;
    int peak=0;
};
constexpr int CAP=2000000;

// Invert r at each possible k and intersect the resulting k-bitsets.
// Keep a sorted, unique frontier with one 7-bit field per panel.
struct Reach {
    int n;
    Bits ok[3][82][82]; // mode, base, y
    Table inv;
    int rank[82];
    Reach(int n,const Table &b,const Code &code):n(n),inv(b){
        std::fill_n(rank,n,-1);
        for(int j=0;j<int(code.size());++j)rank[code[j]]=j;
        for(int h=0;h<3;++h)for(int base=0;base<n;++base)for(int y=0;y<n;++y){
            Bits &m=ok[h][base][y];
            m=0;
            for(int k=0;k<n;++k){
                int r=(base+n+(h==0?0:h==1?k:-k))%n;
                int z=b[r][y];
                if(rank[(z+n-k)%n]>=0)m|=bit(k);
            }
        }
    }
    static void merge(std::vector<u64> &a){
        std::sort(a.begin(),a.end());
        a.erase(std::unique(a.begin(),a.end()),a.end());
    }
    Record run(const Input &in,Law law,Timer &timer) const {
        std::vector<u64> here,advance;
        for(int r=0;r<n;++r){
            u64 key=0;
            for(int i=0;i<in.panels;++i)key|=u64(r)<<(7*i);
            here.push_back(key);
        }
        Record record{0};
        for(int c=in.begin;c<in.end;++c){
            int mode=(c==in.begin||!law.current())?0:(law.sign()>0?1:2);
            advance.clear();
            record.peak=std::max(record.peak,int(here.size()));
            record.visits+=here.size();
            int live[9],count=0;
            for(int i=0;i<in.panels;++i)if(c<in.stop[i])live[count++]=i;
            for(u64 packed:here){
                timer.step();
                Bits m=bit(n)-1;
                for(int p=0;p<count&&m;++p){
                    int i=live[p];
                    m&=ok[mode][(packed>>(7*i))&127][in.y[i][c]];
                }
                for(;m;m&=m-1){
                    int k=low(m);
                    u64 next=0;
                    for(int p=0;p<count;++p){
                        int i=live[p]; if(c+1>=in.stop[i])continue;
                        int y=in.y[i][c],r=(packed>>(7*i))&127;
                        if(mode)r=(r+n+law.sign()*k)%n;
                        int z=inv[r][y];
                        int v=law.use_z()?z:y;
                        if(law.id==8)v=rank[(z+n-k)%n];
                        else if(!law.current())v=(v+n+law.sign()*k)%n;
                        assert(v>=0&&v<n);
                        next|=u64(v)<<(7*i);
                    }
                    advance.push_back(next);
                    if(advance.size()>=2*CAP){
                        merge(advance);
                        if(advance.size()>CAP)return {-1};
                    }
                    // If the current digit turns a y-feedback row, all
                    // viable paths have exactly the same next base.
                    if(law.current()&&!law.use_z())break;
                }
                if(law.current()&&!law.use_z()&&!advance.empty())break;
            }
            if(advance.empty()){record.empty=c;break;}
            merge(advance);
            if(advance.size()>CAP)return {-1};
            here.swap(advance);
        }
        return record;
    }
};

// Physical forward table. Each (k, input rank, actual row) determines
// output y, next z and the required previous base for each sign.
// Replay by depth-first traversal over those events, not inverse lookup.
struct Replay {
    int n;
    Bits allowed[3][82][82]; // mode, y, base
    Byte letter[82][82][82]; // actual row, y, k
    Code code;
    Replay(int n,const Table &q,const Code &c):n(n),code(c){
        std::memset(allowed,0,sizeof allowed);
        std::memset(letter,255,sizeof letter);
        for(int k=0;k<n;++k)for(int j=0;j<int(c.size());++j){
            int z=(k+c[j])%n;
            for(int r=0;r<n;++r){
                int y=q[r][z];
                assert(letter[r][y][k]==255);
                letter[r][y][k]=j;
                allowed[0][y][r]|=bit(k);
                allowed[1][y][(r+n-k)%n]|=bit(k);
                allowed[2][y][(r+k)%n]|=bit(k);
            }
        }
    }
    struct Search {
        const Input &in;
        const Replay &src;
        Timer &timer;
        int law;
        Record out;
        std::unordered_set<u64> seen[137];
        bool walk(int t,const std::array<int,9> &base) {
            if(t==in.end){out.empty=0;return true;}
            out.empty=std::max(out.empty,t);
            int kind=t==in.begin?0:(law==4||law==5?1:law==6||law==7?2:0);
            u64 hash=0;
            for(int i=in.panels-1;i>=0;--i)if(t<in.stop[i])hash=hash*83+base[i];
            if(!seen[t].insert(hash).second)return false;
            timer.step();
            ++out.visits;
            out.peak=std::max(out.peak,int(seen[t].size()));
            if(out.peak>CAP){out.empty=-1;return true;}
            int n=src.n;
            Bits bits=bit(n)-1;
            for(int i=in.panels-1;i>=0&&bits;--i)if(t<in.stop[i])
                bits&=src.allowed[kind][in.y[i][t]][base[i]];
            while(bits){
                int k=low(bits);
                bits^=bit(k);
                std::array<int,9> child{};
                for(int i=0;i<in.panels;++i)if(t<in.stop[i]){
                    int y=in.y[i][t];
                    int r=base[i]+(kind==1?k:kind==2?-k:0);
                    if(r<0)r+=n;
                    if(r>=n)r-=n;
                    int j=src.letter[r][y][k];
                    assert(j<int(src.code.size()));
                    int z=(src.code[j]+k)%n;
                    switch(law){
                        case 0: child[i]=(y+k)%n;break;
                        case 1: child[i]=(z+k)%n;break;
                        case 2: child[i]=(y+n-k)%n;break;
                        case 3: child[i]=src.code[j];break;
                        case 4: case 6: child[i]=y;break;
                        case 5: case 7: child[i]=z;break;
                        case 8: child[i]=j;break;
                        default:assert(false);
                    }
                }
                if(walk(t+1,child))return true;
            }
            return false;
        }
    };
    Record run(const Input &in,Law law,Timer &timer) const {
        Search s{in,*this,timer,law.id,{in.begin},{}};
        for(int r=n-1;r>=0;--r){
            std::array<int,9> base;
            base.fill(r);
            if(s.walk(in.begin,base))break;
        }
        return s.out;
    }
};
}
