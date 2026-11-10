"""Fixed bilingual objectives: no true-language label is given to the search."""
from cr1242_run import *
import cr1242_run as base
from cr1242_rounds import objective4

def prepare():
    checkpoint('bilingual_objective_prepare')
    for order,prefix in [(3,'lm'),(4,'lm4')]:
        a=load(GEN/f'{prefix}_EN.json','same development-only language table')
        b=load(GEN/f'{prefix}_FI.json','same development-only language table')
        mixed=[math.log(.5*math.exp(x)+.5*math.exp(y)) for x,y in zip(a,b)]
        (GEN/f'lm_mix{order}.json').write_text(json.dumps(mixed))
    source=read('scripts/cr1242_search.cpp','own primary source, conservative clock instrumentation only').decode()
    source=source.replace('int main(int argc,char**argv){','int main(int argc,char**argv){\n started=chrono::steady_clock::now();')
    source=source.replace('started=chrono::steady_clock::now();bool exhausted=false;','bool exhausted=false;')
    source=source.replace('double bestscore=-numeric_limits<double>::infinity();','double bestscore=-numeric_limits<double>::infinity();double best_found_seconds=-1;')
    source=source.replace('if(score>bestscore){bestscore=score;best=', 'if(score>bestscore){best_found_seconds=chrono::duration<double>(chrono::steady_clock::now()-started).count();if(best_found_seconds>capsec){timedout=true;return false;}bestscore=score;best=')
    source=source.replace(r'o<<",\"score\":"<<bestscore',r'o<<",\"best_found_seconds\":"<<best_found_seconds<<",\"score\":"<<bestscore')
    path=ROOT/'scripts/cr1242_search_clock.cpp';path.write_text(source)
    subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(GEN/'search_clock')],cwd=ROOT,env=ENV,check=True)
    dump('BILINGUAL_OBJECTIVE1242.json',dict(utc=utc(),mixture='Fixed0.5EN+0.5FIconditional probability at each context; natural source language never supplied to solver. Training remains two reserved development works per language.',pipeline3='Same primary trigram objective family, fixed bilingual mixture instead of correct-language routing',pipeline4='Relative to pipeline3: conditional context length2to3only; same0.5mixture and source/null/frame/constraint settings',resource_only='Both new binaries count input parsing in the600s child budget and record best_found_seconds; no selected leaf after600.',files=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(read(p,'fixed bilingual objective commitment')).hexdigest()) for p in [GEN/'lm_mix3.json',GEN/'lm_mix4.json',path,GEN/'search_clock',GEN/'search_r1']]))

def controls(version):
    from cr1242_matched import configure
    configure(version);rows=[];order=3 if version==3 else 4
    for i in range(4):
        p=packet(i);label=f'mix{version}_control_{i}';inp=GEN/'inputs'/f'{label}.txt'
        serialize(inp,p['ct'],p,{},cap=20,key=p['key'],firstsat=True,mode=0)
        runone(dict(label=label,input=str(inp.relative_to(ROOT)),cap=20))
        o=load(GEN/'outputs'/f'{label}.json','bilingual known-key score/clock control')
        plain=[[o['class_values'][k] for k in b] for b in p['classes']];assert plain==p['plain']
        table=load(GEN/f'lm_mix{order}.json')
        if order==4:score=objective4(plain,table)
        else:
            score=0.
            for row in plain:
                for t,z in enumerate(row):score+=table[((row[t-2] if t>=2 else 27)*28+(row[t-1] if t else 27))*27+z]
        assert abs(score-o['score'])<.02 and 0<=o['best_found_seconds']<=20
        rows.append(dict(case=i,exact=True,objective_error=abs(score-o['score']),selected_seconds=o['best_found_seconds']))
    dump(f'BILINGUAL_CONTROLS{version}_1242.json',dict(utc=utc(),rows=rows))

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:controls(int(sys.argv[2]))
