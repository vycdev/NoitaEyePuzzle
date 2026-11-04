"""Source-only proposal inventory; no ciphertext and no tree enumeration."""
from m72_1002_common import *
import urllib.request
SPECS=[
 ('KAL_EN','English Kalevala, Crawford',5186,'en','verse','Comparative cosmogony editor','Sampo and creation songs',False),
 ('KAL_FI','Finnish Kalevala',7000,'fi','verse','Comparative cosmogony editor','Original Finnish folklore and Sampo',False),
 ('NEWTON_EN','Newton Keynes MS28 English Tablet',None,'en','prose','Alchemy manuscript conservator','Direct alchemical tablet wording',False),
 ('NEWTON_LA','Newton Keynes MS28 Latin Tablet',None,'la','prose','Alchemy manuscript conservator','Latin source of the alchemical tablet',False),
 ('KANTELETAR','Kanteletar',7078,'fi','verse','Lutheran cantor','Finnish oral songs alongside Kalevala',False),
 ('HIAWATHA','The Song of Hiawatha',19,'en','verse','Comparative cosmogony editor','Parallel folkloric epic and recurring invocations',False),
 ('GENESIS','KJV Genesis',10,'en','prose','Ritual translation philologist','Creation and scripture-like declarations',True),
 ('PSALMS','KJV Psalms',10,'en','prose','Lutheran cantor','Repeated hymnic openings and sacred refrains',True),
 ('MILTON','Paradise Lost',20,'en','verse','Comparative cosmogony editor','Creation, underworld and cosmic order',True),
 ('EDDA','Elder Edda in English, Thorpe',14726,'en','verse','Ritual translation philologist','Norse cosmology, forging and wisdom sayings',True),
 ('BLAKE','The Marriage of Heaven and Hell',45315,'en','prose','Alchemy manuscript conservator','Tablets, contraries, fire and transformation',True),
 ('EPICTETUS','Golden Sayings and Hymn of Cleanthes',871,'en','prose','Lutheran cantor','Short sacred maxims and hymn form',True),
 ('DHAMMAPADA','Dhammapada, Muller',2017,'en','prose','Ritual translation philologist','Numbered canonical maxims with repeated openings',True),
 ('GITA','The Song Celestial, Arnold',2388,'en','verse','Ritual translation philologist','Dialogue on cosmic action and liberation',True),
 ('AENEID','Aeneid, Dryden',228,'en','verse','Comparative cosmogony editor','Descent to the underworld and divine craft',True),
]

def main():
 clock('stage1_source_before')
 out=[];excluded=['notes/MARATHON66_20261103.md','notes/MARATHON67_20261103.md','notes/MARATHON68_FORM_CRIBS_20261103.md','notes/MARATHON69_20261103.md','notes/MARATHON70_NOITA_NATIVE_20261104.md','notes/MARATHON71_20261104.md']
 ledger=['notes/IDEAS.md','notes/SOURCES.md','data/research-map.json']
 # All searched sources are allowlisted committed ledgers, never scratch/results.
 terms={'GENESIS':['genesis'],'PSALMS':['psalm'],'MILTON':['paradise lost','milton'],'EDDA':['poetic edda','elder edda'],'BLAKE':['marriage of heaven','blake'],'EPICTETUS':['epictetus'],'DHAMMAPADA':['dhammapada'],'GITA':['bhagavad','song celestial'],'AENEID':['aeneid']}
 matches={k:[dict(path=p,line=i,text=line[:1000])for p in ledger for i,line in enumerate((ROOT/p).read_text().splitlines(),1)if any(t in line.lower()for t in ts)]for k,ts in terms.items()}
 for id,title,bid,lang,kind,persona,reason,new in SPECS:
  if id.startswith('NEWTON'):
   path=ROOT/'data/reference_texts'/('newton_ms28_english_tablet.txt'if lang=='en'else'newton_ms28_latin_tablet.txt');url='https://newton.dlib.indiana.edu/text/ALCH00017/normalized';license='Historical text public domain; modern transcription local personal/research use only, do not redistribute. See committed newton_ms28_manifest.json.'
  elif id.startswith('KAL_'):
   path=ROOT/'data/reference_texts'/('kalevala_english_pg5186.txt'if lang=='en'else'kalevala_finnish_pg7000.txt');url=f'https://www.gutenberg.org/ebooks/{bid}';license='Public domain in the USA; Project Gutenberg licence in source footer.'
  else:
   path=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';license='Public domain in the USA; Project Gutenberg licence in source footer.'
   if not path.exists():path.write_bytes(urllib.request.urlopen(url,timeout=40).read())
  assert path.is_file();raw=path.read_text(encoding='utf-8-sig');assert len(raw)>500
  role='real'if id=='KAL_EN'else('decoy_D2'if int(hashlib.sha256(f'1002000001:{id}'.encode()).hexdigest(),16)%4==0 else'real')
  out.append(dict(id=id,title=title,book_id=bid,language=lang,kind=kind,persona=persona,reason=reason,new_crib_source=new,novelty_matches=matches.get(id,[]),alphabets=[27,30],path=str(path.relative_to(ROOT)),url=url,sha256=sha(path),bytes=path.stat().st_size,licence=license,role=role))
 write(R/'PROPOSALS1002.json',dict(sources=out,personas=sorted({x['persona']for x in out}),persona_kind='One executor uses four reasoning roles, no independent agents.',prior_persona_notes={p:sha(ROOT/p)for p in excluded},novelty_ledgers={p:sha(ROOT/p)for p in ledger},scoped_new=sum(s['new_crib_source']for s in out),novelty_scope='New as natural crib sources in the three specified ledgers, not new books or genres. Earlier Newton/Kalevala/Hiawatha/Kanteletar work is credited. Empty focused matches documented per new source.',counting_started=False))
 p=read(R/'PINS1002.json');p['source_files']={x['path']:dict(sha256=x['sha256'],bytes=x['bytes'])for x in out};write(R/'PINS1002.json',p)
 clock('stage1_source_checkpoint',sources=len(out),new=sum(x['new_crib_source']for x in out))
if __name__=='__main__':main()
