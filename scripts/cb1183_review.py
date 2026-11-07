"""Report-only frozen A27v3 features after independent full puzzle replay."""
from cb1183_common import *
from cb1183_readability import score
if __name__=='__main__':
 z=read(sys.argv[1]);assert z['status']=='SAT'and z['independent_reencryption']
 f=score(z['plaintext']);write(sys.argv[2],dict(text=[''.join(ABC[a]for a in s)for s in z['plaintext']],features=f,readability_verdict='A27_V3_ACCEPT'if f['accepted_v3']else'A27_V3_REJECT',full_text_review='Executor reads every returned text; statistical threshold is report-only',exact_reencryption=True))
