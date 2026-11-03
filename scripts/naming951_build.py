from naming951_common import *
def author():
 p=ROOT/'scripts/naming951_engine.cpp';s=(ROOT/'scripts/a27_speed946_engine.cpp').read_text()
 s=s.replace('for(int m=1;m<83;m++)for(int off=0;off<83;off++){','for(int m=1;m<2;m++)for(int off=0;off<1;off++){')
 s=s.replace('static int initial936[83],previous942[1027];','static int initial936[83],previous942[1027];\nstatic int observed951[9]={};\nextern "C" void depth951_get(int*out){copy(observed951,observed951+9,out);}')
 s=s.replace('sites[t]=site;int idx=bank[site];','sites[t]=site;int idx=bank[site];')
 s=s.replace('if(idx<0)return 0;','if(idx<0)return 0;\n   observed951[b]=max(observed951[b],t+1);')
 s=s.replace('fill(stats932,stats932+10,0);fill(depths936,depths936+1028,0);','fill(observed951,observed951+9,0);fill(stats932,stats932+10,0);fill(depths936,depths936+1028,0);')
 p.write_text('// Step951: fixed generated naming inverse on input; identity-only labels; diagnostic achieved depths.\n'+s)
def build():
 author();out={}
 for stem in ['engine','independent','free']:
  p=ROOT/f'scripts/naming951_{stem}.cpp';subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/f'{stem}.dylib')],check=True);out[stem]=dict(source_sha256=sha(p),binary_sha256=sha(G/f'{stem}.dylib'))
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/naming951_null759.cpp'),str(ROOT/'scripts/naming951_detect759.cpp'),'-o',str(G/'null.dylib')],check=True)
 write(R/'BUILD.json',dict(files=out,null_binary_sha256=sha(G/'null.dylib')))
if __name__=='__main__':stage('stage1_build',build)
