"""Spacing-only polish for the owned Markdown report and plain-English handoff."""
from fm1077_common import *
def polish():
 p=ROOT/'notes/FREENAMING_MACHINES_20261105.md';s=p.read_text()
 s=re.sub(r'(\d{4}-\d{2}-\d{2}) T(\d{2}) :',r'\1T\2:',s)
 for a,b in {'ownedgenerated/':'owned generated/','underresults/':'under results/','requestedstep1077pending':'requested step1077 pending','nonsleepingMac':'nonsleeping Mac','UTCelapsed':'UTC elapsed','tableSHA':'table SHA','PacketSHA':'Packet SHA','explicitused_ids':'explicit used_ids','fieldkeys_tested':'field keys_tested','fixedidentity':'fixed identity','previouslycomplete':'previously complete','PublicGutenbergGETs':'Public Gutenberg GETs','requestedGit':'requested Git','otherpending':'other pending','researchmap':'research map'}.items():s=s.replace(a,b)
 tokens={PACKET_SHA,'2b01ef8ccd90d54b41737d4b5e94c131a96f4bbf3891c130585f759277546fd3','8c50891f1','f1e0c011d','c9e785a28','cc686780','83P27','PG11/84','fm1077','q0'}
 tokens.update(re.findall(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+(?:[+]\d{2}:\d{2}|Z)',s))
 tokens.update(re.findall(r'[A-Z][A-Z0-9_]*\d[A-Z0-9_]*',s))
 tokens.update(re.findall(r'(?:generated|results)/[A-Za-z0-9_./-]+',s))
 saved=[]
 for t in sorted(tokens,key=len,reverse=True):
  if t not in s:continue
  marker='\ue000'+str(len(saved))+'\ue001';saved.append(t)
  def replacement(m):
   left=' 'if m.start()>0 and(s[m.start()-1].isalnum()or s[m.start()-1]=='_')else''
   right=' 'if m.end()<len(s)and(s[m.end()].isalnum()or s[m.end()]=='_')else''
   return left+marker+right
  s=re.sub(re.escape(t),replacement,s)
 s=re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',s)
 s=re.sub(r'%(?=[a-z])','% ',s);s=re.sub(r',(?=[A-Za-z])',', ',s)
 for i,t in enumerate(saved):s=s.replace('\ue000'+str(i)+'\ue001',t)
 s=re.sub(' +',' ',s).replace('( ','(').replace(' )',')')
 for t in [PACKET_SHA,'2b01ef8ccd90d54b41737d4b5e94c131a96f4bbf3891c130585f759277546fd3']:assert t in s
 p.write_text('\n'.join(line.rstrip()for line in s.splitlines())+'\n')
 p=ROOT/'notes/pending/step1077_IDEAS_ROWS.md'
 if p.exists():
  lines=p.read_text().splitlines();lines[0]='No readable Eye text appeared. All fourteen machines need an extra glyph-naming choice; all 56 unrestricted plants remain capped, while eleven gated affine Eye runs each have zero legal keys.';p.write_text('\n'.join(lines)+'\n')
if __name__=='__main__':polish()
