"""Explicit A30 ports, separately controlled and gated; canonical sites floor83a/30."""
from geo998_common import *
def main():
 # Port only constants tied to the plaintext alphabet/bank; retain83cards/15A1slopes.
 text=(ROOT/'scripts/geo998_models.py').read_text().replace('range(27)','range(30)').replace('%27','%30').replace('54','60').replace('3*a','83*a//30').replace('3*b','3*b')
 # Naming H uses30 spread readers; scalar action increments use1..30.
 text=text.replace("range(1,28)","range(1,31)").replace('keys=405','keys=450').replace('keys=729','keys=900')
 (ROOT/'scripts/geo998_port_models.py').write_text(text)
 text=(ROOT/'scripts/geo998_physical.py').read_text().replace('range(27)','range(30)').replace('% 27','% 30').replace('range(0, 81, 3)','[83*a//30 for a in range(30)]').replace('range(0, 54, 2)','range(0, 60, 2)')
 (ROOT/'scripts/geo998_port_physical.py').write_text(text)
 # New source copy; same verbatim window/copy/framing law, expanded alphabet.
 text=(ROOT/'scripts/geo998_source.py').read_text().replace('ALPH={"A27":ABC}','ALPH={"A27":ABC,"A30":"abcdefghijklmnopqrstuvwxyzäöå "}')
 (ROOT/'scripts/geo998_port_source.py').write_text(text)
if __name__=='__main__':main()
