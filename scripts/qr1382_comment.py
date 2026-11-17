"""Inspect saved comment structure without reproducing song lyrics."""
from qr1382_common import *
check('stage4_begin')
import re,collections
source=Path.home()/'eyeloop/logs/qr_34orb_20261117/seekers_page_20261117.html'
if not source.exists():source=BULK/'seekers_page_20261117.html'
raw=source.read_bytes();text=raw.decode();comment=re.search(r'<!--(.*?)-->',text,re.S).group(1)
assert sha(raw)=='68997f0dccbe036d597d1c943b435f8291eb0a5388755a4176f43b35c97bc213'
(BULK/'seekers_page_20261117.html').write_bytes(raw)
lines=[x.strip() for x in comment.splitlines() if x.strip()];tokens=comment.split();chars=sorted(set(''.join(tokens)))
stanzas=[[x.strip() for x in stanza.splitlines() if x.strip()] for stanza in re.split(r'\n\s*\n',comment.strip())]
# This six-line word-length template identifies each chorus without storing lyrics.
chorus_signature=[[5,5,4,3,2],[5,5,3,3,4],[5,5,3,6,3,6,3],[5,5,4,3,3],[5,5,3,7],[5,5,4,1,3,3,4,3]]
choruses=[s for s in stanzas if [[len(w) for w in line.split()] for line in s]==chorus_signature]
groups=[[b[j] for b in choruses] for j in range(6)]
receipt={'source_path':str(source),'source_sha256':sha(raw),'bytes':len(raw),'comment_nonspace_chars':len(''.join(tokens)),'tokens':len(tokens),'unique_tokens':len(set(tokens)),'token_repeat_groups':len([t for t,n in collections.Counter(tokens).items() if n>1]),'nonempty_lines':len(lines),'unique_lines':len(set(lines)),'line_repeat_groups':len([t for t,n in collections.Counter(lines).items() if n>1]),'stanza_line_counts':[len(s) for s in stanzas],'alphabet':''.join(chars),'alphabet_size':len(chars),'missing_alphanumerics':''.join(sorted(set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')-set(chars))),'chorus_blocks':len(choruses),'chorus_line_groups':len(groups),'chorus_correspondence_pairs':sum(len(g)*(len(g)-1)//2 for g in groups),'identical_chorus_line_pairs':sum(a==b for g in groups for i,a in enumerate(g) for b in g[i+1:]),'consistent_substitution_for_repeated_chorus_lines':False,'chorus_word_lengths':chorus_signature,'line_metadata':[{'line':i+1,'tokens':len(s.split()),'word_lengths':[len(w) for w in s.split()],'sha256':sha(s.encode())} for i,s in enumerate(lines)],'redirect_url':re.search(r'url=([^" ]+)',text).group(1),'song_identification_scope':'The six stanza templates match the known chorus word-length structure associated with the saved redirect; no song text fetched, stored or committed.'}
assert len(choruses)>=2 and receipt['identical_chorus_line_pairs']==0
assert len(chars)==60 and receipt['missing_alphanumerics']=='Ww'
receipt['repeated_cipher_tokens']=[{'token':t,'occurrences':n} for t,n in collections.Counter(tokens).items() if n>1]
dump('stage4.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='line_metadata'},indent=2));check('stage4_complete')
