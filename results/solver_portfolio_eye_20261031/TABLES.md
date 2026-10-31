|Method|Fresh started|Legal first classes|Useful first classes|
|---|---:|---:|---:|
|cadical195|6/6|0|0|
|kissat404|6/6|0|0|
|maplechrono|6/6|0|0|
|lingeling|6/6|0|0|
|cpsat|0/6|0|0|
|M6|6/6|0|0|

Method label: NO_METHOD_GAIN. Weight 0.

|Method|Packet|First CPU s|Glucose CPU s|CPU ratio test/Glucose|Native first conflicts test / Glucose|
|---|---:|---:|---:|---|---|
|cadical195|749200100|33.715001|28.930190000000003|exact 1.1653916203108239|50550 / 72336|
|cadical195|749200101|34.715802000000004|40.732328|exact 0.8522911334702009|49412 / 95913|
|cadical195|753100300|8.098354|10.852257999999999|exact 0.7462367739506378|937 / 11706|
|cadical195|753100301|21.041835|23.579736|exact 0.892369405662557|26836 / 55467|
|kissat404|749200100|23.271668000000002|28.930190000000003|exact 0.8044077138795148|None / 72336|
|kissat404|749200101|28.838010999999998|40.732328|exact 0.7079882839006894|None / 95913|
|kissat404|753100300|7.791921|10.852257999999999|exact 0.7179999775161999|None / 11706|
|kissat404|753100301|20.098128|23.579736|exact 0.8523474563073988|None / 55467|
|maplechrono|749200100|83.090968|28.930190000000003|exact 2.8721196784397196|130957 / 72336|
|maplechrono|749200101|100.828056|40.732328|exact 2.475381618256634|146663 / 95913|
|maplechrono|753100300|35.320936|10.852257999999999|exact 3.254708467122695|54613 / 11706|
|maplechrono|753100301|25.40643|23.579736|exact 1.0774688062665332|29815 / 55467|
|lingeling|749200100|None|28.930190000000003|lower 0.4429047994499863|None / 72336|
|lingeling|749200101|None|40.732328|lower 0.3114036349702379|None / 95913|
|lingeling|753100300|68.54023000000001|10.852257999999999|exact 6.315757513321192|19773 / 11706|
|lingeling|753100301|14.203954|23.579736|exact 0.602379687372242|2146 / 55467|
|M6|749200100|None|28.930190000000003|lower 0.2035433573025272|None / 72336|
|M6|749200101|None|40.732328|lower 0.14405925926944316|None / 95913|
|M6|753100300|61.371683|10.852257999999999|exact 5.655199406427676|None / 11706|
|M6|753100301|None|23.579736|lower 0.18162171111669778|None / 55467|

Native conflicts have backend-specific units and enter no gain or BEST calculation. CP-SAT with one worker is not its portfolio.

DOSES

|Packet|Backend / encoding|Status|Wall s|CPU s|Conflicts|Classes seen|Physical replay|G|G_r|Changed|
|---|---|---|---:|---:|---:|---:|---|---|---|---:|
|749200000|cadical195 / M1|REACHED|20.5262|20.4526|2360|1|True|77/137|77/128|60|
|749200000|cadical195 / M1|UNKNOWN|60.2265|59.9946|57087|0|True|—|—|—|
|749200000|kissat404 / M1|REACHED|21.1965|21.1168|None|1|True|1|1|0|
|749200000|kissat404 / M1|REACHED|35.5382|35.4245|None|1|True|55/137|53/128|82|
|749200000|maplechrono / M1|REACHED|20.3153|20.2564|1303|1|True|77/137|77/128|60|
|749200000|maplechrono / M1|UNKNOWN|60.1502|59.9581|34019|0|True|—|—|—|
|749200000|lingeling / M1|REACHED|24.8144|24.7318|1059|1|True|77/137|77/128|60|
|749200000|lingeling / M1|UNKNOWN|60.8542|60.6393|0|0|True|—|—|—|
|749200001|cadical195 / M1|REACHED|32.7571|32.6302|2518|1|True|1|1|0|
|749200001|cadical195 / M1|UNKNOWN|60.4865|60.325|24036|0|True|—|—|—|
|749200001|kissat404 / M1|REACHED|38.6069|38.5054|None|1|True|1|1|0|
|749200001|kissat404 / M1|UNKNOWN|60.8891|60.6675|None|0|True|—|—|—|
|749200001|maplechrono / M1|UNKNOWN|60.7857|60.5509|18018|0|True|—|—|—|
|749200001|maplechrono / M1|UNKNOWN|60.8946|60.6948|16012|0|True|—|—|—|
|749200001|lingeling / M1|REACHED|50.0225|49.8749|2415|1|True|1|1|0|
|749200001|lingeling / M1|UNKNOWN|60.177|60.0799|0|0|True|—|—|—|

EYE

|Packet|Backend / encoding|Status|Wall s|CPU s|Conflicts|Classes seen|Physical replay|G|G_r|Changed|
|---|---|---|---:|---:|---:|---:|---|---|---|---:|
|753500000|cadical195 / M1|UNKNOWN|240.22|238.917|377457|0|True|—|—|—|
|753500000|kissat404 / M1|UNKNOWN|241.211|239.903|None|0|True|—|—|—|
|753500000|maplechrono / M1|UNKNOWN|240.056|239.096|361260|0|True|—|—|—|
|753500000|lingeling / M1|UNKNOWN|240.728|239.759|0|0|True|—|—|—|
|753500000|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|
|753500001|cadical195 / M1|UNKNOWN|240.261|237.794|391395|0|True|—|—|—|
|753500001|kissat404 / M1|UNKNOWN|241.108|238.598|None|0|True|—|—|—|
|753500001|maplechrono / M1|UNKNOWN|240.591|238.786|357519|0|True|—|—|—|
|753500001|lingeling / M1|UNKNOWN|240.804|238.914|0|0|True|—|—|—|
|753500001|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|
|753500002|cadical195 / M1|UNKNOWN|240.305|237.869|362417|0|True|—|—|—|
|753500002|kissat404 / M1|UNKNOWN|241.159|238.799|None|0|True|—|—|—|
|753500002|maplechrono / M1|UNKNOWN|240.109|238.426|360258|0|True|—|—|—|
|753500002|lingeling / M1|UNKNOWN|240.707|239.002|0|0|True|—|—|—|
|753500002|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|
|753500003|cadical195 / M1|UNKNOWN|240.838|239.417|363493|0|True|—|—|—|
|753500003|kissat404 / M1|UNKNOWN|240.823|239.366|None|0|True|—|—|—|
|753500003|maplechrono / M1|UNKNOWN|240.395|237.704|405336|0|True|—|—|—|
|753500003|lingeling / M1|UNKNOWN|240.875|238.405|0|0|True|—|—|—|
|753500003|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|
|753500004|cadical195 / M1|UNKNOWN|240.103|237.767|369402|0|True|—|—|—|
|753500004|kissat404 / M1|UNKNOWN|240.265|237.853|None|0|True|—|—|—|
|753500004|maplechrono / M1|UNKNOWN|240.349|237.508|349333|0|True|—|—|—|
|753500004|lingeling / M1|UNKNOWN|240.053|237.294|0|0|True|—|—|—|
|753500004|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|
|753500005|cadical195 / M1|UNKNOWN|240.084|237.854|410491|0|True|—|—|—|
|753500005|kissat404 / M1|UNKNOWN|240.441|238.22|None|0|True|—|—|—|
|753500005|maplechrono / M1|UNKNOWN|240.243|238.365|399332|0|True|—|—|—|
|753500005|lingeling / M1|UNKNOWN|241.028|239.16|0|0|True|—|—|—|
|753500005|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|
|749200000|cadical195 / M1|UNKNOWN|240.299|238.251|390478|0|True|—|—|—|
|749200000|kissat404 / M1|UNKNOWN|241.037|239.014|None|0|True|—|—|—|
|749200000|maplechrono / M1|UNKNOWN|240.399|239.31|359295|0|True|—|—|—|
|749200000|lingeling / M1|UNKNOWN|240.111|239.003|0|0|True|—|—|—|
|749200000|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|
|749200001|cadical195 / M1|UNKNOWN|240.534|238.622|233239|0|True|—|—|—|
|749200001|kissat404 / M1|UNKNOWN|240.695|238.773|None|0|True|—|—|—|
|749200001|maplechrono / M1|UNKNOWN|240.224|238.177|203157|0|True|—|—|—|
|749200001|lingeling / M1|UNKNOWN|240.153|237.733|0|0|True|—|—|—|
|749200001|cpsat / M1|NOT_RUN|None|None|None|None|None|—|—|—|

M6_EYE

|Packet|Backend / encoding|Status|Wall s|CPU s|Conflicts|Classes seen|Physical replay|G|G_r|Changed|
|---|---|---|---:|---:|---:|---:|---|---|---|---:|
|753500000|kissat404 / M6|UNKNOWN|240.117|231.334|None|0|True|—|—|—|
|753500001|kissat404 / M6|UNKNOWN|241.194|232.417|None|0|True|—|—|—|
|753500002|kissat404 / M6|UNKNOWN|240.261|232.38|None|0|True|—|—|—|
|753500003|kissat404 / M6|UNKNOWN|240.568|232.699|None|0|True|—|—|—|
|753500004|kissat404 / M6|UNKNOWN|240.666|232.824|None|0|True|—|—|—|
|753500005|kissat404 / M6|UNKNOWN|240.978|233.099|None|0|True|—|—|—|

M6 versus BEST with M1, paired by packet:

|Packet|BEST M1 first CPU|M6 first CPU|M6/M1 CPU ratio|
|---|---:|---:|---|
|749200100|23.271668000000002|None|lower 0.2530350639240814|
|749200101|28.838010999999998|None|lower 0.20347689721042134|
|753100300|7.791921|61.371683|exact 7.87632253971774|
|753100301|20.098128|None|lower 0.2130841240537427|
