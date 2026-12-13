#include "base.hpp"
using Mask=unsigned;
using Masks=vector<Mask>;
using Groups=vector<vector<int>>;
Groups group(const V &v){
    Groups h(83),g;
    for(int i=0;i<int(v.size());i++)h[v[i]].push_back(i);
    for(auto &a:h)if(a.size()>1)g.push_back(a);
    return g;
}
Masks possible(const V &v,const vector<vector<int>> &lines){
    Masks out(v.size()),alt(v.size());
    int p=0;
    for(auto &l:lines){
        vector<int> offsets;
        int n=0;
        for(int w:l){offsets.push_back(p+n);n+=w;}
        for(int i=0;i<int(l.size());i++){
            vector<bool> dp(n+1);dp[0]=true;
            for(int j=0;j<int(l.size());j++)if(i!=j)
                for(int s=n;s>=l[j];s--)if(dp[s-l[j]])dp[s]=true;
            for(int s=0;s<=n;s++)if(dp[s])
                for(int k=0;k<l[i];k++)out[p+s+k]|=1u<<(v[offsets[i]+k]%32);
        }
        vector<int> perm(l.size());
        iota(perm.begin(),perm.end(),0);
        do{
            int j=p;
            for(int i:perm)for(int k=0;k<l[i];k++)alt[j++]|=1u<<(v[offsets[i]+k]%32);
            assert(j==p+n);
        }while(next_permutation(perm.begin(),perm.end()));
        p+=n;
    }
    assert(out==alt && p==int(out.size()));
    return out;
}
int viaLetters(const Groups &g,const Mask *a){
    int cost=0;
    for(auto &s:g){
        if(s.size()==2){cost+=!(a[s[0]]&a[s[1]]);continue;}
        int c[32]={},mx=0;
        for(int i:s)for(Mask m=a[i];m;m&=m-1)mx=max(mx,++c[__builtin_ctz(m)]);
        cost+=s.size()-mx;
    }
    return cost;
}
int viaSubsets(const Groups &g,const Mask *a){
    int cost=0;
    for(auto &s:g){
        Mask all=~0u;
        for(int j:s)all&=a[j];
        if(all)continue;
        if(s.size()>=20){
            bool one=false;
            for(int omit:s){
                Mask u=~0u;
                for(int j:s)if(j!=omit)u&=a[j];
                if(u)one=true;
            }
            assert(one);
            cost++;continue;
        }
        int mx=1;
        assert(s.size()<20);
        for(unsigned b=(1u<<s.size())-1;b;b--){
            int z=__builtin_popcount(b);
            if(z<=mx)continue;
            Mask u=~0u;
            for(unsigned t=b;t;t&=t-1)u&=a[s[__builtin_ctz(t)]];
            if(u){mx=z;if(z==int(s.size()))break;}
        }
        cost+=s.size()-mx;
    }
    return cost;
}
#ifndef ORDER_LIB
int main(){
    Book b(0),shuffled(1);
    vector<Masks> masks;
    for(int i=0;i<50;i++){
        masks.push_back(possible(b.runs[i][0],b.lengths[i]));
        auto &v=shuffled.runs[i][0];
        for(int j=0;j<int(v.size());j++)assert(masks.back()[j]>>(v[j]%32)&1);
    }
    cout<<"length starts survivors minUnsupported ties controls"<<endl;
    for(auto &x:eyes()){
        auto g=group(x);
        int k=x.size(),n=0,zeros=0,low=k,ties=0,controls=0;
        for(int r=0;r<50;r++){
            auto &a=masks[r];auto &v=shuffled.runs[r][0];
            for(int p=0;p+k<=int(a.size());p++){
                int bad=viaLetters(g,a.data()+p);
                assert(bad==viaSubsets(g,a.data()+p));
                if(!bad)zeros++;
                if(bad<low){low=bad;ties=0;}
                ties+=bad==low;
                n++;
            }
            for(int p:{0,int(a.size())-k}){
                V y(v.begin()+p,v.begin()+p+k);
                for(B &c:y)c%=32;
                // Give adjacent copies alternate signs, as in the marked alphabet.
                for(int j=1;j<k;j++)if(y[j]==y[j-1])y[j]+=32;
                assert(viaLetters(group(y),a.data()+p)==0 && viaSubsets(group(y),a.data()+p)==0);
                bool broken=false;
                for(int j=2;j<k&&!broken;j++)for(int i=0;i<j-1;i++)
                    if(!(a[p+i]&a[p+j]) && y[i]!=y[j-1] && (j+1==k || y[i]!=y[j+1])){
                        y[j]=y[i];broken=true;break;
                    }
                assert(broken && viaLetters(group(y),a.data()+p)>0 && viaSubsets(group(y),a.data()+p)>0);
                controls++;
            }
        }
        cout<<k<<" "<<n<<" "<<zeros<<" "<<low<<" "<<ties<<" "<<controls<<endl;
    }
    cout<<"seconds "<<elapsed()<<endl;
}
#endif
