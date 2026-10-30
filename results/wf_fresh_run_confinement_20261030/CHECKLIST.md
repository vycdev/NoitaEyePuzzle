# Prospective step727 consumer checklist

Expected values and rejection receipts: CONTROLS.json and INSTRUMENTS.json. Complete before excluded pilot/main. Shared factory/discovery; own consumers. Sensitivity instruments are not natural rare-event power tests.

|Consumer|Expected fixture / genuine faulty implementation to reject|Receipt|
|---|---|---|
|codec/reset/no-double|Directdeck vs inverselocations; perbodyreset; omitreset/wrongorientation/repeatedoutput rejected|CONTROLS.json|
|passagefloor/discovery|length24,strength3,equality1/4 inclusive;23/2/highliteral rejected; literal discovery vs canonical onlegalcontrols|CONTROLS.json|
|graph|3+2components =>R5J2M3; shiftedjoins differ|CONTROLS.json|
|fivefloors|18/13/69/119/25 inclusive; eachminus1fails; omittedpredicate mutant differs|CONTROLS.json|
|joint/corner|UNKNOWN/conflicts/doublesfail;45/95,6/144,8/144inclusive; OR/wrongdenominator mutant differs|CONTROLS.json|
|Q/E|363/111/252inclusive; eachbelowfails; OR/E=Qmutants differ|CONTROLS.json|
|lag/opening/denominator|fork2,hits1,3;noopening/nofork/noreturn;wronglag0/2/opening/fixeddenominator onlegalpacket differ|CONTROLS.json|
|runhorizon/confinement|onepair13rest<=3pass;twopair13fail;elsewhereLmax4fail;lag65onlyfull;clippedboundary;inclusive8/13|CONTROLS.json|
|pair/rolejoin|preassigned512subset;missing/duplicate/swappedtrial/arm/wrongsubsetrejected|CONTROLS.json|
|intervals|k0n10upper1-.025**.1,k10mirror,n0undefined;allocatedcapbounds|CONTROLS.json|
|bootstrap|identicalarmzero,stratasizes;nearestrankendpointties;wrongendpoint/roleindependentsamplingrejected|INSTRUMENTS.json|
|JSON/Markdown|actual2048/512zeroandcoherentstructural/map/returneffectrows;everyfield/intervalindependentlyrebuilt;corruptedJSON/Markdownrejected|INSTRUMENTS.json|

Main audit/replay IDs fixed in ALLOCATION.json. Record wiring failures separately; unresolved numerical mismatch stops FAILED_CONTROL. Fix requires all affected controls rerun.

The real reporting fixture includes a different book-window start in every block. Stable book ID and language must give exactly18 main strata and9 all-null pilot strata; changing the actual consumer to use full per-window metadata must reject. Every nonzero planted contrast must have a nondegenerate interval containing its point. Actual literal discovery, horizon, pair-selection, interval and endpoint faults also run. Receipts: [CONTROLS.json](CONTROLS.json), [INSTRUMENTS.json](INSTRUMENTS.json), [INSTRUMENT_DEFINITIONS.json](INSTRUMENT_DEFINITIONS.json); preserved restarts: [BOOK_IDENTITY_RESTART.json](BOOK_IDENTITY_RESTART.json), [CONSUMER_WIRING_RESTART.json](CONSUMER_WIRING_RESTART.json).
