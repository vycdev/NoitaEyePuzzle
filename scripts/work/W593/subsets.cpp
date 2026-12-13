// Also works for the irregular selectors in the coverage test.
#include "kernel.cpp"
#include <numeric>

// A_i + s x^min (x^d_i - 1) = 0. If the determinant gcd is h,
// singular nonzero roots are shared with e=x^gcd(d_i)-1.
// On the singular part require all A_i zero. Else rank suffices.
static bool exists_check(P h, int gap, const vector<P>& a){
    if(h.empty())return true; // infinite choices when some gap is nonzero
    remove_root(h,0);
    if(h.size()<2)return false;
    if(gap==0)return true; // h was gcd of original differences
    P e(gap+1);e[0]=82;e[gap]=1;
    if(gap==1){
        remove_root(h,1);
        if(h.size()>1)return true;
        for(auto& t:a)if(val(t,1))return false;
        return true;
    }
    auto b=gcdpoly(h,e);
    if(b.size()<2)return true;
    auto c=b;
    for(auto& t:a)c=gcdpoly(c,t);
    if(c.size()>1)return true;
    while(b.size()>1){
        P q(h.size()-b.size()+1);
        for(int i=(int)q.size()-1;i>=0;i--){
            q[i]=h.back();
            for(size_t j=0;j<b.size();j++)h[i+j]=(h[i+j]+(83-q[i])*b[j])%83;
            assert(!h.back());h.pop_back();
        }
        trim(h);assert(h.empty());h.swap(q);
        if(h.size()==1)return false;
        b=gcdpoly(h,e);
    }
    return true;
}

static int solve(vector<P> r,bool alt){
    sort(r.begin(),r.end(),[](auto& x,auto& y){return x.size()<y.size();});
    int n=r.size()-1, gap=0, pivot=-1;
    vector<int>d(n);
    vector<P>a(n);
    for(int i=0;i<n;i++){
        d[i]=r[i+1].size()-r[0].size();
        gap=gcd(gap,d[i]);
        if(d[i])pivot=i;
        a[i]=r[i+1];add(a[i],r[0],0,-1);
    }
    bool line=true;
    for(int i=0;i<n;i++){
        if(gap) line &= (val(a[i],1)*d[pivot]-val(a[pivot],1)*d[i])%83==0;
        else line &= val(a[i],1)==0;
    }
    P h;
    if(!gap){
        for(auto& t:a)h=gcdpoly(h,t);
    }else if(!alt){
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
            P t;
            add(t,a[i],d[j],1);add(t,a[i],0,-1);
            add(t,a[j],d[i],-1);add(t,a[j],0,1);
            h=gcdpoly(h,t);
        }
    }else{
        // Reversed records. Cancel x^gap-1 in advance by geometric sums.
        // Generate minors in the opposite order, reduce descending by pseudo-division.
        for(int j=n-1;j>=0;j--)for(int i=j-1;i>=0;i--){
            P t;
            for(int k=0;k<d[j];k+=gap)add(t,a[i],k,1);
            for(int k=0;k<d[i];k+=gap)add(t,a[j],k,-1);
            reverse(t.begin(),t.end());
            h=reduce_desc(h,t);
        }
        reverse(h.begin(),h.end());
        // At cancelled singular roots the raw equations still need all A_i zero.
        P singular(gap+1);singular[gap]=1;singular[0]=82;
        for(auto& t:a)singular=gcdpoly(singular,t);
        if(singular.size()>1)return 3;
    }
    return exists_check(h,gap,a)?3:(line?2:0);
}
extern "C" int subset(const unsigned char* input, const int* lengths, int count,int alt){
    vector<P> r;
    for(int i=0;i<count;i++){
        r.emplace_back(input,input+lengths[i]);
        if(!alt)reverse(r.back().begin(),r.back().end());
        input+=lengths[i];
    }
    return solve(r,alt);
}
