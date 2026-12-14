"""Cross-line independent lexical scan. Treats Lua sources only as strings."""
import re,time,collections
from sites import lua_defs,schedule
from sources import R,G,json
TOKENS=re.compile(r"""(?P<space>\s+)|(?P<block>--\[(=*)\[.*?\]\3\])|(?P<comment>--[^\n]*)
 |(?P<string>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\[(=*)\[.*?\]\6\])
 |(?P<word>[A-Za-z_]\w*|0[xX][a-fA-F0-9]+|\d+(?:\.\d+)?|==|~=|.)""",re.X|re.S)
# Captures 3 and 6 refer to equal signs. A long delimiter is [=*[ ... ]=*].
def lex(txt):
    line=1
    for m in TOKENS.finditer(txt):
        if m.lastgroup in ('string','word'):
            yield m.group(),line
        line+=m.group().count('\n')

def find(tokens):
    t=[s for s,n in tokens]+['']*8
    found=collections.defaultdict(list)
    for k,(s,n) in enumerate(tokens):
        if s=='Random' and t[k+1]=='(':
            if t[k+2:k+4]==['i',')']:found['one'].append(n)
            if t[k+2] in ('0','1') and t[k+3:k+6]==[',','i',')']:found['two'+t[k+2]].append(n)
        if s in ('234899046',hex(234899046)):found['target'].append(n)
        if s=='for' and t[k+2]=='=':
            for j in range(k+4,min(len(t),k+90)):
                if t[j]=='do':
                    if t[j-3:j]==[',','-','1']:found['down'].append(n)
                    break
        if s==']' and t[k+1]==',' and t[k+3]=='[':
            for j in range(k+4,min(k+35,len(t)-1)):
                if t[j]==']':
                    if t[j+1]=='=':found['pair'].append(n)
                    break
    return dict(found)

def records(tokens):
    words=[t for t,_ in tokens]
    start=next(i for i,s in enumerate(words) if s=='perk_list' and words[i+1:i+3]==['=','{'])
    level=0;data=[]
    for j in range(start+2,len(words)):
        s=words[j]
        if s=='{':
            level+=1
            if level==2:data.append({})
        elif s=='}':
            level-=1
            if level==0:break
        elif level==2 and words[j+1]=='=' and s in ('id','stackable','stackable_is_rare','not_in_default_perk_pool','max_in_perk_pool'):
            val=words[j+2]
            if s=='id':val=val.strip('"\'')
            elif s=='max_in_perk_pool':val=int(val)
            else:
                assert val in ('true','false','STACKABLE_YES','STACKABLE_DEFAULT','STACKABLE_NO')
                val=val not in ('false','STACKABLE_NO')
            assert s not in data[-1],(s,data[-1])
            data[-1][s]=val
    assert level==0 and all('id' in row for row in data)
    return data

def main():
    start=time.monotonic()
    mock='''--[=[ Random(1,i) ]=]
local desc = [==[ Random(0,i) ]==]
local note = "234899046"
for i=n,2,
-1 do
local k=Random(
1,i)
t[i],
t[k] =
t[k],t[i]
end'''
    positive=find(list(lex(mock)))
    assert positive=={'down':[4],'two1':[6],'pair':[8]},positive
    result=dict(control=positive,corpora={})
    omitted=json.loads((R/'omitted.json').read_text())['files']
    for group,total in [('early',327),('release',616),('later',952)]:
        files=list((G/group).rglob('*.lua'))+[G/k for k in omitted if k.split('/')[1]==group]
        assert len(files)==total
        sites={};ct=collections.Counter()
        for p in sorted(files):
            tokens=list(lex(p.read_text(errors='replace')))
            f=find(tokens)
            if f:
                sites[str(p.relative_to(G))]=f
                for tag,lines in f.items():ct[tag]+=len(lines)
            if group!='early' and p.name=='perk_list.lua':
                rows=records(tokens)
                ref=lua_defs('later_perk_list.lua' if group=='later' else 'release/scripts/perks/perk_list.lua')
                assert rows==ref
                result[group+'_defs']=[len(rows),len(schedule(rows))]
        result['corpora'][group]=dict(sites=sites,counts=ct)
        print(group,ct,flush=True)
    result['seconds']=time.monotonic()-start
    (R/'lex.json').write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':main()
