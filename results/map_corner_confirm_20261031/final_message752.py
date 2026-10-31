from core752 import *
def num(x):
 s=f'{x:.4g}';return s[1:]if s.startswith('0.')else s
def iv(z):return num(z['median'])+'['+num(z['whole_block95'][0])+'–'+num(z['whole_block95'][1])+']'
def rateci(z):return str(z['count'])+'['+num(100*z['exact95'][0])+'–'+num(100*z['exact95'][1])+'%]'
def build():
 m=load(P/'MAIN_TABLES.json');pl=load(P/'PLACEMENT_TABLES.json');r=load(P/'REPORT_STATE.json')
 out=['No readable Eye text appeared. [Report](/Users/vycdev/code/NoitaEyePuzzle/notes/MAP_CORNER_CONFIRM_20261031.md).','', '**STAT_WEAK:** MERGES 21; BIN p=.0821,SHIFT p=.0234; power-check Mann–Whitney p=.324. **CONTEXT_FAVOURED**; planning power96.25% (half-rates36.25%).','', 'Brackets: 95% intervals. Bins: 1–4/5–8/9–16/17–32/33–64. Floors are percentage passing passages/extras/closures/noncommuting/triangles/joint.','', '|Arm|S2|E8|Bins|Floors %|CM/2048[rate CI]|','|---|---|---|---|---|---|']
 for arm,name in [('K0','K0'),('R_6_3','R63'),('IRREG_R6_3','IRREG')]:
  z=m['groups'][arm+'/all'];fl=[]
  for f in FLOORS:
   a=z['floors'][f];fl.append(num(100*a['count']/z['n'])+'['+num(100*a['exact95'][0])+'–'+num(100*a['exact95'][1])+']')
  a=z['joint'];fl.append(num(100*a['rate'])+'['+num(100*a['exact95'][0])+'–'+num(100*a['exact95'][1])+']')
  out.append('|'+ '|'.join([name,iv(z['S2']),iv(z['E8']),'/'.join(iv(v)for v in z['bins']),'/'.join(fl),rateci(z['CM'])])+'|')
 out +=['','R63=R_6_3; IRREG=IRREG_R6_3. Own-null CM (K0/R63/IRREG): '+ ';'.join(str(m['groups'][a+'_NULL/all']['CM']['count'])+'/'+str(m['groups'][a+'_NULL/all']['n'])+'['+num(100*m['groups'][a+'_NULL/all']['CM']['exact95'][0])+'–'+num(100*m['groups'][a+'_NULL/all']['CM']['exact95'][1])+'%]'for a in MAIN)+'.','', 'Paired p (K0/own-null): R63 '+num(m['paired']['R_6_3_vs_K0']['p'])+'/'+num(m['own_null_paired']['R_6_3']['p'])+'; IRREG '+num(m['paired']['IRREG_R6_3_vs_K0']['p'])+'/'+num(m['own_null_paired']['IRREG_R6_3']['p'])+'; K0/own-null=1.','', '**J_GAP_REAL**, w=4 (K0/R63):','', '|Placement|J|S2|Realized ties|','|---|---|---|---|']
 for family in('SITES','PERMUTED','BIN','SHIFT'):
  a=pl[family+'_w4__K0/all'];b=pl[family+'_w4__R_6_3/all'];out.append('|'+ '|'.join([family,num(a['J']['median'])+'/'+num(b['J']['median']),num(a['S2']['median'])+'/'+num(b['S2']['median']),num(a['realized_s']['median'])])+'|')
 out +=['','Paired J gap/p (BIN,SHIFT): K0 20/6.27e−5,32.5/6.42e−9; R63 24.5/6.45e−10,24/1.34e−10. Total shortfall>5%: BIN6/128, SHIFT36/128.','', 'FRAME S2 quartiles: R0 76.5/73.5/44/27; screen w0 147/118.5/72/43.5; frame w0 147.5/114/72/39.','', 'Validation passed; replay-metadata correction and unverified compiler-temp routing are documented.','', 'NEXT: '+r['next']]
 s='\n'.join(out)+'\n';(G/'FINAL_DRAFT.md').write_text(s);print('WORDS',len(s.split()));print(s)
if __name__=='__main__':build()
