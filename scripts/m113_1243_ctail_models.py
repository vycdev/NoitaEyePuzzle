"""Prospective causal-reader variants of the closest reference-code design."""
from m113_1243_cmodels import *
import m113_1243_cmodels as base
def checks(code):return base.checks(code%12)
def data_cells(code):return base.data_cells(code%12)
def transform(p,code,inverse=False):return base.transform(p,code%12,inverse)
def update(code,a,z,p,g,i,b,t):return base.update(code%12,a,z,p,g,i,b,t)
def checkdigits(p,code):return base.checkdigits(p,code%12)
@lru_cache(None)
def hash_cells():
    """Exactly the preserved openings/mask and S3 spans, no entry salt."""
    s={(b,t)for b,n in enumerate(L)for t in range(49)}
    for w in skeleton()['windows']:
        s.update((w['i'],u)for u in range(w['start'],w['end']))
        s.update((w['j'],u)for u in range(w['other_start'],w['other_end']))
    return frozenset(s)
def nonce(ct,recipe):
    h=mix(0x1243000000000000+recipe)
    for b,t in sorted(hash_cells()):h=mix(h^((b*137+t)*83+ct[b][t]))
    return h
# Copy source definitions into this namespace so calls use the tail adapters.
defs(ROOT/'scripts/m113_1243_cmodels.py',{'encode','decode','base_order'},globals())
node=next(n for n in ast.parse((ROOT/'scripts/m113_1243_cmodels.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='reader')
src=ast.unparse(node)
src=src.replace('    excluded =', '    variant = recipe // 12\n    recipe %= 12\n    excluded =',1)
needle='    s = mix(h ^ mix(key + 1841)'
assert needle in src
extra='''    if variant:
        mode = variant % 6
        if mode == 1:
            r = (i + b + t + variant) % 63 + 1
            q ^= ((a << r) | (a >> (64-r))) & MASK64
        elif mode == 2:
            q += mix(((a ^ z) + (L[b]-t)*key) & MASK64)
        elif mode == 3:
            q ^= (((a ^ z).bit_count() & 1)*0x7319bdf02468ace + t//3)
        elif mode == 4:
            q += mix(((t+1)*L[b]) ^ (a & 65535) ^ (variant*17))
        elif mode == 5:
            q ^= mix(((a+z)*(2*i+1)) & MASK64)
        else:
            q += ((a & 0xffffffff)*(z >> 32)) ^ key
'''
src=src.replace(needle,extra+needle,1)
exec(compile(src,'tail_causal_reader','exec'),globals())
TAIL_FORMS=['CARRY_PRODUCT','ROW_CREASE','END_ECHO','BIT_FENCE','LENGTH_BOUNDARY','ODD_WHEEL']
TAIL_PERSONAS=['snow-crystal step-bunching observer','tardigrade cryptobiosis biophysicist','antikythera pin-slot kinematicist','mangrove pneumatophore ecologist','stained-glass came stress analyst','whale baleen growth-band biologist']
def design(j,parent,bits):
    variant=j+1;family=parent['recipe']%12;form=TAIL_FORMS[variant%6]
    return dict(parent,name='TAIL'+str(j)+'_'+form+'_'+parent['name']+'_B'+str(bits),index=100+j,recipe=family+12*variant,variant=variant,parent=parent['name'],bits=bits,count=1<<bits,first=0,checks=checks(family),new=False,persona=TAIL_PERSONAS[j%6],root_cells=math.ceil((bits*math.log(2)+2)/math.log(83/27)),cap_seconds=180,binary='tail_decoder_core',description='Prospective '+form+' causal-reader variation of the closest-contrast initial design. Hash only the canonical preserved openings and S3 spans, excluding entry/neighbour salts. A public-field variant tag and the explicitly specified '+form+' state function change every post-first reader. Partial-Lehmer first-reader keys stay injective. This is a new finite channel composition/extension, not a new outer copy mechanism or an independent family.',mechanical_plus_naming_bits=bits)
def build():
    setup();s=(ROOT/'scripts/m113_1243_native.cpp').read_text()
    s=s.replace('int recipe,limit;','int recipe,variant,code,limit;')
    s=s.replace('int np,nd;in>>recipe>>first>>count>>limit>>np>>nd;','int np,nd,nh;in>>code>>first>>count>>limit>>np>>nd>>nh;recipe=code%12;variant=code/12;')
    s=s.replace('for(int&v:prot)in>>v;','for(int&v:prot)in>>v;vector<int>hashprot(nh);for(int&v:hashprot)in>>v;')
    s=s.replace('for(int j:prot){int b=int(upper_bound','for(int j:hashprot){int b=int(upper_bound')
    s=s.replace('0x1243000000000000ULL+recipe','0x1243000000000000ULL+code')
    needle='  U s=mix64(h^mix64(key+0x731)'
    assert needle in s
    extra='''  if(variant){switch(variant%6){
   case 1:{int r=(i+c.b+c.t+variant)%63+1;q^=(a<<r)|(a>>(64-r));break;}
   case 2:q+=mix64((a^z)+U(len[c.b]-c.t)*key);break;
   case 3:q^=U(__builtin_popcountll(a^z)&1)*0x7319bdf02468aceULL+c.t/3;break;
   case 4:q+=mix64(U((c.t+1)*len[c.b])^(a&65535)^U(variant*17));break;
   case 5:q^=mix64((a+z)*U(2*i+1));break;
   default:q+=((a&0xffffffffULL)*(z>>32))^key;
  }}
'''
    s=s.replace(needle,extra+needle,1)
    s=s.replace('deaths.reserve(pk.count);','if(argc>2)deaths.reserve(pk.count);')
    s=s.replace('deaths.push_back(d<0?65535:uint16_t(d));','if(argc>2)deaths.push_back(d<0?65535:uint16_t(d));')
    p=ROOT/'scripts/m113_1243_ctail_core_native.cpp';p.write_text(s)
    subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'tail_decoder_core')],check=True,env=os.environ.copy())
    dump('TAIL_ENGINE1243_CORE',dict(utc=utc(),source=pin(p),binary=pin(G/'tail_decoder_core'),model=pin(Path(__file__)),copied_from=pin(ROOT/'scripts/m113_1243_native.cpp'),hash_cells=len(hash_cells()),resource_change='Full calls hash the complete first-death stream and retain full histograms/survivors; only contrast roots retain lossless gzip first-death arrays. At most2native children and no worker threads.',scientific_change='Prospectively remove nonpreserved entry/neighbour values from public-field hash. Initial results stay unchanged. Main nonce differs at body1cell57 in7/8parents, though canonical preserved cells are identical; all8newshuffles already had identical complete fields. Tail comparisons use canonical-field-identical inputs.'))
if __name__=='__main__':build()
