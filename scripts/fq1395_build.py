"""Generate the capacity-only FREQ83 copy of the committed 1378 decoder."""
import difflib
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BULK = ROOT / 'generated/fq1395'
RECEIPTS = ROOT / 'results/freq83_1395_20261118'
FROZEN = ROOT / 'scripts/el1378_decode.cpp'
if tag := os.environ.get('FQ1395_REPLAY'):
    assert tag.isalnum()
    BULK = BULK / 'replays' / tag
    RECEIPTS = BULK / 'receipts'


def resized(source):
    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    replace('#include <sstream>', '#include <sstream>\n#include <type_traits>')
    replace('''using Mask=uint32_t;
static int pc(Mask m){return __builtin_popcount(m);}
static int bit(Mask m){return __builtin_ctz(m);}''', '''// Four sorted seven-bit sites plus an orientation. Row order and values
// are identical to the dense vectors. The dense 83-card catalogue would
// require over 50 GB; this keeps the original row iteration within memory.
struct PackedRow {
 uint32_t code;
 int operator[](int r) const {
  static constexpr int image[6][4]={{0,1,2,3},{1,2,0,3},{2,0,1,3},
                                    {1,0,3,2},{2,3,0,1},{3,2,1,0}};
  const int kind=code>>28;
  if(!kind)return r;
  for(int i=0;i<(kind<3?3:4);++i){
   if(int((code>>(7*i))&127)==r)return (code>>(7*image[kind][i]))&127;
  }
  return r;
 }
};
using WideMask=__uint128_t;
static void printmask(ostream& out,WideMask mask){
 if(mask>=10)printmask(out,mask/10);
 out<<char('0'+unsigned(mask%10));
}''')
    replace('struct Change{int v;Mask old;};\n', '')
    replace('struct Solver{', '''template<typename Mask> struct Solver{
 struct Change{int v;Mask old;};
 using Row=conditional_t<is_same_v<Mask,uint32_t>,vector<int>,PackedRow>;
 static int pc(Mask m){
  if constexpr(is_same_v<Mask,uint32_t>)return __builtin_popcount(m);
  return __builtin_popcountll(uint64_t(m))+__builtin_popcountll(uint64_t(WideMask(m)>>64));
 }
 static int bit(Mask m){
  if constexpr(is_same_v<Mask,uint32_t>)return __builtin_ctz(m);
  const uint64_t low=uint64_t(m);
  return low?__builtin_ctzll(low):64+__builtin_ctzll(uint64_t(WideMask(m)>>64));
 }''')
    replace('vector<vector<vector<int>>> catalogue;', 'vector<vector<Row>> catalogue;')
    replace('''   auto add=[&](const vector<int>& row){for(int r:readers)if((row[r]+1)%n==readers[x])return;catalogue[x].push_back(row);};
   add(id);if(!x)continue;''', '''   auto add=[&](const vector<int>& row,unsigned packed){
    for(int r:readers)if((row[r]+1)%n==readers[x])return;
    if constexpr(is_same_v<Row,PackedRow>)catalogue[x].push_back({packed});
    else catalogue[x].push_back(row);
   };
   add(id,0);if(!x)continue;''')
    replace('''    auto row=id;row[u]=v;row[v]=w;row[w]=u;add(row);
    row=id;row[u]=w;row[w]=v;row[v]=u;add(row);
    for(int z=w+1;z<n;++z){
     row=id;swap(row[u],row[v]);swap(row[w],row[z]);add(row);
     row=id;swap(row[u],row[w]);swap(row[v],row[z]);add(row);
     row=id;swap(row[u],row[z]);swap(row[v],row[w]);add(row);''', '''    const unsigned sites=u|(v<<7)|(w<<14);
    auto row=id;row[u]=v;row[v]=w;row[w]=u;add(row,sites|(1u<<28));
    row=id;row[u]=w;row[w]=v;row[v]=u;add(row,sites|(2u<<28));
    for(int z=w+1;z<n;++z){
     const unsigned four=sites|(z<<21);
     row=id;swap(row[u],row[v]);swap(row[w],row[z]);add(row,four|(3u<<28));
     row=id;swap(row[u],row[w]);swap(row[v],row[z]);add(row,four|(4u<<28));
     row=id;swap(row[u],row[z]);swap(row[v],row[w]);add(row,four|(5u<<28));''')
    replace('''   vector<vector<int>> filtered;
   for(const auto&row:catalogue[x])if(allowed.erase(row))filtered.push_back(row);''', '''   vector<Row> filtered;
   for(const auto&row:catalogue[x]){
    if constexpr(is_same_v<Row,PackedRow>){
     vector<int> dense(n);for(int r=0;r<n;++r)dense[r]=row[r];
     if(allowed.erase(dense))filtered.push_back(row);
    }else if(allowed.erase(row))filtered.push_back(row);
   }''')
    replace("if(i)o<<',';o<<rootdomains[i];", "if(i)o<<',';printmask(o,rootdomains[i]);")
    replace('readers[x]=n*x/a;makecatalogue();',
            'readers[x]=(n==83&&a==27)?3*x:n*x/a;makecatalogue();')
    replace('ix(x,n*j/a),full&~(Mask(1)<<(n*x/a))',
            'ix(x,readers[j]),full&~(Mask(1)<<readers[x])')
    replace('''  ifstream in(path);in>>n>>a>>support>>cap>>enumlim>>seed>>restarts;full=(Mask(1)<<n)-1;rng.seed(seed);''', '''  ifstream in(path);in>>n>>a>>support>>cap>>enumlim>>seed>>restarts;
  if(!in||n<1||n>83||n>=int(sizeof(Mask)*8))throw runtime_error("unsupported card count");
  full=(Mask(1)<<n)-1;rng.seed(seed);''')
    replace('''int main(int argc,char**argv){if(argc!=3&&argc!=4)return 2;''', '''template<typename Mask> int decode(int argc,char**argv){
 Solver<Mask> s;s.start=chrono::steady_clock::now();s.out=argv[2];if(argc==4)s.branch_all=string(argv[3])!="keys";if(argc==4&&string(argv[3])=="legacy"){s.distinct=false;s.branch_all=false;}try{s.read(argv[1]);s.run();}catch(exception&e){cerr<<e.what()<<'\\n';return 3;}return 0;
}
int main(int argc,char**argv){if(argc!=3&&argc!=4)return 2;''')
    replace(''' Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];if(argc==4)s.branch_all=string(argv[3])!="keys";if(argc==4&&string(argv[3])=="legacy"){s.distinct=false;s.branch_all=false;}try{s.read(argv[1]);s.run();}catch(exception&e){cerr<<e.what()<<'\\n';return 3;}return 0;}''', ''' int cards=0;{ifstream in(argv[1]);in>>cards;}
 if(cards<32)return decode<uint32_t>(argc,argv);
 return decode<WideMask>(argc,argv);
}''')
    return source


def main():
    old = FROZEN.read_text()
    freeze = json.loads((ROOT / 'results/engladder_1378_20261117/STAGE3_FREEZE.json').read_text())
    assert hashlib.sha256(old.encode()).hexdigest() == freeze['source']['sha256']
    new = resized(old)
    (BULK / 'fq1395_decode.cpp').write_text(new)
    diff = difflib.unified_diff(old.splitlines(True), new.splitlines(True), n=0,
                                fromfile='scripts/el1378_decode.cpp',
                                tofile='generated/fq1395/fq1395_decode.cpp')
    (RECEIPTS / 'CAPACITY.diff').write_text(''.join(diff))


if __name__ == '__main__':
    main()
