// Count only the intersection, this time from 9/6 physical partitions.
// The first nine physical sites by length contain three 9s. One of those
// becomes HOURGLASS, which moves to the sum-sorted suffix.
#define INTERSECTION
#include "rank_replay.cpp"
#undef INTERSECTION

using Bits=unsigned __int128;
using Placement=array<int,15>;
Cells length_bad[9][15][15][16];
struct WindowSet {Bits b[9];};
int threshold;
constexpr int sortedSum[15]={39,59,89,94,104,108,108,110,114,120,144,177,181,184,184};
constexpr int sumAdd[15]={5,7,9,9,10,10,10,10,11,9,11,15,15,16,16};
constexpr int sortedLength[15]={5,7,9,9,9,10,10,10,10,11,11,15,15,16,16};

template<int first,int last,bool sum>
WindowSet windows(const Placement& cols,int occupied){
    WindowSet out{};
    for(int p=0;p<9;++p){
        int count=__builtin_popcount(occupied&((1<<(n[p]%15))-1));
        U a=0,b=0,c=0;
        for(int t=first;t<last;++t){
            int j=cols[t];
            auto z=sum?bad[p][j][t][count]:length_bad[p][j][t][count];
            a|=z.low;b|=z.mid;c|=z.high;
            count+=(j<n[p]%15);
        }
        for(int step:{1,2,4,threshold-8}){
            a|=a>>step | b<<(64-step);
            b|=b>>step | c<<(64-step);
            c|=c>>step;
        }
        out.b[p]=Bits(~a&valid[p][0])|(Bits(~b&valid[p][1])<<64);
    }
    return out;
}

using IndexRow=array<U,6>;
struct Index {
    IndexRow events[1152]{};
    void add(const WindowSet& box,int number){
        for(int p=0;p<9;++p)for(Bits b=box.b[p];b;b&=b-1){
            auto j=U(b)?__builtin_ctzll(U(b)):64+__builtin_ctzll(U(b>>64));
            events[p*128+j][number/64]|=U(1)<<(number%64);
        }
    }
    IndexRow match(const WindowSet& box)const{
        IndexRow result{};
        for(int p=0;p<9;++p){
            for(Bits b=box.b[p];b;b&=b-1){
                auto j=U(b)?__builtin_ctzll(U(b)):64+__builtin_ctzll(U(b>>64));
                auto& row=events[p*128+j];
                for(int t=0;t<6;++t)result[t]|=row[t];
            }
        }
        return result;
    }
};
U accepted=0,eligible=0,universe=0;
const int full=32767;

void partition(int left){
    // For each length suffix, exchange the two 11s and the two 15s.
    // Repeated wands stay in physical order.
    int sites[15],back[6],i=0,j=0;
    for(int c=0;c<15;++c)if(left&(1<<c))sites[i++]=c;else back[j++]=c;
    Index lengthsIndex{},sumIndex[9]{};
    array<int,6> tail={11,11,15,15,16,16};
    int number=0;
    do{
        Placement y{};
        int next[17]={};next[11]=9;next[15]=11;next[16]=13;
        for(int z=0;z<6;++z)y[next[tail[z]]++]=back[z];
        auto ls=windows<9,15,false>(y,left);
        for(int option=0;option<4;++option){
            lengthsIndex.add(ls,number);
            Placement z=y;
            z[8]=y[9+(option&1)];z[10]=y[10-(option&1)];
            if(option&2)swap(z[11],z[12]);
            for(int h=0;h<9;++h){
                z[9]=sites[h];
                sumIndex[h].add(windows<8,15,true>(z,left^(1<<sites[h])),number);
            }
            ++number;
        }
    }while(next_permutation(tail.begin(),tail.end()));
    assert(number==360);
    // Canonical length prefix in physical order. First two ranks are unique.
    array<int,9> prefix={5,7,9,9,9,10,10,10,10};
    do{
        Placement x{};
        int next[11]={};next[7]=1;next[9]=2;next[10]=5;
        int hours[3],pos=0;
        for(int col=0;col<9;++col){
            int k=prefix[col];
            x[next[k]++]=sites[col];
            if(k==9)hours[pos++]=col;
        }
        universe+=360*72;
        IndexRow allow=lengthsIndex.match(windows<0,9,false>(x,0));
        int size=0;
        for(auto v:allow)size+=__builtin_popcountll(v);
        if(!size)continue;
        eligible+=size*72;
        for(int h:hours){
            // Distinguish the remaining 9s, then choose CORALCHEST and
            // MEDITATION, leaving the two FRIENDSHIP columns in site order.
            Placement z=x;
            int c=2;
            for(int u:hours)if(u!=h)z[c++]=sites[u];
            for(int rev=0;rev<2;++rev){
                for(int coral=5;coral<=8;++coral)for(int meditation=5;meditation<=8;++meditation){
                    if(coral==meditation)continue;
                    z[4]=x[coral];z[7]=x[meditation];
                    int f=5;
                    for(int t=5;t<=8;++t)if(t!=coral && t!=meditation)z[f++]=x[t];
                    auto good=sumIndex[h].match(windows<0,8,true>(z,0));
                    for(int a=0;a<6;++a)accepted+=__builtin_popcountll(allow[a]&good[a]);
                }
                swap(z[2],z[3]);
            }
        }
    }while(next_permutation(prefix.begin(),prefix.end()));
}

int main(){
    cin>>threshold;
    for(int p=0;p<9;++p){
        cin>>n[p];
        for(int j=0;j<n[p];++j)cin>>w[p][j];
    }
    for(int i=0;i<15;++i)values[i]=lengths[i]=sortedLength[i];
    setup(threshold);
    for(int p=0;p<9;++p)for(int i=0;i<15;++i)for(int j=0;j<15;++j)for(int y=0;y<16;++y)
        length_bad[p][i][j][y]=bad[p][i][j][y];
    for(int i=0;i<15;++i){values[i]=sortedSum[i];lengths[i]=sumAdd[i];}
    setup(threshold);
    int parts=0;
    for(int mask=0;mask<=full;++mask)if(__builtin_popcount(mask)==9){
        partition(mask);
        if(++parts%250==0)cerr<<"cross-check "<<threshold<<" "<<parts<<endl;
    }
    assert(universe==326918592000ULL);
    cout<<universe<<" "<<eligible<<" "<<accepted<<endl;
}
