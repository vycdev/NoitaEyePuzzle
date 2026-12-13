// Simultaneous support for 3 windows. No translation or reading is selected.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using U=unsigned __int128;
using Order=array<int,5>;
#ifdef PAIRED
constexpr int phases=25;
#else
constexpr int phases=5;
#endif
int bin(int i,int t,bool before){
    if(phases==25)return (t%5)*5+i%5;
    return (before?i:t)%5;
}
using Window=array<U,phases>;
using Packet=vector<vector<int>>;
using Bank=vector<vector<Window>>;
const U all=(U(1)<<83)-1;
constexpr Order sprite{0,3,1,4,2};
int alphabet[41];
bool allowed[83];
U mask[83];

void init(int width){
    fill(allowed,allowed+83,false);
    U bits=0;
    for(int k=0;k<width;k++){
        int i=alphabet[k];
        bits|=U(1)<<((83-i)%83);
        allowed[i]=true;
    }
    for(int x=0;x<83;x++)mask[x]=((bits<<x)|(bits>>(83-x)))&all;
}

vector<int> piles(const vector<int> &r,int d,const Order &o){
    if(d==0)return r;
    vector<int> out;
    array<vector<int>,5> bins;
    for(int i=0;i<int(r.size());i++)bins[i%5].push_back(r[i]);
    for(int j:o){
        auto next=piles(bins[j],d-1,o);
        out.insert(out.end(),next.begin(),next.end());
    }
    return out;
}

vector<int> path(int n,int depth,bool inv,Order o,bool audit){
    vector<int> route(n),other(n);
    iota(route.begin(),route.end(),0);
    if(audit)route=piles(route,depth,o);
    else{
        int ranks[5];
        for(int i=0;i<5;i++)ranks[o[i]]=i;
        auto code=[&](int i){
            int k=0;
            for(int j=0;j<depth;j++,i/=5)k=5*k+ranks[i%5];
            return k;
        };
        stable_sort(route.begin(),route.end(),[&](int i,int j){return code(i)<code(j);});
    }
    if(inv)return route;
    for(int j=0;j<n;j++)other[route[j]]=j;
    return other;
}

Bank windows(const Packet &x,const Order &o,int d,bool inv,bool before,int len,
             int width,bool audit){
    Bank result;
    for(auto &r:x){
        auto index=path(r.size(),d,inv,o,audit);
        vector<Window> bank;
        for(int start=0;start+len<=int(r.size());start++){
            Window m;
            m.fill(all);
            bool ok=true;
            if(!audit){
                for(int i=start;i<start+len;i++){
                    int t=index[i];
                    U &u=m[bin(i,t,before)];
                    u&=mask[r[t]];
                    if(!u){ok=false;break;}
                }
            }else{
                // Independent scalar anchor test. Store the opposite shift direction.
                int values[phases][135],count[phases]={};
                for(int i=start;i<start+len;i++){
                    int t=index[i],h=bin(i,t,before);
                    values[h][count[h]++]=r[t];
                }
                for(int h=0;h<phases;h++){
                    if(!count[h])continue;
                    U acc=0;
                    for(int j=0;j<width;j++){
                        int delta=(alphabet[j]+83-values[h][0])%83;
                        int k=1;
                        while(k<count[h] && allowed[(values[h][k]+delta)%83])k++;
                        if(k==count[h])acc|=U(1)<<delta;
                    }
                    if(!acc){ok=false;break;}
                    m[h]=acc;
                }
            }
            if(ok)bank.push_back(m);
        }
        if(!bank.empty())result.push_back(std::move(bank));
    }
    return result;
}

long long count3(const Bank &b,bool early){
    long long total=0;
    for(int i=0;i<int(b.size());i++)for(int j=i+1;j+1<int(b.size());j++)
        for(auto &x:b[i])for(auto &y:b[j]){
            Window z;
            int k=0;
            for(;k<phases;k++)if(!(z[k]=x[k]&y[k]))break;
            if(k!=phases)continue;
            for(int a=j+1;a<int(b.size());a++)for(auto &w:b[a]){
                int h=0;
                for(;h<phases;h++)if(!(z[h]&w[h]))break;
                if(h==phases){if(early)return 1;total++;}
            }
        }
    return total;
}

long long reverseCount(const Bank &b){
    long long total=0;
    for(int i=int(b.size())-1;i>=2;i--)for(int j=i-1;j>=1;j--)
        for(auto &u:b[i])for(auto &v:b[j]){
            if(phases==25){
                bool ok=true;
                for(int h=24;h>=5;h--)if(!(u[h]&v[h])){ok=false;break;}
                if(!ok)continue;
            }
            if(!(u[4]&v[4])||!(u[3]&v[3])||!(u[2]&v[2])||!(u[1]&v[1])||!(u[0]&v[0]))continue;
            for(int k=0;k<j;k++)for(auto &w:b[k]){
                int h=phases-1;
                for(;h>=0;h--)if(!(u[h]&v[h]&w[h]))break;
                total+=h<0;
            }
        }
    return total;
}

Packet readpacket(){
    int n;cin>>n;
    assert(cin && (n==3||n==9));
    Packet x(n);
    for(auto &r:x){
        int size;cin>>size;
        assert(cin && size>=25 && size<=135);
        r.resize(size);
        for(int &v:r){cin>>v;assert(cin && v>=0 && v<83);}
    }
    return x;
}

long long verify(const Packet &x,const Order &o,int d,bool inv,bool before,int n,int w){
    auto first=windows(x,o,d,inv,before,n,w,false);
    auto second=windows(x,o,d,inv,before,n,w,true);
    assert(first.size()==second.size());
    for(int j=0;j<int(first.size());j++){
        assert(first[j].size()==second[j].size());
        for(int i=0;i<int(first[j].size());i++)for(int h=0;h<phases;h++){
            U v=first[j][i][h],u=second[j][i][h];
            while(v){
                int bit=(uint64_t)v?__builtin_ctzll(v):64+__builtin_ctzll(v>>64);
                u^=U(1)<<((83-bit)%83);
                v&=v-1;
            }
            assert(u==0);
        }
    }
    auto count=count3(first,false);
    assert(count==reverseCount(second));
    return count;
}

#ifndef PAIRED
int main(){
    for(int &v:alphabet)cin>>v;
    init(41);
    for(int lang=0;lang<2;lang++)for(int d=1;d<=4;d++)for(int inv=0;inv<2;inv++)
        for(int before=0;before<2;before++)
            assert(verify(readpacket(),sprite,d,inv,before,25,41)==1);
    auto packet=readpacket();
    for(int width:{30,41}){
        init(width);
        for(int size:{1,120}){
            vector<Order> orders;
            if(size==1)orders.push_back(sprite);
            else{
                Order o{0,1,2,3,4};
                do{orders.push_back(o);}while(next_permutation(o.begin(),o.end()));
            }
            int peak=9;
            for(auto &o:orders)for(int d=1;d<=4;d++)for(int inv=0;inv<2;inv++)
                for(int before=0;before<2;before++)
                    while(count3(windows(packet,o,d,inv,before,peak+1,width,false),true))peak++;
            cout<<width<<" "<<size<<" "<<peak;
            for(auto &o:orders)for(int d=1;d<=4;d++)for(int inv=0;inv<2;inv++)
                for(int before=0;before<2;before++){
                    cout<<" "<<verify(packet,o,d,inv,before,peak,width);
                    assert(verify(packet,o,d,inv,before,peak+1,width)==0);
                }
            cout<<endl;
        }
    }
}

#else
int main(){
    for(int &v:alphabet)cin>>v;
    for(int width:{30,41}){
        init(width);
        for(int lang=0;lang<2;lang++)for(int d=1;d<=3;d++)for(int inv=0;inv<2;inv++)
            assert(verify(readpacket(),sprite,d,inv,false,25,width)==1);
    }
    auto x=readpacket();
    for(int width:{30,41}){
        init(width);
        for(int d=1;d<=3;d++)for(int inv=0;inv<2;inv++){
            auto at25=verify(x,sprite,d,inv,false,25,width);
            int lo=at25?25:0,hi=at25?119:25;
            while(hi-lo>1){
                int mid=(hi+lo)/2;
                if(count3(windows(x,sprite,d,inv,false,mid,width,false),true))lo=mid;
                else hi=mid;
            }
            auto atpeak=lo==25?at25:verify(x,sprite,d,inv,false,lo,width);
            assert(atpeak>0);
            if(hi!=25)assert(verify(x,sprite,d,inv,false,hi,width)==0);
            cout<<width<<" "<<d<<" "<<inv<<" "<<lo<<" "<<atpeak<<" "<<at25<<endl;
        }
    }
}
#endif
