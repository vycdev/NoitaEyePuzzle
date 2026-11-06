"""Space the task report prose while preserving code and artifact link targets."""
import re

def readable(text):
 for old,new in {
  '6,6641135':'6,664 step 1135','171137failures':'17 step 1137 failures',
  'The other17Marathon94proposals':'The other16Marathon94proposals',
  'SINGLETON_CLOCK1131':'SINGLETON_CLOCK (1131)','EDGE_ROTORS1133':'EDGE_ROTORS (1133)',
  'DECK1135':'DECK 1135','FINITE1135':'FINITE 1135',
  'DECK_206fandDECK_200e':'DECK_206f and DECK_200e',
  'DECK_1e86andDECK_0f08':'DECK_1e86 and DECK_0f08',
  'Ncounts':'N counts','Twoof':'Two of','envelopefact':'envelope fact',
  'uncachedDFS':'uncached DFS','publicbooks':'public books','publicbook':'public book',
  'fullcontextcontrols':'full context controls','fullcontextcontrols':'full context controls',
  'own-designcontrols':'own-design controls','powerparents':'power parents',
  'strictnulls':'strict nulls','maskwitnesses':'mask witnesses','key/witnessreplays':'key/witness replays',
  'core-screen':'core screen','unchangedN,r':'unchanged N, r','at r27':'at r=27','At r27':'At r=27',
  'A83!naming':'An 83! naming','coresof':'cores of','allsource':'all source',
  'forwardDFS':'forward DFS','naturalprose':'natural prose','paidkeys':'paid keys',
  'fixed-nine-cell random tails':'random tails with nine cells fixed',
  'FINITEand':'FINITE and','atclock':'at clock','fixedN':'fixed N','COUNTprose':'COUNT prose',
  'complete49cellprojected':'complete 49-cell projected','49cellrandom':'49-cell random',
  '**787**scheduled':'**787** scheduled','failures**:3,586':'failures**: 3,586',
  'core:6coresof7cells,424of8,333of9,18of10,and6of11.':'core: 6 of size 7; 424 of size 8; 333 of size 9; 18 of size 10; and 6 of size 11.',
  'all3275admitted1135':'all 3,275 admitted 1135','core-screen':'core screen',
  'locked-parentnullDEAD':'locked parent-null DEAD','whole32767grammar':'whole 32,767 grammar',
 }.items():text=text.replace(old,new)
 pattern=r'(`[^`]*`|\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z|\d+(?:\.\d+)?e[+-]\d+|\[[^\]]*\]\([^)]*\)|A27v3|A27|CORESCREEN2|DECK_[0-9a-f]{4}|[A-Z_]+[0-9]+)'
 parts=re.split(pattern,text);out=[]
 for i,part in enumerate(parts):
  if i%2:
   if not part.startswith(('`','[')):
    before=parts[i-1][-1:] if i else '';after=parts[i+1][:1] if i+1<len(parts) else ''
    if before.isalnum():part=' '+part
    if after.isalnum():part=part+' '
   out.append(part);continue
  part=re.sub(r'([A-Za-z])([0-9])',r'\1 \2',part);part=re.sub(r'([0-9])([A-Za-z])',r'\1 \2',part);part=re.sub(r'%(?=[A-Za-z])','% ',part);part=re.sub(r'(?<=[A-Za-z]),(?=[0-9])',', ',part);part=re.sub(r',(?=[A-Za-z])',', ',part);out.append(part)
 return ''.join(out).replace('A27 v 3','A27 v3')
