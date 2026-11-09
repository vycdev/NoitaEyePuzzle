"""Exact alternating-cycle Hall filtering for TC glyph charts; separate binary."""
from tk1234_common import *
def build():
    assert (R/'STAGE2_1234.json').exists(),'Do not compile a helper alongside the automatic frozen ladder.'
    clock('hall_filter_build',True);s=(ROOT/'scripts/tk1234_native.cpp').read_text();assert sha(s.encode())==read(R/'BUILD1234.json')['source']['sha256']
    old='for(int p=0;p<n;p++){B seen=0;if(!augment(p,seen))return false;}}'
    new='''for(int p=0;p<n;p++){B seen=0;if(!augment(p,seen))return false;}
   if(req.value("regin",true)){
    std::vector<B> edges(n,0);for(int p=0;p<n;p++){B opts=d[p];while(opts){int v=first(opts);opts&=opts-1;edges[p]|=bit(owner[v]);}}
    VI number(n,-1),low(n),component(n,-1),stack;std::vector<bool> on(n,false);int serial=0,components=0;
    std::function<void(int)> visit=[&](int p){number[p]=low[p]=serial++;stack.push_back(p);on[p]=true;B opts=edges[p];while(opts){int q=first(opts);opts&=opts-1;if(number[q]<0){visit(q);low[p]=std::min(low[p],low[q]);}else if(on[q])low[p]=std::min(low[p],number[q]);}if(low[p]==number[p]){for(;;){int q=stack.back();stack.pop_back();on[q]=false;component[q]=components;if(q==p)break;}components++;}};
    for(int p=0;p<n;p++)if(number[p]<0)visit(p);
    for(int p=0;p<n;p++){B keep=0,opts=d[p];while(opts){int v=first(opts);opts&=opts-1;if(owner[v]==p||component[p]==component[owner[v]])keep|=bit(v);}if(!put(d[p],keep,change))return false;}
   }
  }'''
    assert s.count(old)==1;s=s.replace(old,new)
    old='if(!alldiff(deck.data()+id*n,change,false))return false;'
    new='if(!alldiff(deck.data()+id*n,change,req.value("state_matching",true)&&(id%std::max(1,req.value("state_matching_stride",1))==0)))return false;'
    assert old in s;s=s.replace(old,new);p=ROOT/'scripts/tk1234_nativehall.cpp';p.write_text(s)
    cmd=['clang++','-std=c++17','-O3','-DNDEBUG','-I',str(G/'include'),'-I',str(ROOT/'scripts'),str(p),'-o',str(G/'nativehall')];tick=time.monotonic();subprocess.run(cmd,check=True,timeout=90)
    dump('BUILD_HALL1234',dict(utc=utc(),seconds=time.monotonic()-tick,command=cmd,source=pin(p),binary=pin(G/'nativehall'),base=pin(ROOT/'scripts/tk1234_native.cpp'),rule='Necessary bijective glyph charts: perfect matching followed by strongly connected alternating cycles retains exactly supported row-value edges. The original frozen native binary is untouched.'))
if __name__=='__main__':build()
