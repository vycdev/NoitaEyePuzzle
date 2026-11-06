// Exact tuple relations under common action words; packet-level GAC is necessary.
struct Relation {
 int n,k,full=0,present=0,factored=0; Bits marg[5][3]{}; vector<Bits> rows;
 Relation(int nn=0,int kk=2):n(nn),k(kk),rows(kk==2?nn:nn*nn,0){}
 int pattern(int x,int y,int z=-1) const {if(k==2)return x==y?0:1;if(x==y)return y==z?0:1;if(x==z)return 2;if(y==z)return 3;return 4;}
 void add(int x,int y,int z=-1){if(k==2)rows[x]|=Bits(1)<<y;else rows[x*n+y]|=Bits(1)<<z;}
 bool has(int x,int y,int z=-1) const{return k==2?bool(rows[x]&(Bits(1)<<y)):bool(rows[x*n+y]&(Bits(1)<<z));}
 void flags(){long long count[5]={};for(int p=0;p<5;p++)for(int j=0;j<3;j++)marg[p][j]=0;
 for(int x=0;x<n;x++)for(int y=0;y<n;y++){if(k==2){int p=pattern(x,y);if(has(x,y)){count[p]++;marg[p][0]|=Bits(1)<<x;marg[p][1]|=Bits(1)<<y;}}else{Bits zs=rows[x*n+y];while(zs){int z=first(zs);zs&=zs-1;int p=pattern(x,y,z);count[p]++;marg[p][0]|=Bits(1)<<x;marg[p][1]|=Bits(1)<<y;marg[p][2]|=Bits(1)<<z;}}}
 full=present=factored=0;for(int p=0;p<(k==2?2:5);p++){
 long long a=pop(marg[p][0]),b=pop(marg[p][1]),c=pop(marg[p][2]);long long ab=pop(marg[p][0]&marg[p][1]),ac=pop(marg[p][0]&marg[p][2]),bc=pop(marg[p][1]&marg[p][2]),abc=pop(marg[p][0]&marg[p][1]&marg[p][2]);
 long long need=k==2?(p==0?n:1LL*n*(n-1)):(p==0?n:p<4?1LL*n*(n-1):1LL*n*(n-1)*(n-2));
 long long product=k==2?(p==0?ab:a*b-ab):(p==0?abc:p==1?ab*c-abc:p==2?ac*b-abc:p==3?bc*a-abc:a*b*c-ab*c-ac*b-bc*a+2*abc);
 if(count[p])present|=1<<p;if(count[p]==need&&need)full|=1<<p;if(count[p]==product)factored|=1<<p;
 }}

 bool saturated()const{return full==present;}
 Relation advance(const Model&m)const{Relation q(n,k);for(int p=0;p<2;p++)for(int x=0;x<n;x++)for(int y=0;y<(k==2?1:n);y++){
 Bits b=rows[k==2?x:x*n+y];int xx=m.U[p][x],yy=m.U[p][y];while(b){int z=first(b);b&=b-1;if(k==2)q.add(xx,m.U[p][z]);else q.add(xx,yy,m.U[p][z]);}}
 q.flags();return q;}
};
struct Chain{int d1,d2,k,saturation=-1;shared_ptr<vector<Relation>>at;};
struct Multi{
 Model m;int T,W;vector<Chain>chains;vector<vector<Bits>>unary;map<vector<Bits>,Chain>pairMemo,tripleMemo;
 Multi(const Model&mm,int tt,int ww):m(mm),T(tt),W(ww){
 vector<Bits>path(m.n);for(int s=0;s<m.n;s++)path[s]=Bits(1)<<s;
 for(int t=0;t<T;t++){unary.push_back(path);vector<Bits>q(m.n);for(int s=0;s<m.n;s++)q[s]=path[m.U[0][s]]|path[m.U[1][s]];path=q;}
 for(int d=1;d<T;d++){
 Relation r(m.n,2);Bits suffix=0;for(int s:m.B)suffix|=unary[d-1][s];for(int a=0;a<m.A;a++){Bits b=suffix;while(b){int x=first(b);b&=b-1;r.add(m.B[a],m.U[a%2][x]);}}r.flags();auto it=pairMemo.find(r.rows);if(it!=pairMemo.end()){Chain c=it->second;c.d1=d;chains.push_back(c);}else{add_chain(d,0,2,r);pairMemo[r.rows]=chains.back();}
 }
 for(int span=2;span<W;span++)for(int d1=1;d1<span;d1++){
 // The suffix pair has d1-1 common actions before its first observation.
 // Action zero is tied to the rank of the first observed card.
 const Relation&suffix=get(chains[span-d1-1],d1-1);
 auto cached=tripleMemo.find(suffix.rows);if(cached!=tripleMemo.end()){Chain c=cached->second;c.d1=d1;c.d2=span;chains.push_back(c);continue;}
 Relation r(m.n,3);
 for(int a=0;a<m.A;a++)for(int x=0;x<m.n;x++){
 Bits ys=suffix.rows[x];while(ys){int y=first(ys);ys&=ys-1;r.add(m.B[a],m.U[a%2][x],m.U[a%2][y]);}
 }
 r.flags();add_chain(d1,span,3,r);tripleMemo[suffix.rows]=chains.back();
 }
 }
 void add_chain(int d1,int d2,int k,Relation r){Chain c{d1,d2,k,-1,make_shared<vector<Relation>>()};
 for(int s=0;s<T;s++){c.at->push_back(r);if(r.saturated()){c.saturation=s;break;}if(s+1<T)r=r.advance(m);}chains.push_back(std::move(c));}
 const Relation&get(const Chain&c,int t)const{return (*c.at)[min(t,(int)c.at->size()-1)];}

};
static bool tuple_propagate(const Multi&mc,const vector<vector<int>>&packet,vector<Bits>&names,int order,bool&changed,Result&res,long long&calls){
 for(auto&c:mc.chains){if(c.k>order)continue;int span=c.k==2?c.d1:c.d2;
 for(int b=0;b<(int)packet.size();b++)for(int t=0;t+span<(int)packet[b].size();t++){
 const Relation&r=mc.get(c,t);int g=packet[b][t],h=packet[b][t+c.d1],j=c.k==2?-1:packet[b][t+c.d2];int pat=r.pattern(g,h,j);
 if(r.full&(1<<pat))continue;calls++;
 auto die=[&](){res.tier=5;res.g=g;res.b=b;res.t=t;return false;};
 if(!(r.present&(1<<pat)))return die();
 int gs[]={g,h,j};for(int u=0;u<c.k;u++){Bits keep=names[gs[u]]&r.marg[pat][u];if(!keep)return die();if(keep!=names[gs[u]]){names[gs[u]]=keep;changed=true;}}
 if(r.factored&(1<<pat))continue;
 Bits d0=names[g],d1=names[h],d2=j<0?0:names[j],s0=0,s1=0,s2=0;
 Bits bx=d0;while(bx){int x=first(bx);bx&=bx-1;
 if(c.k==2){Bits ys=r.rows[x]&d1;ys&=g==h?(Bits(1)<<x):~(Bits(1)<<x);if(ys){s0|=Bits(1)<<x;s1|=ys;}}
 else{Bits by=d1;by&=g==h?(Bits(1)<<x):~(Bits(1)<<x);while(by){int y=first(by);by&=by-1;Bits zs=r.rows[x*r.n+y]&d2;zs&=g==j?(Bits(1)<<x):~(Bits(1)<<x);zs&=h==j?(Bits(1)<<y):~(Bits(1)<<y);if(zs){s0|=Bits(1)<<x;s1|=Bits(1)<<y;s2|=zs;}}}
 }
 if(!s0||!s1||(j>=0&&!s2))return die();
 for(auto q:vector<pair<int,Bits>>{{g,s0},{h,s1}}){Bits v=names[q.first]&q.second;if(v!=names[q.first]){changed=true;names[q.first]=v;}}
 if(j>=0){Bits v=names[j]&s2;if(v!=names[j]){changed=true;names[j]=v;}}
 }
 }
 return true;
}
