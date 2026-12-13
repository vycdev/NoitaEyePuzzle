#define W610_DISTANCE_LIBRARY
#include "distance.cpp"
struct Read{
    Sets m;V l,r;
    void append(const vector<string>& line,bool join,bool order,istream& ref){
        int first=m.size();
        for(auto &token:line){
            V cuts={0};string w;
            for(char c:token){
                if(c=='_')cuts.push_back(w.size());
                else w+=c;
            }
            cuts.push_back(w.size());
            for(int j=0;j<int(w.size());++j){
                int k=upper_bound(cuts.begin(),cuts.end(),j)-cuts.begin()-1;
                int a=join?0:k,b=join?int(cuts.size())-1:k+1;
                l.push_back(j-cuts[a]);r.push_back(cuts[b]-1-j);
                Mask mask=1u<<(w[j]-65);
                for(int u=a;u<=k;++u)for(int v=k+1;v<=b;++v)
                    mask|=1u<<(w[cuts[u]+cuts[v]-j-1]-65);
                m.push_back(mask);
            }
        }
        int last=int(m.size())-1;
        if(order)for(int i=first,j=last;i<=j;++i,--j){
            m[j]=m[i]=m[i]|m[j];
            l[i]=r[j]=max(l[i],r[j]);
            r[i]=l[j]=max(r[i],l[j]);
        }
        for(int i=first;i<=last;++i){
            Mask check;ref.read(reinterpret_cast<char*>(&check),4);
            int a=ref.get(),b=ref.get();
            assert(ref&&check==m[i]&&a==l[i]&&b==r[i]);
        }
    }
};
// Omitting a position is equivalent to making its set universal. Independent
// replay removes those positions from each frequency table instead.
int direct(const Mask* s,const Groups& g,int low,int high){
    int total=0;
    for(auto &a:g){
        int cnt[32]={},top=0;
        for(int i:a)if(low<=i&&i<high){
            ++total;
            for(Mask set=s[i];set;set&=set-1)
                top=max(top,++cnt[__builtin_ctz(set)]);
        }
        total-=top;
    }
    return total;
}
int main(){
    auto start=chrono::steady_clock::now();
    ifstream packets(root+"packets"),books(root+"tokens"),ref(root+"bounds",ios::binary);
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    ofstream out("results/work/W610/boundary.tsv");
    out<<"limited\tlang\tjoin\torder\tcrop\tpanel\twindows\tmin\tties\truno\tstart\n";
    for(int lim=0;lim<2;++lim)for(int h=0;h<2;++h){
        Record rec[4][2][9];
        for(int r=1;r<=50;++r){
            Book b=readrun(books);
            Read v[4];
            for(auto &line:b)for(int d=0;d<4;++d)v[d].append(line,d/2,d%2,ref);
            for(int d=0;d<4;++d){
                auto &x=v[d];
                for(int p=0;p<9;++p){
                    auto &y=queries[p].y;
                    auto g=groups(y);int n=y.size();
                    Sets scratch(n);
                    for(int a=0;a+n<=int(x.m.size());++a){
                        auto s=&x.m[a];
                        int val=required(s,g);
                        assert(val==frequency(s,g));
                        rec[d][0][p].add(val,r,a);
                        int left=1+x.r[a],right=n-1-x.l[a+n-1];
                        assert(left<=right);
                        fill_n(scratch.begin(),left,~Mask(0));
                        copy(s+left,s+right,scratch.begin()+left);
                        fill(scratch.begin()+right,scratch.end(),~Mask(0));
                        val=required(scratch.data(),g);
                        assert(val==direct(s,g,left,right));
                        rec[d][1][p].add(val,r,a);
                    }
                }
            }
        }
        for(int d=0;d<4;++d)for(int c=0;c<2;++c)for(int p=0;p<9;++p){
            auto u=rec[d][c][p];
            out<<lim<<'\t'<<h<<'\t'<<d/2<<'\t'<<d%2<<'\t'<<c<<'\t'<<p<<'\t'<<u.n<<'\t'<<u.best<<'\t'<<u.hits<<'\t'<<u.r<<'\t'<<u.a<<'\n';
        }
        out.flush();
        cerr<<"boundary "<<lim<<" "<<h<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
    }
    assert(ref.peek()==EOF);
}
