from pb1147_model import *
def bankmodel():
    clock('stage1_bankmodel_before');rows=[]
    for d in DESIGNS:
        B=bank(d['bank_recipe']);assert len(set(B))==27
        # A nonempty proper subset of prime Z83 has no nonzero translation
        # stabilizer: any nonzero translation has a single83cycle.
        assert [c for c in range(83) if {(x+c)%83 for x in B}==set(B)]==[0]
        for rung in ['R0','R1','R2']:
            Nname=1 if rung=='R0' else math.factorial(27) if rung=='R1' else math.factorial(83)//math.factorial(56)
            N=83**49*Nname;aliases=N//83 if rung=='R2' else N
            rows.append(dict(host=d['id'],rung=rung,mechanical_count=83**49,naming_count=Nname,N=N,mechanical_bits=math.log2(83**49),bank_bits=math.log2(Nname),total_bits=math.log2(N),alias_classes=aliases,alias_bits=math.log2(aliases),aliases_per_class=83 if rung=='R2' else 1,reach=27,bank_sites=list(B) if rung!='R2' else None))
    write(R/'BANKMODEL1147.json',dict(status='FROZEN_BEFORE_NEW_PLANTS',rows=rows,hosts=DESIGNS,rank_choice='Public A27alphabet rank0..26 in every rung, independent of bank site/order. This is exactly1143driven_phase. UnknownB[a]doesnotrenamea. Movingrankswithbankwoulddefineadifferentclockandisnotrun.',reason='Retainsliteral1143P_ECHO/P_PAIRclock;onlythepreviouslyfreebankbecomespaid.',all_text_alias_proof='The first49openingpositions expose each dialj independently. Equality of encoders on ALL named texts forces Bprime[a]+Kprime[j]=B[a]+K[j] for everya,j, hence Bprime=B+c,Kprime=K-c. Converselythistranslationpreserveseverylaterclockbecausepublicletterranksareunchanged. R0allowsc=0only. R1site-setisapropernonempty subsetofprimeZ83soonlyc=0stabilizesit. R2hasexactly83translations. Noletterpermutationisageneralall-named-textalias. Bankpermutationsthatproduceadifferentnamedtextononepacketarenot98percentrecoverycreditunlesstheplainaccuracyruleandliterallegalitybothpass.',gauge='R2productionsetsB[0]=0withKtranslated. Exhaustivetinycontrolsdisablegaugeandenumerateallrawkeys. Nooriginalkeyclaim.',reach_proof='Injective27sitebank, translationandbodychartbijection giveexactly27nextglyphsforeveryfixedkeyandlegalhistory. All49paid dials affectopeningclockj; noPRNGexpansion.',first_death_protocol=dict(samples=64,framing=L,seed_base=1147200000,r0_call_cap_seconds=20,r0_total_cap_seconds=24,unknown_call_cap_seconds=2,unknown_total_cap_seconds=4,first_query=1027,search='Exact binary prefix queries; first WALL stops and returns certified interval. COUNTGATEcallbacksuseframedpacketfromsameflatseed;emptyconditioningcachedandrepeatednotindependent.',band_rule='Empiricalmin/maxand2.5/97.5percentilesofexactdeaths;WALLseparate. EYE_SPECIFIConlyifall64deathsexactandEyeexactdeathstrictlyoutsidefullmin/max;otherwiseNO_EYE_SPECIFIC_CLAIM.',Eye_first_death_call_cap_seconds=180,Eye_first_death_total_cap_seconds=750)))

def reproduce():
    import pb1147_r0 as old
    clock('stage1_known_bank_before');seal=read(ROOT/'results/phasedrive_1143_20261106/GATE_INPUT_SEAL_DRIVE1143.json');expected={r['design']:r for r in read(ROOT/'results/phasedrive_1143_20261106/OWNER_GATE_DRIVE1143.json')['rows']};books={b['book']:b for b in read(ROOT/'results/phasedrive_1143_20261106/SOURCES1143.json')['books']};ns=dict(vars(old));defs(ROOT/'scripts/pd1143_drive_source.py',{'source'},ns);rows=[]
    for d in DESIGNS:
        for ent in [r for r in seal['entries'] if r['design']==d['id']]:
            inp=ROOT/ent['input']['path'];assert pin(inp)==ent['input'];ct=read(inp)['ciphertext'];o=solve(d,'R0',ct,seconds=9,r0_legacy=True);op=G/f'outputs/reproduce_{d["id"]}_{ent["kind"]}{ent["case"]}.json';write(op,o)
            record=dict(host=d['id'],kind=ent['kind'],case=ent['case'],input=pin(inp),output=pin(op),status=o['status'],seconds=o.get('seconds'))
            ex=next(r for r in expected[d['id']]['plants'] if r['case']==ent['case']) if ent['kind']=='plant' else None
            if ex:
                b=books[ent['book']];bp=ROOT/b['normalized']['path'];assert pin(bp)==b['normalized'];key=old.key_draw(d,ent['seed']);pt,prov=ns['source'](d,key,bp.read_text(),ent['seed']);assert old.literal(d,key,pt)==ct
                selected=copy.deepcopy(pt)
                for delta in ex['residuals']:selected[delta['body']][delta['clock']]=delta['selected']
                correct=sum(a==b for r,s in zip(pt,o.get('plaintext',[])) for a,b in zip(r,s));record.update(expected_correct=ex['correct'],actual_correct=correct,exact_selected_plaintext_matches=o.get('plaintext')==selected,literal_reencrypts=o['status']=='SAT' and literal(d,o['key'],o['plaintext'])==ct)
                record['pass']=o['status']=='SAT' and correct==ex['correct'] and record['exact_selected_plaintext_matches'] and record['literal_reencrypts']
            else:record['pass']=o['status']=='UNSAT'
            rows.append(record);print('R0_REPLAY',d['id'],ent['kind'],ent['case'],record['pass'],flush=True)
    ok=all(r['pass'] for r in rows);write(R/'KNOWN_BANK1147.json',dict(status='PASS' if ok else 'FAIL',rows=rows,regenerated_truth=True,old_answer_payload_reads=0,discrepancy_rule='AnyR0failurestopssolverarmsandgoestocloseout. Inputsealedhashesverified;expectedselectedplaintextisregeneratedtruthpluscommitted1143residualcertificate.'))
    clock('stage1_known_bank_complete',status=ok);return ok

def fetch():
    import urllib.request,unicodedata
    clock('stage1_sources_before');res=read(R/'RESERVATIONS1147.json');eligible=[];attempts=[];prior=set(read(G/'prior_metadata_hashes.json'))
    for bid in res['reserved_ids']:
        if len(eligible)==6:break
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        try:
            raw=urllib.request.urlopen(url,timeout=15).read();text=raw.decode('utf-8-sig');meta=text.split('*** START')[0];title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),'')
            if not re.search(r'Language:\s*English',meta,re.I) or re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH_OR_NON_PROSE',title=title));continue
            body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
            lines=[s for s in body.splitlines() if s.strip()];fraction=sum(len(s)>55 for s in lines)/max(1,len(lines));normalized=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
            if len(normalized)<30000 or fraction<.45:attempts.append(dict(book=bid,status='SHORT_OR_LOW_PROSE',characters=len(normalized),fraction=fraction));continue
            rp=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np=G/f'books/A27_{bid}.txt';np.write_text(normalized);assert pin(rp)['sha256'] not in prior and pin(np)['sha256'] not in prior
            eligible.append(dict(book=bid,title=title,url=url,characters=len(normalized),longline_fraction=fraction,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
        except Exception as e:
            attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)));print('FETCH_FAIL',bid,str(e),flush=True)
            if len(attempts)>=12 and not eligible:break
    res['used_ids']=[b['book'] for b in eligible];write(R/'RESERVATIONS1147.json',res);write(R/'SOURCES1147.json',dict(books=eligible,attempts=attempts,prior_hashes=len(prior),fresh_hashes=True,selection='First6reservedEnglishprose>=30000characterswith>.45longlinefraction;nooutcomeredraw. Books0/1pilot,2..5gate. PublicdomainGutenbergtext.'))
    clock('stage1_sources_complete',books=len(eligible));return len(eligible)==6

if __name__=='__main__':
    if sys.argv[1]=='bankmodel':bankmodel()
    elif sys.argv[1]=='reproduce':reproduce()
    elif sys.argv[1]=='fetch':fetch()
