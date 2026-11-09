// Exact row-support projection for the even transposition-distance-two ball.
// No list of complete actions: bitset triangles and disjoint reciprocal edges.
static bool tc2_support(const std::vector<B>& in,std::vector<B>& out,int n,uint64_t& calls){
 calls++;B full=bit(n)-1,required=0,forced=full;bool found=false;
 out.assign(n,0);std::vector<B> rev(n,0),adj(n,0);std::vector<int> degree(n,0);
 for(int p=0;p<n;p++){if(!in[p])return false;if(!(in[p]&bit(p)))required|=bit(p);B z=in[p]&~bit(p);while(z){int q=first(z);z&=z-1;rev[q]|=bit(p);}}
 if(pop(required)>4)return false;
 if(!required){found=true;forced=0;}
 // Each directed edge is supported by a 3-cycle iff its two other edges meet.
 for(int p=0;p<n;p++){B z=in[p]&~bit(p);while(z){int q=first(z);z&=z-1;B rem=required&~(bit(p)|bit(q));if(pop(rem)>1)continue;
   B third=in[q]&rev[p]&~(bit(p)|bit(q));if(rem)third&=rem;if(!third)continue;
   found=true;out[p]|=bit(q);forced&=bit(p)|bit(q)|(pop(third)==1?third:0);
 }}
 int edges=0;for(int p=0;p<n;p++){adj[p]=in[p]&rev[p]&~bit(p);degree[p]=pop(adj[p]);edges+=degree[p];}edges/=2;
 // Reciprocal edge pq can be one of two swaps iff a disjoint partner covers
 // the remaining required vertices. Degree counts avoid enumerating partners.
 for(int p=0;p<n;p++){B z=adj[p]&~(bit(p+1)-1);while(z){int q=first(z);z&=z-1;B used=bit(p)|bit(q),rem=required&~used,partner_forced=0;bool good=false;
   if(pop(rem)>2)continue;
   if(pop(rem)==2){int u=first(rem),v=first(rem&~bit(u));good=bool(adj[u]&bit(v));partner_forced=rem;}
   else if(pop(rem)==1){int u=first(rem);B options=adj[u]&~used;good=bool(options);partner_forced=rem|(pop(options)==1?options:0);}
   else{
     int total=edges-degree[p]-degree[q]+1;
     if(total>0){int u=-1,v=-1;for(int k=0;k<n;k++)if(!(used&bit(k))&&(adj[k]&~used)){u=k;v=first(adj[k]&~used);break;}
       if(u>=0){good=true;for(int k:{u,v})if(pop(adj[k]&~used)==total)partner_forced|=bit(k);}
     }
   }
   if(good){found=true;out[p]|=bit(q);out[q]|=bit(p);forced&=used|partner_forced;}
 }}
 if(!found)return false;
 for(int p=0;p<n;p++){if(!(forced&bit(p)))out[p]|=bit(p);out[p]&=in[p];if(!out[p])return false;}
 return true;
}
