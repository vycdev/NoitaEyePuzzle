"""Fork the pinned TC2 card-path decoder into owned baseline/joint files."""
from rj1224_common import *
import urllib.request
def replace(s,old,new):
    assert s.count(old)==1,(old[:100],s.count(old));return s.replace(old,new)
def main():
    clock('stage2_build');disk('stage2_build')
    s=(ROOT/'scripts/tp1168_native.cpp').read_text()
    s=replace(s,'struct Change{B*ptr;B old;};','struct Change{B*ptr;B old;};\nstruct Link{int u,v;std::array<B,83> f,r;};')
    s=replace(s,'VV ct,body;VI readers;','VV ct,body;VI readers;std::vector<std::pair<int,int>> copies;std::vector<Link> links;')
    anchor='  deck.assign(nd.size()*n,full);'
    intro='''  for(auto c:req.value("copies",J::array()))for(int t=0;t<c[4].get<int>();t++)copies.push_back({body[c[0].get<int>()][c[1].get<int>()+t],body[c[2].get<int>()][c[3].get<int>()+t]});
'''
    s=replace(s,anchor,intro+anchor)
    anchor='   if(!alldiff(q.data(),change,true))return false;'
    s=replace(s,anchor,'''   for(auto [u,v]:copies){B z=x[u]&x[v];if(!put(x[u],z,change)||!put(x[v],z,change))return false;}
'''+anchor)
    # The baseline retains the old origin-card representation and search.
    # Only literal source equalities are added to give both arms the same prior.
    base=s
    joint=replace(s,'for(int p=0;p<n;p++)deck[p]=bit(p);','/* glyph-valued initial deck; channel its inverse to q below */')
    anchor='  besth.assign(ct.size(),0);return true;'
    joint=replace(joint,anchor,'''  for(auto z:req.value("transport_links",J::array())){
   int bu=z["source"][0],tu=z["source"][1],bv=z["target"][0],tv=z["target"][1];Link l;l.u=nd[body[bu][tu]].parent;l.v=nd[body[bv][tv]].parent;
   B dom=0,ran=0;std::vector<std::pair<int,int>> pairs;
   for(auto it=z["map"].begin();it!=z["map"].end();++it){int g=std::stoi(it.key()),h=it.value();dom|=bit(g);ran|=bit(h);pairs.push_back({g,h});}
   for(int g=0;g<n;g++){l.f[g]=full^ran;l.r[g]=full^dom;}
   for(auto [g,h]:pairs){l.f[g]=bit(h);l.r[h]=bit(g);}links.push_back(l);
  }
'''+anchor)
    anchor='   // Every output ties its glyph origin to one reader card and prunes the cell letter.'
    a=joint.index(anchor);b=joint.index('   // A candidate endpoint',a)
    joint=joint[:a]+'''   // The reset glyph deck and q are inverse permutations.
   for(int p=0;p<n;p++)for(int g=0;g<n;g++){
    if(!(deck[p]&bit(g))){if(!put(q[g],full^bit(p),change))return false;}
    if(!(q[g]&bit(p))){if(!put(deck[p],full^bit(g),change))return false;}
   }
   for(size_t id=1;id<nd.size();id++){
    B*before=deck.data()+nd[id].parent*n;B newx=0,xs=x[id];int y=nd[id].y;
    while(xs){int j=first(xs);xs&=xs-1;if(before[readers[j]]&bit(y))newx|=bit(j);}
    if(!put(x[id],newx,change))return false;
    if(pop(x[id])==1&&!put(before[readers[first(x[id])]],bit(y),change))return false;
   }
   // Fixed copied-word transports, including direct same-body segment maps.
   // D_target = M o D_source is the exact partial conjugacy channel; the
   // intervening physical transitions multiply to the segment word product.
   for(const auto&l:links)for(int p=0;p<n;p++){
    B&u=deck[l.u*n+p];B&v=deck[l.v*n+p];B opts=u,forward=0;
    while(opts){int g=first(opts);opts&=opts-1;forward|=l.f[g];if(forward==full)break;}
    if(!put(v,forward,change))return false;
    opts=v;B back=0;while(opts){int h=first(opts);opts&=opts-1;back|=l.r[h];if(back==full)break;}
    if(!put(u,back,change))return false;
   }
'''+joint[b:]
    a=joint.index(' void horizons(){');b=joint.index(' bool emit(){',a)
    joint=joint[:a]+' void horizons(){} // No partial-text selections; complete leaves only.\n'+joint[b:]
    old='VI d(n);std::iota(d.begin(),d.end(),0);VI row;for(size_t t=0;t<ct[b].size();t++){int card=naming[ct[b][t]],pos=std::find(d.begin(),d.end(),card)-d.begin();'
    new='VI d(n);for(int y=0;y<n;y++)d[naming[y]]=y;VI row;for(size_t t=0;t<ct[b].size();t++){int card=ct[b][t],pos=std::find(d.begin(),d.end(),card)-d.begin();'
    joint=replace(joint,old,new)
    build=[]
    for name,code in [('baseline',base),('joint',joint)]:
        path=ROOT/f'scripts/rj1224_{name}.cpp';path.write_text('// Owned RELABELJOIN fork; source: pinned tp1168_native.cpp.\n'+code)
        binary=G/name;cmd=['clang++','-std=c++17','-O3','-DNDEBUG','-I',str(ROOT/'scripts/vendor'),str(path),'-o',str(binary)]
        inc=G/'include';inc.mkdir(exist_ok=True);header=inc/'json.hpp'
        if not header.exists():header.write_bytes(urllib.request.urlopen('https://raw.githubusercontent.com/nlohmann/json/v3.11.3/single_include/nlohmann/json.hpp',timeout=25).read())
        assert sha(header.read_bytes())=='9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6'
        cmd[5]=str(inc)
        rec=run(cmd,'build_'+name,120);assert rec['code']==0,rec
        build.append(dict(name=name,source=pin(path),binary=pin(binary),command=cmd,result=rec))
    dump('BUILD1224',dict(utc=utc(),rows=build,baseline='1168 exact native with literal source equality propagation added; old origin representation',joint='Same TC2 legal keys/source prior, glyph-valued states plus copied-word and same-body segment transports; no naming/crib supplies',fairness='Representation and propagation both change; pilot speed differences cannot be attributed to one cut in isolation.'))
if __name__=='__main__':main()
