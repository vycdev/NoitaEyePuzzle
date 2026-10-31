print('780_REPORT_POLISH_ENTRY', flush=True)
import faulthandler
faulthandler.enable()
import pathlib

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parents[1]

def main():
    path = ROOT / 'notes/SLIP_TWIN_TEXT_20261031.md'
    text = path.read_text()
    anchor = 'Pilot data and777 data are never pooled into the main.'
    assert text.count(anchor) == 1
    text = text.replace(anchor, 'Each primary has 2048 EN and 2048 FI trials; each own null has 768 of each. The literal first-1024 accepted-trial report-only prefix contains 518 EN and 506 FI after the global source drops. That split qualifies only this zero-weight first-trial census; it was not resampled after outcomes. Pilot data and 777 data are never pooled into the main.')
    anchor = 'Both forecasts are scored unchanged against the completed cohort means.'
    assert text.count(anchor) == 1
    text = text.replace(anchor, 'The lead’s S2 forecast of 76 is close to TW’s observed mean 76.2524; the recent-window kernel forecast of 101.297 overshoots it by 25.0449. TWS’s mean is 71.4436. Thus recent-eight-clock differences predict returns on the saved blocks, but this does not validate transferring their marginal kernel to changed text. Both forecasts are scored unchanged against the completed cohort means.')
    anchor = 'The three value-preserving no-value repairs are separately recorded:'
    assert text.count(anchor) == 1
    explanation = ('TWS passes all four pooled CMm5 comparisons. CANDIDATE fails because the Eye’s R=363 is below the within-corner central 95% interval [378,399] and Omega’s two-sided placement is .0187988, below the required .02. The Eye’s J and M are inside their within-corner intervals. The direct slip comparison is weaker: TWS versus TW CMm5 discordances are 176:142, p=.0320325, which does not pass .01. The TWS/R63 pooled corner advantage is concentrated in FI: counts are EN 81 versus 77 and FI 104 versus 59. Language splits qualify the pooled verdict without changing its frozen rule.\n\n'
                   'On fresh SB3L text, TWS has b=87.4064 (exact 95% median interval [86.8379,87.9749]), B15=1094/4096=26.71%, early/late medians 93.9817/80.2591 and slope −13.7658. TW has b=87.0274 and B15=1058/4096. The slip does not impose a large new flatness cost relative to TW under this source prior.\n\n')
    text = text.replace(anchor, explanation + anchor)
    text = text.replace('protected geometry and the changing source mixture account for the discontinuity rather than an independent uniform baseline.', 'the balanced decomposition below checks why this peak falls, rather than assuming a uniform baseline or shrinking protection.')
    # Presentation only: literal phrases, preserving identifiers, links, numbers and tables.
    replacements = {
        'owner’s98%':'owner’s 98%', 'pools1.':'pools set to 1.', 'uses-I-S-B':'uses -I -S -B',
        'the765-derived':'the 765-derived', 'uses--single-threaded--v8-pool-size=1':'uses --single-threaded --v8-pool-size=1',
        'running778/779':'running 778/779', 'and777’s':'and 777’s', 'is777’s':'is 777’s',
        'two41-cycles':'two 41-cycles', 'share**':'share **', 'alphabet30':'alphabet 30',
        'its41-site':'its 41-site', 'first27/30':'first 27/30', 'All128':'All 128',
        'historical777':'historical 777', 'regenerate16':'regenerate 16',
        'Unedited759,766,770,772,775 and777':'Unedited 759, 766, 770, 772, 775 and 777',
        'All12':'All 12', 'on40':'on 40', 'first256':'first 256', 'exactly128EN/128FI':'exactly 128 EN / 128 FI',
        'reproducing777’s45986':'reproducing 777’s 45986', 'gaps2–64':'gaps 2–64',
        '(O269,V295);552':'(O 269, V 295); 552', '(O261,V291)':'(O 261, V 291)',
        'raw564':'raw 564', 'is60/132':'is 60/132', 'gaps13–64':'gaps 13–64',
        'withoutS2':'without S2', 'is1184:147':'is 1184:147', 'CMm63:47':'CMm 63:47',
        'LCM35:5':'LCM 35:5', 'MF1273:184':'MF 1273:184', 'are5/12/9/17':'are 5/12/9/17',
        'has159':'has 159', 'and137':'and 137', 'has169':'has 169', 'bins4/13/26/42/33':'bins 4/13/26/42/33',
        'largest67':'largest 67', 'on654':'on 654', 'unedited775':'unedited 775',
        'are59/178':'are 59/178', 'supplied63/192':'supplied 63/192', 'settledSB3L':'settled SB3L',
        'R360/J111/M12/largest5':'R 360 / J 111 / M 12 / largest 5', 'un-settledBX':'unsettled BX',
        'largest7':'largest 7', 'frozen7':'frozen 7', 'with>12':'with >12',
        'exposed.107':'exposed .107', 'At5–12':'At 5–12', 'it is0.':'it is 0.',
        'preceding8':'preceding 8', 'returns17–32':'returns 17–32', 'loss**':'loss **',
        'versus0.':'versus 0.', 'with64EN/64FI':'with 64 EN / 64 FI', 'age4':'age 4',
        'the41-cycle':'the 41-cycle', 'permanent20-clock':'permanent 20-clock',
        'at14/23/24/25':'at 14/23/24/25', 'are2.688':'are 2.688', 'From24 to25':'From 24 to 25',
        'the1.586':'the 1.586', 'into−.654':'into −.654', 'from1.895':'from 1.895',
        'at23 to.980 at24 and.621 at25':'at 23 to .980 at 24 and .621 at 25',
        'is.770 at24 and.836 at25':'is .770 at 24 and .836 at 25',
        'bin5':'bin 5', 'is**':'is **', 'chance13.879518':'chance 13.879518',
        'Of6550':'Of 6550', 'initial256':'initial 256', 'nulls,4163':'nulls, 4163',
        'remaining2387':'remaining 2387', 'is1.308594':'is 1.308594',
        'median92.902':'median 92.902', 'medians104.642/82.145':'medians 104.642/82.145',
        'slope−20.038':'slope −20.038', 'inclusive|':'inclusive |',
        'from110.904':'from 110.904', 'leaving178/182':'leaving 178/182',
        'bins18/35/46/127/2':'bins 18/35/46/127/2', 'removes8':'removes 8',
        'and5 forced-run24':'and 5 forced-run24', 'largest5':'largest 5',
        '(largest18':'(largest 18', 'gap1/2':'gap 1/2', 'All512':'All 512',
        'reference0/3':'reference 0/3', 'has64':'has 64', 'of1.5%':'of 1.5%',
        'Pilot256':'Pilot 256', 'R63W2,64':'R63W2, 64', 'discordances50:18':'discordances 50:18',
        'discordances179:9':'discordances 179:9', 'exhaustive0..4096':'exhaustive 0..4096',
        'least7':'least 7', 'exact95':'exact 95%', 'is4000/4000':'is 4000/4000',
        'lag1–64':'lag 1–64', 'cuts8/12/16':'cuts 8/12/16', 'strictp<.01':'strict p<.01',
        'and50-digit':'and 50-digit', 'in[EXACT':'in [EXACT', 'S2-band2×2':'S2-band 2×2',
        'A256-balanced':'A 256-balanced', 'recent8':'recent 8', 'was4/12':'was 4/12',
        'bins7.169':'bins 7.169', 'was5.731':'was 5.731', 'in[PROJECTION':'in [PROJECTION',
        'original[freeze]':'original [freeze]', 'the4569-object':'the 4569-object',
        'by777':'by 777', 'q’s.40':'q’s .40', 'pinned777':'pinned 777',
        'original759':'original 759', 'recounts16':'recounts 16', ';8 balanced':'; 8 balanced',
        'and12 serialized':'and 12 serialized', 'The90-second':'The 90-second',
        'batches512':'batches 512', 'all**':'all **', 'in[CLOCK]':'in [CLOCK]',
        'final25minutes':'final 25 minutes', 'duplicate777':'duplicate 777',
        'recurrent41-clock':'recurrent 41-clock', 'source1, no-value0':'source 1, no-value 0',
        'source11, no-value0':'source 11, no-value 0',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = text.replace('Repairs: logic0, postcohort no-value3, formatting1.', 'Repairs: logic 0, postcohort no-value 3, formatting 1.')
    text = text.replace('the delivery budget receipt.', '[BUDGET_AUDIT](../results/slip_twin_text_20261031/BUDGET_AUDIT.json).')
    text = text.replace('with a compact streaming SHA256/size manifest and regeneration commands;', 'with a compact streaming [SHA256/size manifest](../results/slip_twin_text_20261031/GENERATED_MANIFEST.json) and [regeneration commands](../results/slip_twin_text_20261031/REPRODUCE.md);')
    path.write_text(text)
    print('REPORT_POLISH_DONE', flush=True)

if __name__ == '__main__':
    main()
