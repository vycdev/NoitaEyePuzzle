"""Write compact source classifications and hashes for step 1347's owned bulk."""
import hashlib
import json
import pathlib
import oa1347 as m

ROLES = {
 'email_mom.php':'Email website and bundled Swift mail transport/MIME code; message/encryption words describe mail.',
 'auto_tumblr.py':'Blog-post automation and its documentation.',
 'netposti.py':'Postal-service website helper; ordinary errors and service text.',
 'infinite_grid.cpp':'Spatial grid containers and coordinate/index utilities.',
 'license_add':'Adds licence notices to source files.',
 'Platformer-Problems':'Platformer and bundled UI/physics libraries; font glyph configuration and matrix-eye comments.',
 'uploadr.py':'Media-upload helper and documentation; no service was invoked.',
 'GameOf20':'Number-tile board-game rules and layout assets.',
 'MonteCarlo_NoMoreMoney':'Dice/card-game probability simulation; card draw/removal operations, not letter-selected deck actions.',
 'stb':'Upstream image/font/audio/hash utilities, including discard operations, fonts and a 64-symbol SHA1 display routine.',
 'juicy-breakout':'Breakout demonstration and graphics/UI controls; commit about eye size is artwork/UI.',
 'Box2D':'Upstream physics/graphics/docs; matrix eye(2), fonts, teapot vertices/normals and OpenGL constants.',
 'NordicPresentation':'Game/presentation effects and bundled poro/font source.',
 'rstblog':'Blog-generation framework and ordinary errors/documentation.',
 'slideshow_app':'Image slideshow and font metrics, including ordinary character id 83.',
 'NoMoreMoney':'Rules, counts and printable assets for a card/dice board game.',
 'devlogger':'Development screenshots/TODO/logging website; ordinary message/error code.',
 'gummiblog':'Blog/about/project/talk prose and site templates; no Eye instruction identified.',
 'ScoreTrack':'PNG score-track drawing and bundled TrueType font code.',
 'NoMoreSpace':'Board-game rules, problems and printable assets.',
 'card-creator':'Prototype card-game text plus PIL text/art/page layout. An Eye-named card supplies game mechanics, not a letter/deck encoder.',
 'ColdWar_CardGame':'Strategy card-game rules, card counts and printable assets.',
 'NoMoreMeat':'Board-game/card rules, counts and assets.',
 'poro':'Graphics/platform/network/serialization library. Noita logging macros are ordinary project integration; no Eye instruction.',
 'CardCreator':'Card-art printing/layout/viewing and random shuffle, not per-letter permutation selection.',
 'CombinatorialsAbstractGame':'Subset-sum enumeration for game design.',
 'qr_test':'Image-marker/card-image projection and bundled graphics/font code.',
 'CardBackGenerator':'Decorative card-back geometry, colours and font/graphics libraries.',
 'MemoBinTester':'Previously documented 52-card colour-triplet helper experiment; not a text-to-83-symbol encoder.',
}


def main():
    m.checkpoint('source_review_closeout_start')
    census=json.loads((m.OUT/'repository_census.json').read_text())['repositories']
    focus=json.loads((m.BULK/'review_focus.json').read_text())
    critical=[]
    for x in focus:
        if x['category'].startswith('table_') or x['category']=='line_block_83':
            critical.append({'repo':x['repo'],'paths':x['paths'],'category':x['category'],
                 'line':x['line'],'occurrences':len(x['locations']),'example':x['locations'][0],
                 'classification':'ordinary graphics namespace/function-body heuristic match' if x['category'].startswith('table_')
                                  else 'ordinary library documentation, graphics constants or teapot rendering data'})
    m.save('semantic_review.json',{
       'real_leads':0,'fixed_Eye_keys':0,'new_Eye_cribs':0,'Eye_trials':0,'readable_Eye_texts':0,
       'method':'Every eligible text version screened. Selected source lineages and deduplicated hits reviewed in context; not a manual reading of every line. No fitted Eye search.',
       'ordinary_repositories':[{'repo':r['repo'],'control':r['control'],'classification':'ordinary',
                                 'role':ROLES[r['repo'].split('/')[1]],'head':r['head']} for r in census],
       'critical_table_groups':critical,
       'dimension_supplement_review':'730 matches / 147 new text versions; zero in controls. All distinct contexts are stb SHA1 display buffers, Ogg/Vorbis page headers and a Box2D CSS font size. SHA1 display encoding has 64 symbols, not 83.',
       'literal_83_entry_tables_flagged':0,'literal_83_symbol_alphabets_flagged':0,
       'Eye_named_card':'card-creator/card_sets.py has a prototype game card titled Faster than the Eye. Its prose describes that card game; printing functions draw text/art using PIL. No Eye-puzzle or text-to-deck rule was identified.',
       'long_prose':'Ordinary rules, blog/documentation and licence paragraphs. No source attributes a retained block to Eye plaintext. No alignment or fitted test was attempted.',
       'commit_messages':'All 4,510 eligible commit messages screened separately. Eye/glyph hits concern fonts/artwork; card/shuffle hits concern their ordinary projects.',
       'limits':'Not an exclusion of obfuscated/unpublished encoders, erased/unadvertised/private history, binary-document prose or image-embedded text; no OCR or cloned code execution.'})
    refs={}
    for r in census:
        name=r['repo'].split('/')[1]
        refs[r['repo']]=(m.BULK/'repos'/(name+'.git.refs.txt')).read_text().splitlines()
    m.save('repository_refs.json',refs)
    paths=[]
    paths += [p for p in m.BULK.iterdir() if p.is_file() and p.name not in ('.gitignore','closeout.log')]
    paths += list((m.BULK/'history').rglob('*'))
    paths += list((m.BULK/'repos').glob('*.refs.txt'))
    for pack in (m.BULK/'repos').glob('*.git/objects/pack/*'):
        paths.append(pack)
    model=m.BULK/'cache/huggingface/hub/models--mlx-community--whisper-large-v3-turbo'
    if model.exists(): paths += list((model/'snapshots').rglob('*'))
    manifest=[]
    for path in sorted(set(paths)):
        if not path.is_file():continue
        digest=hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):
                digest.update(chunk)
        manifest.append({'path':str(path.relative_to(m.ROOT)),'bytes':path.stat().st_size,'sha256':digest.hexdigest()})
    m.save('bulk_manifest.json',{'files':manifest,'environment':'Installed-package versions in dependencies.txt; venv and duplicate installer/model caches intentionally not exhaustively hashed. Public model snapshot files, audio, logs, full per-version hit/manifests, commit messages, refs and clone packfiles are hashed.'})
    checkpoints=[json.loads(x) for x in (m.OUT/'checkpoints.jsonl').read_text().splitlines()]
    stage2=next(x['monotonic'] for x in checkpoints if x['stage']=='stage2_start')
    end=m.checkpoint('stage2_final_end',real_leads=0)
    scope=json.loads((m.OUT/'scope.json').read_text())
    m.save('closeout.json',{'source_work_end':end,'total_elapsed_s':end['monotonic']-scope['conservative_start_monotonic'],
             'stage2_elapsed_s':end['monotonic']-stage2,
             'minimum_observed_free_bytes':min(x['free_bytes'] for x in checkpoints+[end]),
             'Eye_reads_hashes_fits_trials':0,'new_Eye_facts':0,'new_cipher_SIGNAL':False,
             'own_research_helpers_finished':True,'pending_git_artifact_check_commit_push':True})


if __name__=='__main__':
    main()
