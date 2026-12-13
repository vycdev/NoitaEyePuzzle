#include "base.hpp"
#include <set>
using A=array<int,32>;
using Four=array<int,4>;

void tiny(){
    // Enumerate all compositions of n as lengths of same-letter runs.
    for(int n=1;n<=10;n++)for(int cut=0;cut<(1<<(n-1));cut++){
        int d=0,l=0,best=0;
        for(int i=0;i<n;i++){
            if(!i||(cut>>(i-1)&1))l=0;
            d+=(++l%2==0);
        }
        for(int mask=0;mask<(1<<n);mask++)for(int entry=0;entry<2;entry++){
            int flag=entry,seen=0;
            for(int i=0;i<n;i++){
                if(i)flag=((cut>>(i-1)&1)||((mask>>i^mask>>(i-1))&1))?0:1-flag;
                seen|=1<<((mask>>i&1)*2+flag);
            }
            int v=__builtin_popcount(seen);
            assert(v<=min({n,4,2+d+entry}));
            if(!entry)best=max(best,v);
        }
        assert(best==min({n,4,2+d}));
    }
}

struct Data{
    vector<V> letters;
    vector<vector<int>> left,right;
    Data(Book &b){
        for(int r=0;r<50;r++){
            V &v=letters.emplace_back(b.runs[r][0]);
            for(B &x:v)x%=32;
            auto &L=left.emplace_back(),&R=right.emplace_back();
            int p=0;
            for(auto &line:b.lengths[r]){
                int k=accumulate(line.begin(),line.end(),0);
                L.insert(L.end(),k,p);
                R.insert(R.end(),k,p+k);
                p+=k;
            }
            assert(p==(int)v.size());
        }
    }
};
int cap(A &n,A &d,int bonus){
    int u=0;
    for(int i=0;i<32;i++)u+=min({n[i],4,2+d[i]+(i==bonus)});
    return u;
}
int freecap(A &n){
    int u=0;
    for(int i:n)u+=min(i,4);
    return u;
}
void update(Four &x,Four y){
    for(int i=0;i<4;i++)x[i]=max(x[i],y[i]);
}
void classTest(Data &src,int k){
    Four maxA={},maxB={};
    for(int r=0;r<50;r++){
        auto &v=src.letters[r];
        auto &L=src.left[r],&R=src.right[r];
        int n=v.size();
        vector<int> first(n),last(n);
        for(int i=0;i<n;){
            int j=i+1;while(j<n&&v[i]==v[j])j++;
            for(int a=i;a<j;a++){first[a]=i;last[a]=j;}
            i=j;
        }
        A count={},wide={},d={};
        int a=0,b=0;
        for(int j=0;j<n;j++){
            int p=j+1-k;
            count[v[j]]++;
            d[v[j]]+=(j-max(0,first[j]))%2;
            if(p<0)continue;
            while(b<R[j])wide[v[b++]]++;
            while(a<L[p])wide[v[a++]]--;
            update(maxA,{cap(count,d,-1),cap(count,d,p>first[p]?v[p]:-1),freecap(count),freecap(wide)});
            count[v[p]]--;
            d[v[p]]-=(min(j+1,last[p])-p)%2==0;
        }
        // Direct recount with explicit greedy pair consumption, no rolling state.
        for(int p=0;p+k<=n;p++){
            A c={},pairs={},all={};
            for(int j=p;j<p+k;j++)c[v[j]]++;
            for(int j=p;j<p+k-1;j++)if(v[j]==v[j+1]){pairs[v[j]]++;j++;}
            for(int j=L[p];j<R[p+k-1];j++)all[v[j]]++;
            int x=0,y=0,z=0,w=0;
            for(int i=0;i<32;i++){
                int m=min(2,c[i]);
                int f=min({2,c[i]-m,pairs[i]});
                x+=m+f;
                y+=m+f+(p && v[p-1]==i && v[p]==i && f<2 && m+f<c[i]);
                z+=c[i]>4?4:c[i];
                w+=all[i]>4?4:all[i];
            }
            update(maxB,{x,y,z,w});
        }
    }
    assert(maxA==maxB);
    for(int v:maxA)cout<<v<<" ";
}

// Deletion cost. Only repeated classes can contribute.
using Groups=vector<vector<int>>;
Groups groups(const V &x){
    Groups h(83),g;
    for(int j=0;j<(int)x.size();j++)h[x[j]].push_back(j);
    for(auto &s:h)if(s.size()>1)g.push_back(s);
    return g;
}
int cost(const Groups &g,const B *v){
    int res=0;
    for(auto &s:g){
        if(s.size()==2){res+=v[s[0]]!=v[s[1]];continue;}
        B a[32]={};int mx=0;
        for(int j:s)mx=max(mx,int(++a[v[j]]));
        res+=s.size()-mx;
    }
    return res;
}
int replay(const Groups &g,const B *v,int bound){
    int err=0;
    for(auto &s:g){
        int least=s.size();
        for(int i:s){
            int bad=0;
            for(int j:s)bad+=v[i]!=v[j];
            least=min(least,bad);
        }
        err+=least;if(err>bound)return err;
    }
    return err;
}
int diagonal(const V &x,const V &v){
    int k=x.size(),n=v.size(),best=0;
    for(int h=1-k;h<n;h++){
        int p=max(-h,0),e=min(k,n-h);
        if(e-p<=best)continue;
        int last[83]={};
        for(int j=p;j<e;j++){
            int prev=last[x[j]]-1;
            if(prev>=p && v[h+j]!=v[h+prev])p=prev+1;
            best=max(best,j-p+1);
            last[x[j]]=j+1;
        }
    }
    return best;
}
int bypairs(const V &x,const V &v){
    int k=x.size(),n=v.size(),best=0;
    for(int i=0;i+best<k;i++){
        vector<pair<int,int>> eq;
        for(int j=i+1;j<k;j++)
            for(int t=i;t<j;t++)if(x[t]==x[j])eq.emplace_back(j-i,t-i);
        for(int p=0;p+best<n;p++){
            int m=min(k-i,n-p);
            for(auto [j,t]:eq){
                if(j>=m)break;
                if(v[p+j]!=v[p+t]){m=j;break;}
            }
            best=max(best,m);
        }
    }
    return best;
}
void test(V x,V v){
    int best=0,bad=x.size();
    for(int p=0;p<int(v.size());p++){
        for(int i=0;i<int(x.size());i++)for(int j=1;i+j<=int(x.size())&&p+j<=int(v.size());j++){
            bool ok=true;
            for(int a=0;a<j;a++)for(int b=0;b<a;b++)if(x[i+a]==x[i+b]&&v[p+a]!=v[p+b])ok=false;
            if(ok)best=max(best,j);
        }
    }
    assert(diagonal(x,v)==best&&bypairs(x,v)==best);
    for(int mask=0;mask<(1<<x.size());mask++){
        bool ok=true;
        for(int i=0;i<int(x.size());i++)if(mask>>i&1)for(int j=0;j<i;j++)
            if((mask>>j&1)&&x[i]==x[j]&&v[i]!=v[j])ok=false;
        if(ok)bad=min(bad,int(x.size())-__builtin_popcount(mask));
    }
    assert(cost(groups(x),v.data())==bad && replay(groups(x),v.data(),999)==bad);
}
int main(){
    tiny();
    for(int i=0;i<4096;i++){
        V x(6),v(6);
        for(int j=0;j<6;j++){x[j]=i>>j&1;v[j]=i>>(j+6)&1;}
        test(x,v);
    }
    Book b(0);Data src(b);
    cout<<"length resetCapacity incomingUpper orderFree lineFree minIgnored ties longest"<<endl;
    for(auto &x:eyes()){
        cout<<x.size()<<" ";
        classTest(src,x.size());
        auto g=groups(x);
        int low=999,count=0,alt=0,best=0,other=0;
        V positive=x;for(B &c:positive)c%=20;
        assert(cost(g,positive.data())==0 && diagonal(x,positive)==int(x.size()) && bypairs(x,positive)==int(x.size()));
        for(auto &v:src.letters){
            for(int p=0;p+(int)x.size()<=int(v.size());p++){
                int err=cost(g,v.data()+p);
                if(err<low){low=err;count=0;}
                count+=err==low;
            }
            best=max(best,diagonal(x,v));
            other=max(other,bypairs(x,v));
        }
        for(auto &v:src.letters)for(int p=0;p+(int)x.size()<=int(v.size());p++){
            int err=replay(g,v.data()+p,low);
            assert(err>=low);alt+=err==low;
        }
        assert(count==alt && best==other);
        cout<<low<<" "<<count<<" "<<best<<endl;
    }
    cout<<"seconds "<<elapsed()<<endl;
}
