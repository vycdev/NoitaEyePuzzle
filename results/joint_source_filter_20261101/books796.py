"""Pinned public books only; independently written normalization."""
from base796 import *
import re
def normalized(b):
 p=pathlib.Path(b['resolved']);assert p.is_file() and sha(p)==b['sha256']
 text=p.read_text()
 start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
 if start:text=text[start.end():]
 end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
 if end:text=text[:end.start()]
 return re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip()
