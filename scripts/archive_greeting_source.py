"""50: identify a public archive-greeting reproduction; prepare two explicit cribs."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/archive_greeting_source_20261016'
IMAGE_URL='https://dexter.xn--dpping-wxa.eu/static/img/secrets_secrets_secrets.jpg'
IMAGE_SHA='d939cb988c3851ddca31ba40486e1469042799aaf7c6a9ca167c56eb368fd61b'
INVENTORY='results/may_phase_v1/generated/complete_inventory.json'
INVENTORY_SHA='f1d978b764dfadee65868fb84255c0184cc50e48c29fbd6bb46e854dcc914443'
# First21 visible words only; exact paragraph breaks within this excerpt.
RAW="Look at you, hacker, aren't you a clever one?\n\nWe're really impressed. Congrats!\n\nYou now have access to all our secrets"
LOCALPART='feeble.eyeknower'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    raw=path.read_bytes()
    return {'path':path.relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':sha(raw)}


def save(path,value):
    assert not path.exists(),'Preserve existing source receipt'
    path.write_bytes((json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii'))


def main():
    image=OUT/'generated/secrets_secrets_secrets.jpg'
    assert pin(image)['sha256']==IMAGE_SHA and pin(image)['bytes']==455955
    raw=(ROOT/INVENTORY).read_bytes()
    assert len(raw)==4595906 and sha(raw)==INVENTORY_SHA
    entries=json.loads(raw)
    hits=[r for r in entries if r['name'].rsplit('/',1)[-1]=='secrets_secrets_secrets.png']
    assert len(entries)==12352 and not hits
    transcription=json.loads((OUT/'generated/VISUAL_PREFIX.json').read_text(encoding='utf-8'))
    assert transcription['text']==RAW and transcription['localpart']==LOCALPART
    assert len(RAW.split())==transcription['words']==21 and len(LOCALPART.encode('ascii'))==16
    joined=' '.join(RAW.split()).upper()
    spaces=''.join(c for c in joined if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ')
    letters=spaces.replace(' ','')
    variants=[{'id':'GREETING_S','text':spaces,'length':len(spaces),
               'rule':'Join displayed paragraphs/line breaks as one SPACE, uppercase ASCII letters, delete punctuation; keep word spaces. This hypothesizes preprocessing before encryption.'},
              {'id':'GREETING_L','text':letters,'length':len(letters),
               'rule':'Uppercase ASCII letters only; delete punctuation and all whitespace. Explicit plaintext-format hypothesis, not exact source encoding.'}]
    assert [r['length'] for r in variants]==[111,91]
    for r in variants:r['UTF8_sha256']=sha(r['text'].encode('utf-8'))
    save(OUT/'generated/CRIB_HYPOTHESES.json',{'source':pin(image),'source_excerpt_words':21,
         'source_excerpt_UTF8_sha256':sha(RAW.encode('utf-8')),'hypotheses':variants,
         'limits':'Not Eye plaintext. Public JPEG reproduction, not original PNG authentication; layout/normalization are declared assumptions. Exact raw punctuation unsupported by EN27/FI30 and not silently repaired.'})
    save(OUT/'SOURCE_RECEIPT.json',{
        'status':'PUBLIC_REPRODUCTION_VISUALLY_READ; ORIGINAL_PNG_UNLOCATED',
        'article':'https://dexter.xn--dpping-wxa.eu/blog/decrypting-noitas-files.html',
        'article_author':'Dexter Castor Dopping','article_published':'2020-09-18',
        'article_role':'First-person extraction account; not a verified Noita developer statement',
        'image':pin(image),'image_url':IMAGE_URL,'image_visual_inspection':'Root viewed the actual retrieved pixels before transcription',
        'inventory':pin(ROOT/INVENTORY),'union_paths':len(entries),'exact_basename_matches':len(hits),
        'archive_payload_reads':0,'source_excerpt_words':21,'source_excerpt_characters':len(RAW),
        'source_excerpt_UTF8_sha256':sha(RAW.encode('utf-8')),
        'hypotheses':[{k:r[k] for k in ('id','length','rule','UTF8_sha256')} for r in variants],
        'candidate_localpart':LOCALPART,'candidate_localpart_ASCII_bytes':16,
        'candidate_warning':'Public contact localpart is only a literal key candidate;16 bytes does not prove an AES/Eye key. No email/contact.',
        'new_cipher_trials':0,'eye_plaintext_or_key':False,
        'limits':'Exact filename absent in two indexed lawful caches; no renamed-file/global absence inference. Reproduction content corroborates the archive-greeting topic, not podcast voices/exact speech or individual authorship. No original-image byte identity or preferred Eye cipher established.'})
    save(OUT/'MANIFEST.json',{'artifacts':[pin(Path(__file__)),pin(OUT/'IMAGE_ACQUISITION.json'),pin(OUT/'SOURCE_RECEIPT.json')],
         'ignored':[pin(image),pin(OUT/'generated/VISUAL_PREFIX.json'),pin(OUT/'generated/CRIB_HYPOTHESES.json')],
         'regenerate':'Retrieve only the declared public image URL into generated/, visually read its first21 words/contact localpart, reconstruct VISUAL_PREFIX.json as checked by RAW, then run python scripts/archive_greeting_source.py in a fresh result directory. Original filenames/clock-bound research scope are retained; new research after deadline needs authorization.',
         'image_download':'Python urllib.request.urlopen(IMAGE_URL, timeout=25), limit3000000bytes, no cookies/auth; public image455955bytes/SHA256 recorded.'})
    print(json.dumps({'status':'SOURCE_IDENTIFIED_WITH_REPRODUCTION_LIMIT','exact_index_filename_matches':0,
                      'crib_lengths':[r['length'] for r in variants],'candidate_key_bytes':16,'actual_cipher_trials':0}))


if __name__=='__main__':
    main()
