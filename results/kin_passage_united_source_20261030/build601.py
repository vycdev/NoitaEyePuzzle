import pathlib
P=pathlib.Path(__file__).parent
s=(P/'archived_generate581.cjs').read_text()
s=s[:s.index('function main()')]
s=s.replace("require('./encoders581.cjs')","require('./encoders601.cjs')")
s=s.replace('function passages(pt,b,t,which,layout){','function passages(pt,b,t,which,layout,attempts=1){')
s=s.replace("if(which==='S')for(const e of entries)","if(which==='S')for(let attempt=0;attempt<attempts;attempt++)for(const e of entries)")
s=s.replace('return f;}','return {...f,attempts:tries+1,rejections:tries};}').replace('({at:f.at,length:f.tokens.length})','({at:f.at,length:f.tokens.length,attempts:f.attempts,rejections:f.rejections})')
s += '\nmodule.exports={rng,copy,fragment,kin,intended,passages,key,encode,SOURCE,BOOKS,D,sha};\n'
assert not (P/'legacy601.cjs').exists() or (P/'legacy601.cjs').read_text()==s,'refuse to replace differing owned producer'
(P/'legacy601.cjs').write_text(s)
s=(P/'graph601.py').read_text().replace('generated/closures581','generated/closures601')
(P/'graph601.py').write_text(s)
