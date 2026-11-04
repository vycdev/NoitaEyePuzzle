# FrozenARITH EYE_RUN

{
  "branch": "ARITH",
  "priors": [
    "QW",
    "TD",
    "RJ",
    "LR",
    "GJ",
    "QR"
  ],
  "orders": 720,
  "geo_sha256": "364de0f3b377c3ed924b9597c03fd20ea6fdcc1ebe99a0304c64fcd2b8ddd8c8",
  "rotations": false,
  "domains": {
    "QW": 406726560,
    "TD": 406726560,
    "RJ": 406726560,
    "LR": 406726560,
    "GJ": 406726560,
    "QR": 406726560
  },
  "alphabet": {
    "QW": 27,
    "TD": 27,
    "RJ": 30,
    "LR": 27,
    "GJ": 27,
    "QR": 30
  },
  "alphabet_strings": {
    "A27": "abcdefghijklmnopqrstuvwxyz ",
    "A30": "abcdefghijklmnopqrstuvwxyz\u00e4\u00f6\u00e5 "
  },
  "workers": 1,
  "cap_seconds": 1200,
  "selection": "Minimum(orderID,keyword) forA30; minimum(orderID,m,q,b) forARITH. No crib/LM/corpus scoring.",
  "model": "GEOreplaces996numeric naming: scalarstate x startsq and updates x+=m*step(a)mod83 before emitGEOorder[x]+b mod83; m1..82,q/b0..82. QW squares,TDtriangular,RJreciprocal,LRlinear,GJGray+1,QRdiscrete-log subgroup steps;QRindependentphysicalcheck multiplies inF167. Originalcubic/reciprocal/LFSR/bit-reversal/residue-rank outputnamings are replaced, not composed. No arbitrary names.",
  "framing": "Pinned933, all1027values after droppingoriginalc0, per-bodyreset, no crib. Verbatim991sourcewith18copied34-character passages and36checkedopeningforks.",
  "gate": "At least3of4fresh plants>=98%correct with every residual certifiedciphertext-equivalent by complete legal-key physicalreencryption ofbothtexts; uniqueplaintext mustbeexact. All4matchednulls exhaustiveempty. Alloutputssealedbeforeanswers. CapsUNKNOWN. No retry or regrade.",
  "pilot": "Two developmentplants exact or>=98%with exactequivalencecertificate; bothmatchednullsempty. CLruns only full-domainprice<1800single-worker seconds.",
  "source": {
    "A27": {
      "all_books_frozen_before_gate_generation": true,
      "gate_books": [
        {
          "book": 48001,
          "characters": 119008,
          "collapsed_sha256": "1693e47b000da2f363239d49ab3f515d0e72a7312959323cdc1ff2905063e720",
          "language": "English",
          "normalized_sha256": "8027f5177c0847bcc1c79ca6780e7f7b8f92f2274027782f21606410dc39a46d",
          "raw_sha256": "78484845af07dbf8fe5ffcc8d6fbf70017e6468d73349f46254074bc84209976",
          "title": "The Juvenile Lavater; or, A Familiar Explanation of the Passions of Le Brun",
          "url": "https://www.gutenberg.org/cache/epub/48001/pg48001.txt"
        },
        {
          "book": 48002,
          "characters": 198895,
          "collapsed_sha256": "001f449245945d9526ce0f204533fefc56f3fde10617d903df0455cc3ad32f0d",
          "language": "English",
          "normalized_sha256": "6f728a21de13804995cea9249bbebdce6d5979ab2499359877503fe65a14ccb2",
          "raw_sha256": "c5f0a2bd0e45836577dcf3e0e0f51bca6a5981648b5e120c61ad91cd19e58a11",
          "title": "Aristotle",
          "url": "https://www.gutenberg.org/cache/epub/48002/pg48002.txt"
        },
        {
          "book": 48003,
          "characters": 82870,
          "collapsed_sha256": "8c622a60564c686e57d2e327bc86d7b181702767613b2a0c77549c2124f9f523",
          "language": "English",
          "normalized_sha256": "71760f12a0f9ee62bbcc472c1d800b93c184ccf5bee7adc2df7349d9ae67502f",
          "raw_sha256": "81e0acab3e3ae427ce36fb90196b2fa66978f8698cfbdb79ae4f518eec5352e5",
          "title": "A road-book to old Chelsea",
          "url": "https://www.gutenberg.org/cache/epub/48003/pg48003.txt"
        },
        {
          "book": 48007,
          "characters": 60905,
          "collapsed_sha256": "0c4dcdce6e553eb4e2ff608de36b57fcda15f5706dc0d5708cddd3537f52dca6",
          "language": "English",
          "normalized_sha256": "17eba2436992cc39978c87599406ffbc138ed50e51a214e708cb5b82f6aa0911",
          "raw_sha256": "1e8629524f2c46ac3be832201d24eead7041563a4bf39e6149c3687a33c3c90d",
          "title": "Rustic Chivalry (Cavalleria Rusticana): Melodrama in One Act",
          "url": "https://www.gutenberg.org/cache/epub/48007/pg48007.txt"
        }
      ],
      "metadata_files": [
        {
          "path": "results/a30_free_naming_993_20261104/FREEZE993.json",
          "sha256": "651e7b441505b2d89fe83216ea6c38c486a420c3aba149c17a7b471366315965"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FREEZE_PUSHED993.json",
          "sha256": "4460e1a6c8978608bbcc794392020389c8eb081222227a39bbb595af8bf806d3"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FRESHNESS993.json",
          "sha256": "f97e09df9b5e9134673fc1ad60a5d4a987aee0588507af08ddd46c880f73d7d4"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FRESHNESS_CLOSE993.json",
          "sha256": "816e61438a239193dcfa61b06dc7a096a19760cab428caba052189b31b67c138"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FRESHNESS_PRE_EYE993.json",
          "sha256": "816e61438a239193dcfa61b06dc7a096a19760cab428caba052189b31b67c138"
        },
        {
          "path": "results/a30_free_naming_993_20261104/LADDER_FREEZE993.json",
          "sha256": "02db1b6efb438df21caf091c298d362ab23f64c79c380d5d25520efe6c24df50"
        },
        {
          "path": "results/alphabet2_969_20261103/COVERAGE_FREEZE.json",
          "sha256": "d4f8e1eb82a649703740c420a27f2eeb43b0255d6e7ce7d60bdfe6a7e73b8c3a"
        },
        {
          "path": "results/alphabet2_969_20261103/COVERAGE_FREEZE_ABORTED_SLOW_VERIFIER.json",
          "sha256": "bab8ad568a28f8fe3b66c497a90d0851ca3d60debb6e2027ce9a6f7a494496cd"
        },
        {
          "path": "results/alphabet2_969_20261103/COVERAGE_FREEZE_ABORTED_V2.json",
          "sha256": "2ed4945cf09d6048066edccb0706bd9745dbdb875e69e48dfe43f3a996a57930"
        },
        {
          "path": "results/alphabet2_969_20261103/CROSS_A30_FREEZE.json",
          "sha256": "6b663a4b9aa5d69a861f6d0e25c391bbb754ce89df26416f72b484217d0e5a11"
        },
        {
          "path": "results/alphabet2_969_20261103/EYE_HOLD_FREEZE.json",
          "sha256": "371168b7c2af84ea5c17c2fc188498ccebc7b272b0d866b87855a687d3266117"
        },
        {
          "path": "results/alphabet2_969_20261103/FRESHNESS_FINAL.json",
          "sha256": "a0e5b9a131ed59813b21a9cf1b71ef5b27ffae38742b5b63ed4e2db153dc09bd"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B2_A26.json",
          "sha256": "0096842c297602ec277c5b538f6aa87e14edb2c868c81734578a060cb07bc0d4"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B2_A29.json",
          "sha256": "0c23250812d6f2382e2f6f7457694375960e12a852d750948ae290803485da9f"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B2_A30P.json",
          "sha256": "ba961355493133ff955c5f91c67affa342ed14e29524edcea69d8257e8c25722"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B3_A26.json",
          "sha256": "15f9e3893e3b515b3de2165d901cd34d2e46da33d7aa6332b2b05deba7da9e12"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B3_A29.json",
          "sha256": "96407f3b35b3a641bf59bd9090e0c0f1ccfab6e7e0180f50b852bdf5ed769b7a"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B3_A30P.json",
          "sha256": "e6119ce2f8e2722127e39d65f0b339983e44664004f0c6f52b04c7c845359e63"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H2_A26.json",
          "sha256": "fe0e0eae0095fad826b928f44ab7b0683166f8c425c1dd754d5016746b6b29f5"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H2_A29.json",
          "sha256": "7c1a1e5608ab23f37385be55ed7d6f7309eeaf9df7db4abfafbed79efc02877a"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H2_A30P.json",
          "sha256": "0bd6904ffeb96cfc4fbf378817e7b869acf1d99c67842b994eac47154561c15f"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H3_A26.json",
          "sha256": "f58dbeb727795abffeeb1d7ed38781454c8affb376497668d7219884fcf0ab78"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H3_A29.json",
          "sha256": "4d747bf75b6e60b1328e8df1b263696f769f359177fa7fc01f3572b9e8d7dfcb"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H3_A30P.json",
          "sha256": "435c0035f2de528908399e7d7fefe9cb5d47d50801e556f6dcba4d4634c309eb"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K1_A26.json",
          "sha256": "5e100dcb0e1195b2ae3eb554d5dcef51eacdcb14597e90f2bcc701e8db6e658d"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K1_A29.json",
          "sha256": "b3ac7c6466be349ed6764f7260ae31b63b4130f1ee89f13f455989f3308698fd"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K1_A30P.json",
          "sha256": "42013e56081208765fb6da2385fe248423dca8f10d534ed298f6b73946217314"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K2_A26.json",
          "sha256": "054cfb75b361c0ebc86fc21e05c120825bf0286f097f474a5f1fe57fe83783ef"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K2_A29.json",
          "sha256": "ae0026fc10fbb3b7af168ae2f3ea9e2c476901e96939829c82bcd98a025a8646"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K2_A30P.json",
          "sha256": "0586f41c35ab9d6cf9d90fa2e65e99dc6baff8364a67acea99e1f91b773cae69"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_L1_A26.json",
          "sha256": "cc0c19c93cbf48fd426dea69ce68b335d387d3344b8d6ae036de9cb13d719bff"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_L1_A29.json",
          "sha256": "43136544ccd0b6cc9d27f4a53b9e0941a8dbc79ba324ad0e2106f8c4ac43f3b8"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_L1_A30P.json",
          "sha256": "072341fb5d89e70f4ccd9fb9ba49f0451db7e7bf79cca25a84d0d4743efd039a"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R1_A26.json",
          "sha256": "8bd1e6d515234352bc81d48e09cf96a55fdc84228e9baaff60c26cd49c1abdc8"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R1_A29.json",
          "sha256": "30e8c939213f524e575d5da440395d52757f15efbb92a123f53ef7e5742e7f82"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R1_A30P.json",
          "sha256": "fd021a8886ee401ce2f2ddfc10482e63beba65fd73756eacd2a8160a017d90a9"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R2_A26.json",
          "sha256": "8d5f5edc7205c306a030d436b9a5c196ce9060de09cdf81d3bbfb3902374bdd3"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R2_A29.json",
          "sha256": "3359dd3e9df7d072f3b54356367b4295e6b20f120ce5ee879f2a86f0a4be9e13"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R2_A30P.json",
          "sha256": "d9027cfe4bbb131ff6e4fc0b7defb6d88c9f96d5588e4f5e54e79943f816bf57"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_T1_A26.json",
          "sha256": "4e069277b460bc4c2a87d30210076ae9da01b69b7699bf904463b4dd4a9f9f72"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_T1_A29.json",
          "sha256": "a85994f6e12d844ddf5576bee5e132009a27db364e5ac2009bf0eb4efc9f6967"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_T1_A30P.json",
          "sha256": "d8242d4eec5109d70ae8121db3b1a855df95a28b1668ed9caa0b6ed0c9e9dc11"
        },
        {
          "path": "results/alphabet2_969_20261103/MISMATCH_M62_FREEZE.json",
          "sha256": "adfbcfe9824898b64528cc89676c63553dd884fe8da860ede1179817ef4efbff"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B2_A26.json",
          "sha256": "6c79e2f29e94d27bd5b4f93a3cb87c3b41751bf473e2df281f9b5e5a663f5a15"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B2_A29.json",
          "sha256": "eecd08d377ef3a6a1487351ae8516819de67c582908d5c603ab9389ce7ff780c"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B2_A30P.json",
          "sha256": "3b63234d966eabb056b496266a6656c1b12ce81d8d2eb9a5411c46cc0a62c348"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B3_A26.json",
          "sha256": "daf0ba5f109dfa5026150a09a50dc13f122f942818909a7645f8cf07f0f3a528"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B3_A29.json",
          "sha256": "dd918c2fccbe99a508331b13d768f63816ae48187b9b40f73e80d77a64025b9d"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B3_A30P.json",
          "sha256": "3446bae776c84ab9f487292685580f44648676fa7e83dbe5083979cd3da49641"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H2_A26.json",
          "sha256": "c6d09a2f50dfda7dc40fb6301bc8bcf9b9c332933dbbcaedb8b07e37e69357c5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H2_A29.json",
          "sha256": "0c44fa87ad90ad32b3c8b317b5637d0efaec35b44dc351bf7ed6779066798b74"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H2_A30P.json",
          "sha256": "942cfcd67ddc5274ac4975ad006d1ab8453fc2de96744f03a96a586d3c906fac"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H3_A26.json",
          "sha256": "82a8a5328855ff8a340cd11720175d4481dfebed8ac06810d3f48ac27537a3e5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H3_A29.json",
          "sha256": "0e1e96723a67e8623535177bac16594c1a959843e47018a62a0d1b222b4df04d"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H3_A30P.json",
          "sha256": "eedfc48c494c15d414e3ecba25ea165b5bdf6726de2841f1a9e3879e167d0745"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K1_A26.json",
          "sha256": "f4d368b977ef993370c59d779447c6196533adc78191d5ae19d883b436ecde04"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K1_A29.json",
          "sha256": "f1af3507ce63902d87fb7b5e34ee0fad86322ba907f521d436cf5874b2e5b545"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K1_A30P.json",
          "sha256": "efbc48ee01325afdb18716ba9ab0919c1f4caafe6ad5acbd60c7f2ed418e20c6"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K2_A26.json",
          "sha256": "224d0c5cc2a9e33b57333f33f73674154aa3945b47b0a19945a3d61f871763f5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K2_A29.json",
          "sha256": "e6193aa11d639638ac0282d67d274997162c51bf59bc179793ce880d0ffa4979"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K2_A30P.json",
          "sha256": "3ce177b8664e4f94ff5906e0f06b95210d148d4a848082ad5017974bb59d184c"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_L1_A26.json",
          "sha256": "13886ab5ed71653d8ec5a8a0659415842027b6554cf87b941e5f0f7c8a6d4b74"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_L1_A29.json",
          "sha256": "ff7e96e1b609017d85621c9709233617c55add4a57f7c974183704132c7681db"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_L1_A30P.json",
          "sha256": "d6d4a1a131da894204c82c72a5a1a9326b4830dfec6283efc1298086ca9c47cd"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R1_A26.json",
          "sha256": "65e19b7a6afc3a01e32dd30fa937fb56168cd2ac1d48abfacec020735188acf5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R1_A29.json",
          "sha256": "f58019f71e3b9de4a5534cb340e8f47a80058e98ca2c26216a59e12783397d16"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R1_A30P.json",
          "sha256": "625c418c84c94328f2dd2ebf9d1a2fac64bdc8b0a72cde6ea629fc12445053d5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R2_A26.json",
          "sha256": "a4f356e1fbfbd1fa38600b89fecab23143e31cf5eb78daaca739394369a91c15"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R2_A29.json",
          "sha256": "d35365e3db7b5069cdc8745378fdcbcc8a3216c6b65a044750ea823e8aec0e17"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R2_A30P.json",
          "sha256": "1d0ae26b598c72d296a1aecab7d5c09dc431f2fec9f96f13b5fa45796916f000"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_T1_A26.json",
          "sha256": "02d74511d42bc64a770f1a0368c84199552dbddc31778367498eea3e887dd146"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_T1_A29.json",
          "sha256": "135781177f76aadf8abd0a4520b74b78fbcb30942a91660b7991fefb1176c02d"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_T1_A30P.json",
          "sha256": "566acacccd32058ea941f937fde7b2ecb4e81bef73001294595b899ed628118e"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCES.json",
          "sha256": "c792a6f28ff10b53775e4b1bd0302cd57b61b5998a76f33c0a004add1d1b9f29"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_CONSTRUCTION.json",
          "sha256": "e8761ae174928fdeb7712b8a129b2202293a337ceba9424f14194b2bd28bdc33"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_CONSTRUCTION_FREEZE.json",
          "sha256": "7cde235e513cbcd3908149c7f6f99d7dd6a929edc235543d92290dd2249a9b6a"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_CONSTRUCTION_FREEZE_ABORTED_SEAM.json",
          "sha256": "025db1a7da388cdf3981d0014ce5c67c2c0dac68d97cc18a57c468fa092a85dc"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_FREEZE.json",
          "sha256": "de110d6203ce475acb214ffb947a98becea234963edc4bdcfa80201b1c922394"
        },
        {
          "path": "results/alphabet3_971_20261103/EYE_FREEZE971.json",
          "sha256": "168fe877df2cdc060c389ce367a80a3c7d41c436453aad162dd672513dfc2ad5"
        },
        {
          "path": "results/alphabet3_971_20261103/FRESHNESS971.json",
          "sha256": "609652162d5210182b795cc0300896daaa5a4656aa6762d87cc5668b70729158"
        },
        {
          "path": "results/alphabet3_971_20261103/FRESHNESS_WINDOW_RECOUNT.json",
          "sha256": "b044a916b878b96a33f8e9751513e87fa1a2a7ff14a0d7285ee10a316ea28b4a"
        },
        {
          "path": "results/alphabet3_971_20261103/K1A29_GATE_FREEZE.json",
          "sha256": "a9b899cb48e1e5830aaadbfce2fddaa33cddd9b2f470704564f748054001ce56"
        },
        {
          "path": "results/alphabet3_971_20261103/K1A29_SOURCES.json",
          "sha256": "63b8c0fe97ceaa38e9c05eaf71427d96f38bec51a7c68b855306ee59921ce833"
        },
        {
          "path": "results/alphabet3_971_20261103/K1A29_SOURCE_FREEZE.json",
          "sha256": "b9d3e03e847abe71638876d773bd49c4aa8ac537aa44b1414c590f2ec85480c9"
        },
        {
          "path": "results/alphabet_967_20261103/COST_FREEZE.json",
          "sha256": "930959bf62b62cd61f41cb35383ff99eeeebe98a839b3def4d8b61f8bc70e8b4"
        },
        {
          "path": "results/alphabet_967_20261103/EYE_FREEZE967.json",
          "sha256": "18b68b5a1a01fdff3a2bd45090161cb5c0f4a956f521b8d881a2ce3d405133e1"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_PN_A30P.json",
          "sha256": "7100c00b2b425115e5fc907f0d968a77fe340d98830ac683f583b761b0e36680"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V1_A26.json",
          "sha256": "13b7dacd358da40d257d07758fb396577d3c4c9d00fbfe2fc745466a638662e0"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V1_A29.json",
          "sha256": "0cd651df3fe4bfab654dd77de98da0e925339d25bb03ffabe3438c20c1e28074"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V1_A30P.json",
          "sha256": "57d9a95c691e1cf8dc5dcc7efba7e22b6c513330ac4e3c8c00f9fa739eb03466"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V2_A26.json",
          "sha256": "e3bd1d67d7c2760b38d7fd1e23f8f463bc5073b629e48a57eceb453853e4ded3"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V2_A29.json",
          "sha256": "ab8c37744e808e82692f7cafefa4b8cb02e365710ca4fbc6faa853ba1b3faf2c"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V2_A30P.json",
          "sha256": "b9ee163b91b6b44378bfed355d71a34c86aad51784ebe0a42bd7f5d4d6a5e1b8"
        },
        {
          "path": "results/alphabet_967_20261103/MISMATCH_FREEZE.json",
          "sha256": "9d137b3831c4d54605aeeb7acf91578b63ac89b712234a0bedd848f726ba90c4"
        },
        {
          "path": "results/alphabet_967_20261103/MISMATCH_FREEZE_ABORTED_ABI.json",
          "sha256": "3c36c083991f7478f214baef7b806a1d75b38bf647c124bc8ad5173db9891b5b"
        },
        {
          "path": "results/alphabet_967_20261103/MISMATCH_FRESH_FREEZE.json",
          "sha256": "13086e8be83654a8b2f15481112b27666bb4d23c0efbfb21ffc439ac66a8ef78"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_DG_A26.json",
          "sha256": "a36d731459845107f7dad4101ecc365c9af36ba2aa4979e203c3f69f9696a29b"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_DG_A29.json",
          "sha256": "3b24810bfa814ee5718fec4eedab2023adf23d749690029d8ffed95d27aec942"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_DG_A30P.json",
          "sha256": "ff27d0e53e76f06927f5a6554a8f0e2591fba75282a7eb795a6d45299eea150e"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_PN_A30P.json",
          "sha256": "7ae670ef84a2c49af32e6bafc2de2aa5b2fe540769eab271baa2da3bd30406a6"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_R1_A26.json",
          "sha256": "dce56323e0cd2cb0f296e2a03a56d8b7d8b8a9fef7f04f85e1e969a7d2432ceb"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_R1_A29.json",
          "sha256": "d4795755e13e041f66cdd7b0770f131b6b97d9bd64bda6b339447ba8868fc0aa"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V1_A26.json",
          "sha256": "c6cf4a576d73f494cb024eb21d6ccfb04a8263917ea14124787170d00494fc36"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V1_A29.json",
          "sha256": "43687fd4cd36aee4839ca286521379978bfb34318c12304e76e4697af6d709cd"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V1_A30P.json",
          "sha256": "97f0d0b0aa311c0f0caaa81f84d6012ebe8dc25ba3fdf77718bed7bb6062df66"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V2_A26.json",
          "sha256": "25abd1be935f9d3f63e1fcc2ba33b92d0ea3032a1f376b13c933c5c0dc17d04a"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V2_A29.json",
          "sha256": "543058d87b720587637bb93e680f627793d69e97571d76d780d1ba02ab0db4b1"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V2_A30P.json",
          "sha256": "0a9324eed7b9a990417b684972136174c996724f090bb112c32ae42a720cadd5"
        },
        {
          "path": "results/alphabet_967_20261103/SHORT_COST_FREEZE.json",
          "sha256": "4f40360f584e6945618433fd8ca3e85badeadd8eed4bb7234c0d3c2f32c7a5a1"
        },
        {
          "path": "results/alphabet_967_20261103/SHORT_COST_FREEZE_ABORTED_COPY_PRECHECK.json",
          "sha256": "f244f3c6bdb5eed6b15f4c1dc228702d3fc2eaefbaa0f4ecf7d2215c18511d6b"
        },
        {
          "path": "results/alphabet_967_20261103/SOURCES.json",
          "sha256": "15f14014639b99ef636352ea3d021ae5bf83d8972941d500ae1bbad8eeb7bce2"
        },
        {
          "path": "results/alphabet_967_20261103/SOURCE_FREEZE.json",
          "sha256": "a3a292f81de656b22f78de1daa934301ed2c411c9ec8e05f093119cbe64cfe51"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/ARCH_FREEZE992.json",
          "sha256": "1f7d008ce007849a9ce2e3291b4fdd672d3a4f214fe2bf767b6f45aba8a7db02"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/FREEZE_PUSHED992.json",
          "sha256": "0072b72b8af6b842f8c60f7189e214d96ac9f867fa40f38cfd1c5e50cd640fcf"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/GATE_REPLAY_FREEZE992.json",
          "sha256": "9193f5e5a9a00ab29bf268942367329bd9d8c27b9aa3ead62a327a03901b68f0"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/REPLAY_FREEZE992.json",
          "sha256": "9c5362f2c26e36d48225a6ec1a43c651d870f7b66f7806e811017ee90c037ea6"
        },
        {
          "path": "results/cl_lookahead_988_20261104/DEVELOPMENT_FREEZE988.json",
          "sha256": "ab5913c7521fac67d09df4e1743bff9de1ed6d7952789428b1fa060f1fa131ae"
        },
        {
          "path": "results/cl_lookahead_988_20261104/FALLBACK_FREEZE988.json",
          "sha256": "3dc311bc98962b866c265df5ce39c4898462d1bfdd61317c163fd828c1e9fb54"
        },
        {
          "path": "results/cl_lookahead_988_20261104/GENERATOR_SOURCE_IDENTITY988.json",
          "sha256": "8857c0829efd896830b658837cdd08108ced6e1e73d7ee501ea01fa8347d108d"
        },
        {
          "path": "results/crib_drag_985_20261103/PILOT_FREEZE985.json",
          "sha256": "2a2e29ee981a2e20a7cf237e2c272d53d04df54b16ea40b3618d502ec8bbd8d4"
        },
        {
          "path": "results/crib_drag_985_20261103/RESOURCE_EXCEPTION985.json",
          "sha256": "4a904b3277447576b680c09ecebcc2c1d9122c067e77190bc7bbdb2c1e911ee8"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961.json",
          "sha256": "25c3bcbc3547b4f29ce881b19a02492ffd8fd1264ec3fea958c49ee563a0649f"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH0.json",
          "sha256": "c4077fc4a9f9c4f2b1855360269be8bafc8a531a6cd98b35920df3e4f2332a70"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH1.json",
          "sha256": "e8b03a310367eca7d682d61d31edeb290020e27d60e1e2e25fd1f0f471f4f7b3"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH2.json",
          "sha256": "94f4e3a8f81256bb13db5e4d7adcb61f9ba9215dd5c705956433fcf824b2c8f6"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH3.json",
          "sha256": "deafc58dbe2f377d03db874be400994e20c4ffd2a314df368a7ef5b9a7f68f36"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH4.json",
          "sha256": "d28ae35f14f804bb72555d701d7ad71ab7fecd5a153e78c1b276b867bf4c6217"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH5.json",
          "sha256": "6b3162d2779cf17a1f92d3789f9e07c4216a33793cf81fde543c92f78b0fd588"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH6.json",
          "sha256": "e0468c47538e94a26dbcd7dbfb201b1fb8c037baaa53b4726e1cac789a971048"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH7.json",
          "sha256": "d01203dcd0dafc10b1544fcbedccc641af01a76a1b0c3c97d4a72d5c4ae34914"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH8.json",
          "sha256": "119e2a43f1f46f6c14a7cb4f300ce82c41cefcb68ac24f558f9ae4869464d7eb"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH9.json",
          "sha256": "25c3bcbc3547b4f29ce881b19a02492ffd8fd1264ec3fea958c49ee563a0649f"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2.json",
          "sha256": "d1594582950d85b0f422651f1c9dbca6fdc5194e31a5e21ef7e879f53a8955f4"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2_H3O1.json",
          "sha256": "1c13c2b5a087f6a221de85169baf777ffeb8239250e456b3c900587f5b4f9f93"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2_MORE.json",
          "sha256": "3f2c6716161953a2cbf0327133066751de3b7e814aa125ac823f24336880d7c4"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2_OWNER.json",
          "sha256": "da31c0f57734c3b18b605190b67f308d7d03ba690fd4832d3b2203165c2c19b7"
        },
        {
          "path": "results/deck_naming_961_20261103/PILOT_FREEZE.json",
          "sha256": "7eacf4ceb6a9045f048fa3f1df294a2789530900b1d173abd8569f170f9b6582"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES.json",
          "sha256": "991787c5a8bdea8537dc520aad82ead12bed6008e798006abe75e20f7c8cdab5"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES_R2.json",
          "sha256": "764cd2793b84367259d2dd972f77ad8805a483f2fa1811e5f032aef7b3a80857"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES_R2_VALIDATION.json",
          "sha256": "06e9f3e109fcfbf07c4ac9a94e35510a4b1415531f782fdbbfa6a04a24fdf838"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES_T2.json",
          "sha256": "008c2e549fa21348955e012020ea3848f2c8ca0798208548eabeabbe104fd033"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCE_FRESHNESS_ADDITIONAL_AUDIT.json",
          "sha256": "fe49d36f8b36b8c413bad99b6b6383144bbb92c3885a3bfbecaca4d290a3a350"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCE_FRESHNESS_HOLD.json",
          "sha256": "b65d20de0396fbe2960011db29f558507a8e29adafb9337e744c952c73c08244"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCE_REUSE_IMPACT.json",
          "sha256": "0d4dfb620f623c5dc5c4435f923c3503e472ab0dac32855046521b6a710e852c"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/EYE959_FREEZE.json",
          "sha256": "62140c925e808e287263be16d3c12d122223606a8b62d4e52569bb8ded00858a"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/GATE959_FREEZE.json",
          "sha256": "b2b4dc3e783d208eba6e744b27c25b22ab2b8fa48865986ee5094869c61eefa6"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/GATE_SOURCES.json",
          "sha256": "33af4e24a3d5a18641e5cc02056a58d944b182c8c27e22aa63d51ae30696f70d"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/REPLAY_FREEZE.json",
          "sha256": "f17a809fc4f4f81ecae357221d71616eae797e8945e92f0292f8e20104ec7242"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/SOURCE_FRESHNESS.json",
          "sha256": "112067f2f5b01ea31ffe431044e9b2c82311a4f6ea792f2f21f5a741e0907ee6"
        },
        {
          "path": "results/fn_beam_977_20261103/H_BOOK_LEAK_CHECK.json",
          "sha256": "902ebe575318ae6339e5b7bf4c55a626a71e7f739a5090e21c3d71e1cb6eb0f2"
        },
        {
          "path": "results/fn_beam_977_20261103/PILOT_FREEZE.json",
          "sha256": "40c38ff315e717e12be94eb7608cfad7048512469574c263cbbad5a102c91d14"
        },
        {
          "path": "results/fn_beam_977_20261103/RESOURCE_SUMMARY.json",
          "sha256": "e4c1b52bcc75be1d5163a2217275a2eead5878dc5fe11337953289da62a67b4f"
        },
        {
          "path": "results/fn_beam_977_20261103/SOURCE_FREEZE.json",
          "sha256": "3adadb2a5113368c381d5fea0c86232508a3a85d64bf2a9a079922663b6b066d"
        },
        {
          "path": "results/fn_obeam_979_20261103/PILOT_FREEZE.json",
          "sha256": "e05174b095cdd9e4c035585c5fb55d851a7ba596245494acfde96feeac5cffc5"
        },
        {
          "path": "results/fn_redteam_976_20261103/LADDER_FREEZE976.json",
          "sha256": "4b8b1f089e34e6497bc48e37af2085971162c07dee6f4c66d8e5a30aba138bef"
        },
        {
          "path": "results/fn_redteam_976_20261103/RUN_FREEZE.json",
          "sha256": "5ca10aeb5424bee4718ee21cba6797e244d7e0e228be6937146be24110b4c79f"
        },
        {
          "path": "results/free_naming_crib_972_20261103/LADDER_CONTROL_FREEZE.json",
          "sha256": "94af356701d4721dbf51bac8a75bf4c6399421ce22255e4f45e6ecb89afe29f0"
        },
        {
          "path": "results/free_naming_crib_972_20261103/PILOT_FREEZE.json",
          "sha256": "e240c6023eb4b1bc922be376f8f78001431ddd1fc712ec60a725e0496b92e6ea"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE991.json",
          "sha256": "8efe033cb48addfaa9cab7580a9d4133ca2abb569ca52a5cb0ed9f2b5a6967c8"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE991_V2.json",
          "sha256": "0d2348abb4c35447a3d798e072757d14fa77d6a8e4ac635b531f35bf6895b87a"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE_PUSHED991.json",
          "sha256": "1eadbc9b40d3c2be03f9ca5c335966eb9c292b218f5ff54376f2b81d092bab07"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE_PUSHED991_V2.json",
          "sha256": "c4b644193b795411602432fe566d05613f71c606a26f00461c42698aee295a77"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS991.json",
          "sha256": "6f283e8d2cca192006e4c45b6285c3ab2d52be1d2bc3a194dfc7533b6556ee21"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS991_V2.json",
          "sha256": "49a87862ad4dc5db723b62c29a6d4d3c265651add830c067d7cf4e90747417f9"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS_CLOSE991.json",
          "sha256": "3c8c9adaa178b9459bf768ffc164487b8cf9d0aedb4b17814d29ad5103f7ec50"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS_CLOSE991_V2.json",
          "sha256": "3c8c9adaa178b9459bf768ffc164487b8cf9d0aedb4b17814d29ad5103f7ec50"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS_PRE_GATE991.json",
          "sha256": "5007e57012024806c90630bd01653b76f867dbe5c5191fa5f842024a3fa5fe10"
        },
        {
          "path": "results/free_prior_menu_991_20261104/LADDER_FREEZE991.json",
          "sha256": "8b896e2f99888fdbe19905b52456259e4c1c7e65a4a3328f9f74eb3720e399ea"
        },
        {
          "path": "results/h3_a27_963_20261103/ADMISSION_freeze_and_eye.json",
          "sha256": "1b65f7e58fa6462df25d0f6e2c960ee60b7147539b466b6f8114ee838392bec5"
        },
        {
          "path": "results/h3_a27_963_20261103/BOOK_PINS.json",
          "sha256": "24751f17361ab26cf6eaf1dd3c5d61ebb2734906700f5dd7d959553695e75dc9"
        },
        {
          "path": "results/h3_a27_963_20261103/FREEZE_PUSHED.json",
          "sha256": "2d3b2ae0dd8061c2c13851aa38887666b6da3c37427f69858b5ec73c263f8cbd"
        },
        {
          "path": "results/h3_a27_963_20261103/FREEZE_PUSHED_H3.json",
          "sha256": "2d3b2ae0dd8061c2c13851aa38887666b6da3c37427f69858b5ec73c263f8cbd"
        },
        {
          "path": "results/joint_longrun_962_20261103/BOOKS.json",
          "sha256": "550627467ab8afb092aebec98b9025aaf82cf597f45b018ec938bceb82eae56f"
        },
        {
          "path": "results/joint_longrun_962_20261103/FORMAL_CODE_FREEZE.json",
          "sha256": "7746fe8d0a6020f56eb3bfe1b85ac58f0ac70ed3f6f0b88c99024405fac26740"
        },
        {
          "path": "results/joint_longrun_962_20261103/RECOVERY_CODE_FREEZE.json",
          "sha256": "4af64e98b3a993a32d8b82cc24ac40d3ab3be1f24884f9f4621c31ab30736d16"
        },
        {
          "path": "results/joint_longrun_962_20261103/RESOURCE_NOTE.json",
          "sha256": "e3749826c5ff20b163bd433dbf305c58bf42c4657bb7770f19f9fa2dcb6dcc5b"
        },
        {
          "path": "results/joint_longrun_962_20261103/STAGE_G_BOOK_PRECHECK.json",
          "sha256": "c0e4a49dbf630f3eed46a732be0c2fd469f3444acedffc256d6f3a9a6efa92ae"
        },
        {
          "path": "results/joint_longrun_962_20261103/STAGE_G_FREEZE.json",
          "sha256": "778a912dd3a21e4914019b5c5e30b197ac299e8a73f585ca45c06f517d38bbf0"
        },
        {
          "path": "results/joint_longrun_962_20261103/STAGE_G_REQUEST_SOURCE.json",
          "sha256": "de7e82a46d1af633f9c09bca35cfffdda9154a5742c64406df35d6403bfe1343"
        },
        {
          "path": "results/kp_redteam_965_20261103/RESUME_FREEZE.json",
          "sha256": "e4a5d4bab4bd6007dbcb50fc322f7c5e4464e8c34f617b7ce338e40772387456"
        },
        {
          "path": "results/kp_redteam_965_20261103/SOURCE_PROVENANCE.json",
          "sha256": "5365df8b52100dbf62c63ba6fb615e69c82ec60f5d45a7777da520a55b1b9c87"
        },
        {
          "path": "results/leading_free_naming_981_20261103/LADDER_FREEZE.json",
          "sha256": "f8313fa02c928dd941bc1f2287e988c6f4634c940543f6d3621b201762a2c0c8"
        },
        {
          "path": "results/leading_free_naming_981_20261103/SOURCES.json",
          "sha256": "fdeb92b3baf95db75c2c34f4e5d3f1923e4549d87d102da0ddcd6eddd2440215"
        },
        {
          "path": "results/leading_free_naming_981_20261103/SOURCE_FREEZE.json",
          "sha256": "b8fc1af4cdde65ce18c0c87d98a5018e71b8a3f3c6bca01c3634c545a7b19429"
        },
        {
          "path": "results/leading_free_naming_981_20261103/WHOLE_FREEZE.json",
          "sha256": "5fb6768f706869ea218a3b1ebb5e3043820d588bbf84f4750de2d6470aeef4e1"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FREEZE984.json",
          "sha256": "d088c97462b253fcd6cc4b2539dbc992f9e9a66d25245302d0a88e3ed042eccf"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FREEZE_PUSHED984.json",
          "sha256": "5778959a02c73363c553ed837cadc2804d3e47a6cca3a8f21c4cf8c2ea00386e"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FRESHNESS984.json",
          "sha256": "c89773ce7b17acfd293b77e8878babb7703cdf30a1248c044d492dd70b9fc1f2"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FRESHNESS_CLOSE984.json",
          "sha256": "012508a14b596d4d96b8eb01055557c71f37fa67254d601fcb8fd738961acedd"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FRESHNESS_PRE_EYE984.json",
          "sha256": "012508a14b596d4d96b8eb01055557c71f37fa67254d601fcb8fd738961acedd"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/PILOT_FREEZE984.json",
          "sha256": "6cca994b1e85f5bde23479d9eb05c1f2be6bc486f4c6403c2f894308a4a1fc4d"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/PILOT_SOURCE_PINS984.json",
          "sha256": "cce416cd8dbc3bace7c923349d747f2c7ed3014cbc0eecade7c0b5a50a925e64"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/SOURCE_LIST_COVERAGE984.json",
          "sha256": "0e388911cc13cbb095e315e49cce207d8d42bb704a5860502fce513ad66e50a1"
        },
        {
          "path": "results/lm_tied_one_978_20261103/BASELINE_BOOKS.json",
          "sha256": "7f19a7d89ec0f1462ca2db3a29f9c8e7befc0e9a787de06480cc35fdebd9a05a"
        },
        {
          "path": "results/lm_tied_one_978_20261103/BASELINE_FREEZE.json",
          "sha256": "1c3c68e7f12e8bc09e37b84d460b2b4316a3419b849a876462c81392069c4fe4"
        },
        {
          "path": "results/lm_tied_one_978_20261103/MODEL_FREEZE.json",
          "sha256": "2e43c25ae268b3b312bba3bb191c19b806f6fef987273bf0dcf4c4134c3dcbab"
        },
        {
          "path": "results/lm_tied_one_978_20261103/PILOT_FREEZE.json",
          "sha256": "741ee8537f265e503c78ebf2ed319f0e350505d8ce9ba97070df5bf40ad3aaec"
        },
        {
          "path": "results/lm_tied_one_978_20261103/PIPELINE_FREEZE.json",
          "sha256": "af5508e0151c3528fd6b755b551f49b035c6513898ed159ba3f050f36f49037a"
        },
        {
          "path": "results/lm_tied_one_978_20261103/SOLVER_FREEZE.json",
          "sha256": "952c1940202c77d13aaa0a4c4cc3386441c3790a76e8d9c331a98fe2dbfa2e1b"
        },
        {
          "path": "results/m65_completion_966_20261103/EYE_FREEZE.json",
          "sha256": "c9aac02f6b1f5e0f281fdac9c3ba95a0b68dd0112d2682d53195321f33264cd1"
        },
        {
          "path": "results/m65_completion_966_20261103/GATE_FREEZE.json",
          "sha256": "c2b0455e90fde3127cad661d5acf0dbd1a4272dba8d41cc07ead2779add26913"
        },
        {
          "path": "results/m65_completion_966_20261103/PILOT_FREEZE.json",
          "sha256": "e6759ad7d06a68bddc4885a909cf5141dc19dab29cae329fd0d3606b6b60f280"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCES.json",
          "sha256": "22d86438e47649d5c2bcfe70a945ef6c146f977f5754abbdcf0e7cd072ae70dd"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCE_DOWNLOAD_FALLBACK.json",
          "sha256": "cb69920dfefa79a752f92a388ae41036991636466dc9f3a57825ebf225fdac73"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCE_PREFLIGHT_CORRECTION.json",
          "sha256": "75ad44694c9f090ba9f5df67343237798b77b6d8ff092ed419f7d8d6073ab4f7"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCE_PREFLIGHT_CORRECTION2.json",
          "sha256": "21cd04f3194f64e374ed235fae23811f1c275ba7f84368c1c3da8c7ee5b6b302"
        },
        {
          "path": "results/m69c_989_20261103/FREEZE989.json",
          "sha256": "1200fa33e1d8d6c8061cc94482f8cb9534e93e5ad6373267c598295ed3e599ee"
        },
        {
          "path": "results/m69c_989_20261103/PILOT_FREEZE989.json",
          "sha256": "5d9899f5a5d9525914c7d5534e151dec7f12dd27d1d82804ea3b84aaf8266b15"
        },
        {
          "path": "results/m69c_989_20261103/PUSHED_FREEZE989.json",
          "sha256": "54ede1cc071acfdb603c1b7881504f218526fe582e2bb5fc0ba38d74a6161baf"
        },
        {
          "path": "results/m69c_989_20261103/SEED_SOURCE_REPLAY989.json",
          "sha256": "f04219693518e5266ea3c6e06c62bc151d15c28bd27fb89158e631789a13d975"
        },
        {
          "path": "results/m69c_989_20261103/SOURCES989.json",
          "sha256": "013224078338a26ab1d0262e85093dd81f3ee1920979e12b7a0b25354d899cc2"
        },
        {
          "path": "results/m69c_989_20261103/SOURCE_ALLOWLIST989.json",
          "sha256": "fe719a613773d5b6bfe5b3b002693fb18c877df2fc13314b2b6fafc377a7d66b"
        },
        {
          "path": "results/m69c_989_20261103/SOURCE_FREEZE989.json",
          "sha256": "0754f19e2108843da21e877252da284ba1d74b7f3a8dac3cde4736e2463f16dc"
        },
        {
          "path": "results/m69c_989_20261103/SOURCE_PREFLIGHT989.json",
          "sha256": "41f0908143954a1ad666d4d39d67b71befee6f881833242327d526f8652e3dcb"
        },
        {
          "path": "results/map_tied_naming_973_20261103/PILOT_FREEZE.json",
          "sha256": "7b7cc308672a4175ff578973da81df0d726c426adf890584aecb806296fdcbad"
        },
        {
          "path": "results/map_tied_naming_973_20261103/RETENTION_FREEZE.json",
          "sha256": "6c74629bfca7cd7c63c1f6422f136c9971874b948235771d58d7706807fa57b6"
        },
        {
          "path": "results/map_tied_naming_973_20261103/TIE_FREEZE.json",
          "sha256": "9c516354bba9c7ab4c8e0208b1c432bbb251a172897ce31b101061f1fb43c923"
        },
        {
          "path": "results/marathon64_20261103/EYE_FREEZE.json",
          "sha256": "7a7e44773d0d37e9c3527505debed6a4290504e2954b6448e1832ccd326a7a36"
        },
        {
          "path": "results/marathon64_20261103/GATE_FREEZE.json",
          "sha256": "941784b15fe1be35c46d5fec3459fb94f8da3a619931bc61d8fa4c7692b750d1"
        },
        {
          "path": "results/marathon64_20261103/PILOT_FREEZE.json",
          "sha256": "9a8b6be950ea73ef57b36a7ede2cab5fb905aeeff007dda5e0e9bfb95d02a118"
        },
        {
          "path": "results/marathon64_20261103/SOURCES.json",
          "sha256": "55484e7b5ed1bdd87fe0673fc51886261ab9ce68ad4a02b5967244167776557f"
        },
        {
          "path": "results/marathon64_20261103/SOURCE_PREFLIGHT_CORRECTION.json",
          "sha256": "c8e16834be3064114a8c4c88b94b9a49a73b782f12e322d0c95eb0a780750a63"
        },
        {
          "path": "results/marathon66_20261103/AUXILIARY_FREEZE.json",
          "sha256": "307798eff34fa1cd539c1681a27c1642625ee4d90ed8b92aa0b6c92d971dc478"
        },
        {
          "path": "results/marathon66_20261103/ENGINE_FREEZE.json",
          "sha256": "959e97f0b4dd13ce99a7ec20951bf746ef93d458b35292a314c8d1cc76865385"
        },
        {
          "path": "results/marathon66_20261103/EYE_FREEZE.json",
          "sha256": "d5eb912f5552198c4501a1cd0a6d394f713fff5a93e28f69570b762d9f45d1dd"
        },
        {
          "path": "results/marathon66_20261103/PILOT_FREEZE.json",
          "sha256": "c2ee8731ff453aa673498084c7c213576e0b1aa35e6db0b32b9e057dd83ceb4b"
        },
        {
          "path": "results/marathon66_20261103/PUBLISHED_967_SOURCE_RECEIPT.json",
          "sha256": "27820cd8c2410fe9fe74e25e45edcf69a0e8bb1b9a4ac39b534231110703c5f6"
        },
        {
          "path": "results/marathon66_20261103/SOURCES.json",
          "sha256": "92a3269e19da399de6a6273064fc3da52649015f06f206610965ff0c47d14da5"
        },
        {
          "path": "results/marathon66_20261103/SOURCE_HISTORY_AUDIT.json",
          "sha256": "28acbc39dd193292d3ef59160b5a34f22f5cc801bdbc7b8b1624e9cdfec0f72e"
        },
        {
          "path": "results/marathon66_20261103/SOURCE_PREFLIGHT.json",
          "sha256": "0f4e6a49e5fa1acb6dce8a11caf534987f91371241ecd4226f1eb952a14b9adb"
        },
        {
          "path": "results/marathon67_974_20261103/ENGINE_FREEZE.json",
          "sha256": "1bedf418d91ae541ccee1169a68289943895dc713bb4a55881c63901491b3250"
        },
        {
          "path": "results/marathon67_974_20261103/EYE_FREEZE974.json",
          "sha256": "b9188eeec19db4f6c71eb047d2fdb36a89b854fa4ffcb8b47eb2cc0316a3f4af"
        },
        {
          "path": "results/marathon67_974_20261103/GATE_FREEZE974.json",
          "sha256": "e254a2b9fa03408393a15318bb3b26433d0ca3e35883493c291de9e818ca9874"
        },
        {
          "path": "results/marathon67_974_20261103/PILOT_FREEZE.json",
          "sha256": "860f79fbad8930168d814cab511498602720956d9ba8ce9ee189718e52746757"
        },
        {
          "path": "results/marathon67_974_20261103/SOURCES.json",
          "sha256": "2c92710b57a4c0f4653d221909124e4931eb77abf50bf06f4c11a34c830f9169"
        },
        {
          "path": "results/marathon68_980_20261103/FRESHNESS980.json",
          "sha256": "4ad677bb08c12b54816d493e1684e73c769b5d0823d2dbe9f0ca028b45a03ed7"
        },
        {
          "path": "results/marathon68_980_20261103/PILOT_FREEZE980.json",
          "sha256": "20b3e78fe5477f8e419a9eba1699aaeb454f0dca1954fa447901befa22857b40"
        },
        {
          "path": "results/marathon68c_982_20261103/FREEZE982.json",
          "sha256": "136997b3b936d165ff072472a86940ddf87db49513309064a2673f26ab9fd06e"
        },
        {
          "path": "results/marathon68c_982_20261103/FRESHNESS982.json",
          "sha256": "c2d27079c8ce4b2ae5d28cfd6c9289c82300a8c66afb17d4097f50435998c9cd"
        },
        {
          "path": "results/marathon68c_982_20261103/FRESHNESS_CLOSE982.json",
          "sha256": "90d8a4d1a1d244203a17730b9386add89c0b36432f386f58d3c82ccc084325f9"
        },
        {
          "path": "results/marathon68c_982_20261103/FRESHNESS_RULE982.json",
          "sha256": "f9f8a091c5a80bf76bb93d1d729701aacaf95d621b05e2399c3fc1b8da7d1ad3"
        },
        {
          "path": "results/marathon68c_982_20261103/RESOURCES982.json",
          "sha256": "394ce37a7900cf2af90fb49668c11bd73aad038c823273689759d43eecca9c8b"
        },
        {
          "path": "results/marathon68c_982_20261103/SOURCE_RECOUNT982.json",
          "sha256": "b5acf34b379c64415fec060dfe6444b3e07afc01644d0f569a694d0709063761"
        },
        {
          "path": "results/marathon69_986_20261103/FREEZE986.json",
          "sha256": "352348450f54ba3486388cc5f6e1554175cadc9ba96b38361a370c6f33dc3f5c"
        },
        {
          "path": "results/marathon69_986_20261103/PILOT_FREEZE.json",
          "sha256": "5f651465a8040f69819131cd97bf8994e03d2e6f3e532b5b9c273e1206ed5788"
        },
        {
          "path": "results/marathon69_986_20261103/PILOT_FREEZE_V1_UNCREDITED.json",
          "sha256": "fbae128f5d7dbbd6952becb42c880dd19066853b14665259412f89cbc6a582be"
        },
        {
          "path": "results/marathon69_986_20261103/PUSHED_FREEZE.json",
          "sha256": "e3033ed0e8c6bea4fb588b135c98b577f01e0514d7c13e84bea38ca379117ea3"
        },
        {
          "path": "results/marathon69_986_20261103/SOURCES.json",
          "sha256": "d8d9391a72b00d9bf39cdd59b7ceee750e5a646ed3cc0659366dbaa8bf2f5b3f"
        },
        {
          "path": "results/marathon69_986_20261103/SOURCE_AUDIT_ALLOWLIST.json",
          "sha256": "6ac4d2b7bcf2f67384e94ef74267bc372e25c3f9fb1c337a44b9cbff98327b71"
        },
        {
          "path": "results/marathon69_986_20261103/SOURCE_FREEZE.json",
          "sha256": "57ce92e930f4dc90c9bf25246e2dcbcf239af65b4ed84bbc583178f2fd9fd757"
        },
        {
          "path": "results/marathon70_990_20261104/EYE_FREEZE_PUSHED990.json",
          "sha256": "b19af8ea187e4276bb92aeacb930b415bf5051881f973a58658c19d957a648f0"
        },
        {
          "path": "results/marathon70_990_20261104/FRESHNESS_CLOSE990.json",
          "sha256": "9d4b400c5183a23cf96a88b1e97e1a6565d8573d2f38d5c7d4e82d197cebe10e"
        },
        {
          "path": "results/marathon70_990_20261104/LATE_SOURCE_AUDIT990.json",
          "sha256": "253aa5e7ecbae0be3cc9f2da2bc8725cd72ecf6603f8d4220cfe4b4147c8f6d4"
        },
        {
          "path": "results/marathon70_990_20261104/RUN_FREEZE990.json",
          "sha256": "3e94a2183432ca14fd57d57a3488430424395f4b262a66652315f18139babc57"
        },
        {
          "path": "results/marathon70_990_20261104/SOURCES990.json",
          "sha256": "2b1a538ced379714d08e92cf9b3946377c9de56add1c501851512426eb52f6dd"
        },
        {
          "path": "results/marathon70_990_20261104/SOURCE_FREEZE990.json",
          "sha256": "203c14faa1223e61628e3927ad846c7d09dfc1fffd0c00211d43135ebf1edd66"
        },
        {
          "path": "results/marathon71_996_20261104/COMMITTED_BOOKS996.json",
          "sha256": "cbf83bf96506533c51e366a444e2ff94aaf9f71985b802746a4fdaad4b49d3a0"
        },
        {
          "path": "results/marathon71_996_20261104/EYE_FREEZE996.json",
          "sha256": "5f2e25fa547310402b16aa90feab6e504d68ba3fc7995dba5a43cfb477655099"
        },
        {
          "path": "results/marathon71_996_20261104/GATE_FREEZE996.json",
          "sha256": "8f5440cbb41764ec1b3e19d0628d8913e1aaf69d349711efbb4cc0dfd9b7329d"
        },
        {
          "path": "results/marathon71_996_20261104/GATE_SOURCES996.json",
          "sha256": "192e81296aabfa31c04e955da3eaeebcabd4ec7bde91d6f599415af568993430"
        },
        {
          "path": "results/marathon71_996_20261104/GATE_SOURCE_PLAN996.json",
          "sha256": "a0cfc21633a2afa815169b917e0d783ef083a46a150c8b632156e9d483b763c6"
        },
        {
          "path": "results/marathon71_996_20261104/PILOT_FREEZE996.json",
          "sha256": "21d1730782ba725bbb57867da4c44867928d2b6fbc4805e886b88cefacbadd28"
        },
        {
          "path": "results/marathon71_996_20261104/PUSHED_GATE_FREEZE996.json",
          "sha256": "77ef80076dcd495bd2da83a96d53bc8d99095b103c2b92427989bd86e0ffc1f1"
        },
        {
          "path": "results/marathon71_996_20261104/SCREEN_FREEZE996.json",
          "sha256": "3d3a042be213d2f6445a55101535d5a7b8fae2db7523640221478cf7ced6ed32"
        },
        {
          "path": "results/marathon71_996_20261104/SCREEN_SOURCES996.json",
          "sha256": "2555ce2366569510ca5e130f8463ac15ad817f753a9f2d6382bc4db94a24e738"
        },
        {
          "path": "results/marathon71_996_20261104/SOURCE_ALLOWLIST996.json",
          "sha256": "087e42b4dd93d283237b669df88abe3d43752635766027ea914e4a59bbbd3fa5"
        },
        {
          "path": "results/marathon71_996_20261104/SOURCE_SUPPLEMENT996.json",
          "sha256": "3640db876f0ea0a99148ed01f53b5ac431987b1d4120161a3a632aa1f51244dd"
        },
        {
          "path": "results/marathon71_996_20261104/SOURCE_SUPPLEMENT_ALLOWLIST996.json",
          "sha256": "09b94265aa50841d7a2eb5115d5076f05324c3e0c7ec4c20baf765e034b81750"
        },
        {
          "path": "results/naming_1x_995_20261104/FRESHNESS995.json",
          "sha256": "a68548aa7ccc82e6d5d3c79a65faa70b942079261919e8f931756f9c035512ca"
        },
        {
          "path": "results/naming_1x_995_20261104/FRESHNESS_CLOSE995.json",
          "sha256": "c661316c5e4cae363cb904e2642a41e7c5fa35079dec6c361af31c55d34d09d8"
        },
        {
          "path": "results/naming_1x_995_20261104/LADDER_FREEZE995.json",
          "sha256": "6ad385336c80e7a4d7c3e3448fefa8075e2178da65f75bc6a732debd04b39f63"
        },
        {
          "path": "results/numeric_free_naming_994_20261104/SOURCES994.json",
          "sha256": "53c706771e9d070c69ee96ab7010431b29f28120e9b77c5ea86a2c71661807c5"
        },
        {
          "path": "results/resync_mask_997_20261104/EXPANSION_FREEZE997.json",
          "sha256": "b1ad52a6dd7daec8330e1e050d23512bd80817dec2f474ced4cfbaac66850ca1"
        },
        {
          "path": "results/resync_mask_997_20261104/EYE_FB_FREEZE997.json",
          "sha256": "4e8f70769012f8cd500c450dd42e0cb0d94f82ecbe8e00e487e5454be2a0f610"
        },
        {
          "path": "results/resync_mask_997_20261104/EYE_FREEZE997.json",
          "sha256": "2bccba683202965174df5ea1d00a964b81e5181bdc817308a033dff229a93712"
        },
        {
          "path": "results/resync_mask_997_20261104/FALLBACK_FREEZE997.json",
          "sha256": "ebfae12b0895700a6282000c55f8ce158d5058f415036e8a6eb3e3f163e3438f"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_FB_FREEZE997.json",
          "sha256": "87198423eab34e748b050806f7f26b0b834305f488f46b20b77ee98be4c4ee14"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_FB_SOURCES997.json",
          "sha256": "a730433a2ac4b6043a2dd6284818b101a0bd9523ff9fb03ea82c9d102198e065"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_FB_SOURCE_PLAN997.json",
          "sha256": "a11ddeca3fcbe84318e04cf6cfa3c29edda933528b2cd527d5ca4ffe34016a80"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_FREEZE997.json",
          "sha256": "e3cd00f92f3dadc5f52cea11f8d422b505f2abe8d4503be8cb907d4f84f3ae1f"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_SOURCES997.json",
          "sha256": "6f8d13206dc447023e9db4d654b822ba92c8a5d698a959cad51d031454d531ef"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_SOURCES_INITIAL997.json",
          "sha256": "eab45d4b900376946284357ee95206d8ead84be7b2468ba63b2a633286bc6444"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_SOURCE_PLAN997.json",
          "sha256": "3f37a33e98c3106c55bff6fdd5aff1662498783decc7686654e4df158c5248b5"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_SOURCE_SUPPLEMENT_PLAN997.json",
          "sha256": "cb7e61422897dedac8e8d0e444c88d1d6f5ed5c82b7f0ed75021d1cc957c1342"
        },
        {
          "path": "results/resync_mask_997_20261104/LAWS_FREEZE997.json",
          "sha256": "c2bd3c0cd5ca204aa0f2ef5f5935948a412065f47a05f8e12f12302bea209b19"
        },
        {
          "path": "results/resync_mask_997_20261104/PILOT_FB_FREEZE997.json",
          "sha256": "bbcc05f5d2303da57873f0dbed77f214824a3688e249a97f00c79abd851dbc8d"
        },
        {
          "path": "results/resync_mask_997_20261104/PILOT_FREEZE997.json",
          "sha256": "f9eaba0a1c0e05456d8e1143abeebc8aa421892ecc85de72cb12200f0aa62fd7"
        },
        {
          "path": "results/resync_mask_997_20261104/SOURCE_INVENTORY997.json",
          "sha256": "64b51a7057291c5f744daf248bd5be521a88b3f2627ae5f22a4c0faef8557e68"
        },
        {
          "path": "results/struct_actions_970_20261103/BOOKS.json",
          "sha256": "b58755fdeea2a696f8ce3b14112a94e8cd701c6fb388476e88b319cba299fd71"
        },
        {
          "path": "results/struct_actions_970_20261103/SOLVER_FREEZE.json",
          "sha256": "51436feb3f69d66f03ff07918b6c6b60068975a513c3582401959d04fb0f11f0"
        },
        {
          "path": "results/struct_actions_970_20261103/STAGE1_POSTFREEZE_CHECK.json",
          "sha256": "d4b8e4b44106f251ab52d19a5ec153ff4edc36d56afad6a3152dc22e8cf8fc3a"
        },
        {
          "path": "results/tied_one_975_20261103/SOLVER_FREEZE.json",
          "sha256": "0f321fc162468b1d439084bec60d2d796844e87f6ec3dc2161e4d240236787d4"
        }
      ],
      "pilot_books": [
        {
          "book": 41001,
          "characters": 363962,
          "collapsed_sha256": "a8bf432ca9209afeb9f8a9ab2794d9da9ae699f73c496a763a7e575332a9ac78",
          "normalized_sha256": "55c6c8e3ceb445c6d34b3bc4869ad396c5653dd5be32a4030e3b57d6c1ee6cbb",
          "raw_sha256": "1cf1a074fb22caa925602f070912d9d87fe1d85fd571ab3bd5710c6a3d9bc778",
          "title": "The Red Room",
          "url": "https://www.gutenberg.org/cache/epub/41001/pg41001.txt"
        },
        {
          "book": 41002,
          "characters": 393405,
          "collapsed_sha256": "4a57693314d89432a0cd4ca7d5434535fba46024f8dabacf462648bd14d52a2b",
          "normalized_sha256": "d82a5a91748f7757ea340019bec68457a3d1e358a3c95646921e7a2f45997112",
          "raw_sha256": "3d0c3a7ad1d975e0b4cb37bc479f38bfa795ca652abbfc2f23ce45a66b47c69d",
          "title": "If Sinners Entice Thee",
          "url": "https://www.gutenberg.org/cache/epub/41002/pg41002.txt"
        }
      ],
      "rejected": [
        {
          "book": 48004,
          "reason": "language/header"
        },
        {
          "book": 48006,
          "reason": "language/header"
        }
      ],
      "rule": "Fresh IDs and normalized/collapsed hashes disjoint from committed958-997metadata union plus inherited977reservations. No964job/path reads. Pilot books are development only. Repeat closeout collision audit against concurrent metadata.",
      "source_inventory_sha256": "2c6b9edadb8f3b66d4a97f838127d4623ecc192b911d776002b980bc46914646",
      "source_lists": 292
    },
    "A30": {
      "all_reserved": [
        {
          "book": 54044,
          "characters": 154731,
          "collapsed_sha256": "fbf2f7f00d8e9ae4344505d49dec393f5d47aa95b471ea0c9be4654908f89c33",
          "language": "Finnish",
          "normalized_sha256": "ff8288183655619d3cb9dd1f392167a346eba4d6ad2ecd156de82db9075485c1",
          "raw_sha256": "8fde707a1dc8622cff3602fffd2289e98504cc60aeebe8b53696e14c84705702",
          "title": "Onnellisten saari: Kaksi kertomusta kokoelmasta 'Svenska \u00f6den och \u00e4fventyr'",
          "url": "https://www.gutenberg.org/cache/epub/54044/pg54044.txt"
        },
        {
          "book": 57151,
          "characters": 200701,
          "collapsed_sha256": "1dba3ff0feef111b475e7f855609744e01a050c20a29165ebb434c56124ba652",
          "language": "Finnish",
          "normalized_sha256": "5dd17dd8e27e420a89c961ffd9de0a5ef7c543af50927288f42de5df6a2167d4",
          "raw_sha256": "187c4575b442212171e8b8a27723cf7f6f7a74969fec1ad2e26d081be172bef2",
          "title": "Salaper\u00e4inen vihollinen: Kertomus salapoliisi Asbj\u00f6rn Kragin el\u00e4m\u00e4st\u00e4",
          "url": "https://www.gutenberg.org/cache/epub/57151/pg57151.txt"
        },
        {
          "book": 55248,
          "characters": 672589,
          "collapsed_sha256": "5ceed5f4a172fdc15fb1d0a6f9e8c5417448762a4fab06f0eaf0a86715f26b5e",
          "language": "Finnish",
          "normalized_sha256": "60c1885ade131789a669ea8b7809ba7b3df9a2a27b428234a5f99f55f26dc289",
          "raw_sha256": "b7a93df29a3315cbbbd9a4f985a0ac86361813b5e9b359e2bca1f7aa84f717cf",
          "title": "Aatteiden mies: Piirteit\u00e4 August Fredrik Soldanin el\u00e4m\u00e4st\u00e4",
          "url": "https://www.gutenberg.org/cache/epub/55248/pg55248.txt"
        },
        {
          "book": 56225,
          "characters": 286384,
          "collapsed_sha256": "6f3db992eaac72907b8ecea4f3de9c862f9656a633531d8de7940a5402a56839",
          "language": "Finnish",
          "normalized_sha256": "7bdefc4b34c9d8592302802ef7fc08ac43507b13a7d0779b786f35833f7f761a",
          "raw_sha256": "60b9f42fc19cc770abc3a0eb409631fd0f65a72c51e64c8a2807cc48fa40bbcc",
          "title": "Hajamietteit\u00e4 kapinaviikoilta 1/3",
          "url": "https://www.gutenberg.org/cache/epub/56225/pg56225.txt"
        },
        {
          "book": 57084,
          "characters": 276332,
          "collapsed_sha256": "fa22ea38c6fdf94f6cccd27408004c50e92a1319b95537b1b281cb6d1f08d721",
          "language": "Finnish",
          "normalized_sha256": "ae752b61b330f02b69aa834851d5b6c78017c7732f744ccc49fb13d3f21e9fda",
          "raw_sha256": "d3897dd88e1e47ed56e14e717547467d2b10a488e6600afe23a6e8dc2432d689",
          "title": "Hajamietteit\u00e4 kapinaviikoilta 2/3",
          "url": "https://www.gutenberg.org/cache/epub/57084/pg57084.txt"
        },
        {
          "book": 13581,
          "characters": 170937,
          "collapsed_sha256": "508cf857d5c088bca5ab64841600a01986af9a8203598a7ad4d72eae05dea275",
          "language": "Finnish",
          "normalized_sha256": "d37c7b1ec3ce5c38b81ee7a619c1d3df039ed745f16adf7c379d2184d67ebbda",
          "raw_sha256": "0ef04bb18c9ed5fb52c8d759282ea16802725b79333115fc361d9d209f6cde61",
          "title": "Hellmannin herra; Esimerkin vuoksi; Maailman murjoma",
          "url": "https://www.gutenberg.org/cache/epub/13581/pg13581.txt"
        }
      ],
      "gate_books": [
        {
          "book": 55248,
          "characters": 672589,
          "collapsed_sha256": "5ceed5f4a172fdc15fb1d0a6f9e8c5417448762a4fab06f0eaf0a86715f26b5e",
          "language": "Finnish",
          "normalized_sha256": "60c1885ade131789a669ea8b7809ba7b3df9a2a27b428234a5f99f55f26dc289",
          "raw_sha256": "b7a93df29a3315cbbbd9a4f985a0ac86361813b5e9b359e2bca1f7aa84f717cf",
          "title": "Aatteiden mies: Piirteit\u00e4 August Fredrik Soldanin el\u00e4m\u00e4st\u00e4",
          "url": "https://www.gutenberg.org/cache/epub/55248/pg55248.txt"
        },
        {
          "book": 56225,
          "characters": 286384,
          "collapsed_sha256": "6f3db992eaac72907b8ecea4f3de9c862f9656a633531d8de7940a5402a56839",
          "language": "Finnish",
          "normalized_sha256": "7bdefc4b34c9d8592302802ef7fc08ac43507b13a7d0779b786f35833f7f761a",
          "raw_sha256": "60b9f42fc19cc770abc3a0eb409631fd0f65a72c51e64c8a2807cc48fa40bbcc",
          "title": "Hajamietteit\u00e4 kapinaviikoilta 1/3",
          "url": "https://www.gutenberg.org/cache/epub/56225/pg56225.txt"
        },
        {
          "book": 57084,
          "characters": 276332,
          "collapsed_sha256": "fa22ea38c6fdf94f6cccd27408004c50e92a1319b95537b1b281cb6d1f08d721",
          "language": "Finnish",
          "normalized_sha256": "ae752b61b330f02b69aa834851d5b6c78017c7732f744ccc49fb13d3f21e9fda",
          "raw_sha256": "d3897dd88e1e47ed56e14e717547467d2b10a488e6600afe23a6e8dc2432d689",
          "title": "Hajamietteit\u00e4 kapinaviikoilta 2/3",
          "url": "https://www.gutenberg.org/cache/epub/57084/pg57084.txt"
        },
        {
          "book": 13581,
          "characters": 170937,
          "collapsed_sha256": "508cf857d5c088bca5ab64841600a01986af9a8203598a7ad4d72eae05dea275",
          "language": "Finnish",
          "normalized_sha256": "d37c7b1ec3ce5c38b81ee7a619c1d3df039ed745f16adf7c379d2184d67ebbda",
          "raw_sha256": "0ef04bb18c9ed5fb52c8d759282ea16802725b79333115fc361d9d209f6cde61",
          "title": "Hellmannin herra; Esimerkin vuoksi; Maailman murjoma",
          "url": "https://www.gutenberg.org/cache/epub/13581/pg13581.txt"
        }
      ],
      "pilot_books": [
        {
          "book": 54044,
          "characters": 154731,
          "collapsed_sha256": "fbf2f7f00d8e9ae4344505d49dec393f5d47aa95b471ea0c9be4654908f89c33",
          "language": "Finnish",
          "normalized_sha256": "ff8288183655619d3cb9dd1f392167a346eba4d6ad2ecd156de82db9075485c1",
          "raw_sha256": "8fde707a1dc8622cff3602fffd2289e98504cc60aeebe8b53696e14c84705702",
          "title": "Onnellisten saari: Kaksi kertomusta kokoelmasta 'Svenska \u00f6den och \u00e4fventyr'",
          "url": "https://www.gutenberg.org/cache/epub/54044/pg54044.txt"
        },
        {
          "book": 57151,
          "characters": 200701,
          "collapsed_sha256": "1dba3ff0feef111b475e7f855609744e01a050c20a29165ebb434c56124ba652",
          "language": "Finnish",
          "normalized_sha256": "5dd17dd8e27e420a89c961ffd9de0a5ef7c543af50927288f42de5df6a2167d4",
          "raw_sha256": "187c4575b442212171e8b8a27723cf7f6f7a74969fec1ad2e26d081be172bef2",
          "title": "Salaper\u00e4inen vihollinen: Kertomus salapoliisi Asbj\u00f6rn Kragin el\u00e4m\u00e4st\u00e4",
          "url": "https://www.gutenberg.org/cache/epub/57151/pg57151.txt"
        }
      ],
      "rejected": [],
      "rule": "Finnish-only books disjoint byIDs and normalized/collapsed hashes from958-997committed source union and inherited977reservations. Pilot and gate books disjoint. Six reserved before generation.",
      "source_inventory_sha256": "0f0b589247789d371d22061e89c07e8494dd1e434546e1ecd28672d50b9d153d",
      "source_metadata_files": [
        {
          "path": "results/a30_free_naming_993_20261104/FREEZE993.json",
          "sha256": "651e7b441505b2d89fe83216ea6c38c486a420c3aba149c17a7b471366315965"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FREEZE_PUSHED993.json",
          "sha256": "4460e1a6c8978608bbcc794392020389c8eb081222227a39bbb595af8bf806d3"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FRESHNESS993.json",
          "sha256": "f97e09df9b5e9134673fc1ad60a5d4a987aee0588507af08ddd46c880f73d7d4"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FRESHNESS_CLOSE993.json",
          "sha256": "816e61438a239193dcfa61b06dc7a096a19760cab428caba052189b31b67c138"
        },
        {
          "path": "results/a30_free_naming_993_20261104/FRESHNESS_PRE_EYE993.json",
          "sha256": "816e61438a239193dcfa61b06dc7a096a19760cab428caba052189b31b67c138"
        },
        {
          "path": "results/a30_free_naming_993_20261104/LADDER_FREEZE993.json",
          "sha256": "02db1b6efb438df21caf091c298d362ab23f64c79c380d5d25520efe6c24df50"
        },
        {
          "path": "results/alphabet2_969_20261103/COVERAGE_FREEZE.json",
          "sha256": "d4f8e1eb82a649703740c420a27f2eeb43b0255d6e7ce7d60bdfe6a7e73b8c3a"
        },
        {
          "path": "results/alphabet2_969_20261103/COVERAGE_FREEZE_ABORTED_SLOW_VERIFIER.json",
          "sha256": "bab8ad568a28f8fe3b66c497a90d0851ca3d60debb6e2027ce9a6f7a494496cd"
        },
        {
          "path": "results/alphabet2_969_20261103/COVERAGE_FREEZE_ABORTED_V2.json",
          "sha256": "2ed4945cf09d6048066edccb0706bd9745dbdb875e69e48dfe43f3a996a57930"
        },
        {
          "path": "results/alphabet2_969_20261103/CROSS_A30_FREEZE.json",
          "sha256": "6b663a4b9aa5d69a861f6d0e25c391bbb754ce89df26416f72b484217d0e5a11"
        },
        {
          "path": "results/alphabet2_969_20261103/EYE_HOLD_FREEZE.json",
          "sha256": "371168b7c2af84ea5c17c2fc188498ccebc7b272b0d866b87855a687d3266117"
        },
        {
          "path": "results/alphabet2_969_20261103/FRESHNESS_FINAL.json",
          "sha256": "a0e5b9a131ed59813b21a9cf1b71ef5b27ffae38742b5b63ed4e2db153dc09bd"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B2_A26.json",
          "sha256": "0096842c297602ec277c5b538f6aa87e14edb2c868c81734578a060cb07bc0d4"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B2_A29.json",
          "sha256": "0c23250812d6f2382e2f6f7457694375960e12a852d750948ae290803485da9f"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B2_A30P.json",
          "sha256": "ba961355493133ff955c5f91c67affa342ed14e29524edcea69d8257e8c25722"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B3_A26.json",
          "sha256": "15f9e3893e3b515b3de2165d901cd34d2e46da33d7aa6332b2b05deba7da9e12"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B3_A29.json",
          "sha256": "96407f3b35b3a641bf59bd9090e0c0f1ccfab6e7e0180f50b852bdf5ed769b7a"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_B3_A30P.json",
          "sha256": "e6119ce2f8e2722127e39d65f0b339983e44664004f0c6f52b04c7c845359e63"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H2_A26.json",
          "sha256": "fe0e0eae0095fad826b928f44ab7b0683166f8c425c1dd754d5016746b6b29f5"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H2_A29.json",
          "sha256": "7c1a1e5608ab23f37385be55ed7d6f7309eeaf9df7db4abfafbed79efc02877a"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H2_A30P.json",
          "sha256": "0bd6904ffeb96cfc4fbf378817e7b869acf1d99c67842b994eac47154561c15f"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H3_A26.json",
          "sha256": "f58dbeb727795abffeeb1d7ed38781454c8affb376497668d7219884fcf0ab78"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H3_A29.json",
          "sha256": "4d747bf75b6e60b1328e8df1b263696f769f359177fa7fc01f3572b9e8d7dfcb"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_H3_A30P.json",
          "sha256": "435c0035f2de528908399e7d7fefe9cb5d47d50801e556f6dcba4d4634c309eb"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K1_A26.json",
          "sha256": "5e100dcb0e1195b2ae3eb554d5dcef51eacdcb14597e90f2bcc701e8db6e658d"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K1_A29.json",
          "sha256": "b3ac7c6466be349ed6764f7260ae31b63b4130f1ee89f13f455989f3308698fd"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K1_A30P.json",
          "sha256": "42013e56081208765fb6da2385fe248423dca8f10d534ed298f6b73946217314"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K2_A26.json",
          "sha256": "054cfb75b361c0ebc86fc21e05c120825bf0286f097f474a5f1fe57fe83783ef"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K2_A29.json",
          "sha256": "ae0026fc10fbb3b7af168ae2f3ea9e2c476901e96939829c82bcd98a025a8646"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_K2_A30P.json",
          "sha256": "0586f41c35ab9d6cf9d90fa2e65e99dc6baff8364a67acea99e1f91b773cae69"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_L1_A26.json",
          "sha256": "cc0c19c93cbf48fd426dea69ce68b335d387d3344b8d6ae036de9cb13d719bff"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_L1_A29.json",
          "sha256": "43136544ccd0b6cc9d27f4a53b9e0941a8dbc79ba324ad0e2106f8c4ac43f3b8"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_L1_A30P.json",
          "sha256": "072341fb5d89e70f4ccd9fb9ba49f0451db7e7bf79cca25a84d0d4743efd039a"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R1_A26.json",
          "sha256": "8bd1e6d515234352bc81d48e09cf96a55fdc84228e9baaff60c26cd49c1abdc8"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R1_A29.json",
          "sha256": "30e8c939213f524e575d5da440395d52757f15efbb92a123f53ef7e5742e7f82"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R1_A30P.json",
          "sha256": "fd021a8886ee401ce2f2ddfc10482e63beba65fd73756eacd2a8160a017d90a9"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R2_A26.json",
          "sha256": "8d5f5edc7205c306a030d436b9a5c196ce9060de09cdf81d3bbfb3902374bdd3"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R2_A29.json",
          "sha256": "3359dd3e9df7d072f3b54356367b4295e6b20f120ce5ee879f2a86f0a4be9e13"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_R2_A30P.json",
          "sha256": "d9027cfe4bbb131ff6e4fc0b7defb6d88c9f96d5588e4f5e54e79943f816bf57"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_T1_A26.json",
          "sha256": "4e069277b460bc4c2a87d30210076ae9da01b69b7699bf904463b4dd4a9f9f72"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_T1_A29.json",
          "sha256": "a85994f6e12d844ddf5576bee5e132009a27db364e5ac2009bf0eb4efc9f6967"
        },
        {
          "path": "results/alphabet2_969_20261103/GATE_FREEZE_T1_A30P.json",
          "sha256": "d8242d4eec5109d70ae8121db3b1a855df95a28b1668ed9caa0b6ed0c9e9dc11"
        },
        {
          "path": "results/alphabet2_969_20261103/MISMATCH_M62_FREEZE.json",
          "sha256": "adfbcfe9824898b64528cc89676c63553dd884fe8da860ede1179817ef4efbff"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B2_A26.json",
          "sha256": "6c79e2f29e94d27bd5b4f93a3cb87c3b41751bf473e2df281f9b5e5a663f5a15"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B2_A29.json",
          "sha256": "eecd08d377ef3a6a1487351ae8516819de67c582908d5c603ab9389ce7ff780c"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B2_A30P.json",
          "sha256": "3b63234d966eabb056b496266a6656c1b12ce81d8d2eb9a5411c46cc0a62c348"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B3_A26.json",
          "sha256": "daf0ba5f109dfa5026150a09a50dc13f122f942818909a7645f8cf07f0f3a528"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B3_A29.json",
          "sha256": "dd918c2fccbe99a508331b13d768f63816ae48187b9b40f73e80d77a64025b9d"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_B3_A30P.json",
          "sha256": "3446bae776c84ab9f487292685580f44648676fa7e83dbe5083979cd3da49641"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H2_A26.json",
          "sha256": "c6d09a2f50dfda7dc40fb6301bc8bcf9b9c332933dbbcaedb8b07e37e69357c5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H2_A29.json",
          "sha256": "0c44fa87ad90ad32b3c8b317b5637d0efaec35b44dc351bf7ed6779066798b74"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H2_A30P.json",
          "sha256": "942cfcd67ddc5274ac4975ad006d1ab8453fc2de96744f03a96a586d3c906fac"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H3_A26.json",
          "sha256": "82a8a5328855ff8a340cd11720175d4481dfebed8ac06810d3f48ac27537a3e5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H3_A29.json",
          "sha256": "0e1e96723a67e8623535177bac16594c1a959843e47018a62a0d1b222b4df04d"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_H3_A30P.json",
          "sha256": "eedfc48c494c15d414e3ecba25ea165b5bdf6726de2841f1a9e3879e167d0745"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K1_A26.json",
          "sha256": "f4d368b977ef993370c59d779447c6196533adc78191d5ae19d883b436ecde04"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K1_A29.json",
          "sha256": "f1af3507ce63902d87fb7b5e34ee0fad86322ba907f521d436cf5874b2e5b545"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K1_A30P.json",
          "sha256": "efbc48ee01325afdb18716ba9ab0919c1f4caafe6ad5acbd60c7f2ed418e20c6"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K2_A26.json",
          "sha256": "224d0c5cc2a9e33b57333f33f73674154aa3945b47b0a19945a3d61f871763f5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K2_A29.json",
          "sha256": "e6193aa11d639638ac0282d67d274997162c51bf59bc179793ce880d0ffa4979"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_K2_A30P.json",
          "sha256": "3ce177b8664e4f94ff5906e0f06b95210d148d4a848082ad5017974bb59d184c"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_L1_A26.json",
          "sha256": "13886ab5ed71653d8ec5a8a0659415842027b6554cf87b941e5f0f7c8a6d4b74"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_L1_A29.json",
          "sha256": "ff7e96e1b609017d85621c9709233617c55add4a57f7c974183704132c7681db"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_L1_A30P.json",
          "sha256": "d6d4a1a131da894204c82c72a5a1a9326b4830dfec6283efc1298086ca9c47cd"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R1_A26.json",
          "sha256": "65e19b7a6afc3a01e32dd30fa937fb56168cd2ac1d48abfacec020735188acf5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R1_A29.json",
          "sha256": "f58019f71e3b9de4a5534cb340e8f47a80058e98ca2c26216a59e12783397d16"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R1_A30P.json",
          "sha256": "625c418c84c94328f2dd2ebf9d1a2fac64bdc8b0a72cde6ea629fc12445053d5"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R2_A26.json",
          "sha256": "a4f356e1fbfbd1fa38600b89fecab23143e31cf5eb78daaca739394369a91c15"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R2_A29.json",
          "sha256": "d35365e3db7b5069cdc8745378fdcbcc8a3216c6b65a044750ea823e8aec0e17"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_R2_A30P.json",
          "sha256": "1d0ae26b598c72d296a1aecab7d5c09dc431f2fec9f96f13b5fa45796916f000"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_T1_A26.json",
          "sha256": "02d74511d42bc64a770f1a0368c84199552dbddc31778367498eea3e887dd146"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_T1_A29.json",
          "sha256": "135781177f76aadf8abd0a4520b74b78fbcb30942a91660b7991fefb1176c02d"
        },
        {
          "path": "results/alphabet2_969_20261103/PILOT_FREEZE_T1_A30P.json",
          "sha256": "566acacccd32058ea941f937fde7b2ecb4e81bef73001294595b899ed628118e"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCES.json",
          "sha256": "c792a6f28ff10b53775e4b1bd0302cd57b61b5998a76f33c0a004add1d1b9f29"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_CONSTRUCTION.json",
          "sha256": "e8761ae174928fdeb7712b8a129b2202293a337ceba9424f14194b2bd28bdc33"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_CONSTRUCTION_FREEZE.json",
          "sha256": "7cde235e513cbcd3908149c7f6f99d7dd6a929edc235543d92290dd2249a9b6a"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_CONSTRUCTION_FREEZE_ABORTED_SEAM.json",
          "sha256": "025db1a7da388cdf3981d0014ce5c67c2c0dac68d97cc18a57c468fa092a85dc"
        },
        {
          "path": "results/alphabet2_969_20261103/SOURCE_FREEZE.json",
          "sha256": "de110d6203ce475acb214ffb947a98becea234963edc4bdcfa80201b1c922394"
        },
        {
          "path": "results/alphabet3_971_20261103/EYE_FREEZE971.json",
          "sha256": "168fe877df2cdc060c389ce367a80a3c7d41c436453aad162dd672513dfc2ad5"
        },
        {
          "path": "results/alphabet3_971_20261103/FRESHNESS971.json",
          "sha256": "609652162d5210182b795cc0300896daaa5a4656aa6762d87cc5668b70729158"
        },
        {
          "path": "results/alphabet3_971_20261103/FRESHNESS_WINDOW_RECOUNT.json",
          "sha256": "b044a916b878b96a33f8e9751513e87fa1a2a7ff14a0d7285ee10a316ea28b4a"
        },
        {
          "path": "results/alphabet3_971_20261103/K1A29_GATE_FREEZE.json",
          "sha256": "a9b899cb48e1e5830aaadbfce2fddaa33cddd9b2f470704564f748054001ce56"
        },
        {
          "path": "results/alphabet3_971_20261103/K1A29_SOURCES.json",
          "sha256": "63b8c0fe97ceaa38e9c05eaf71427d96f38bec51a7c68b855306ee59921ce833"
        },
        {
          "path": "results/alphabet3_971_20261103/K1A29_SOURCE_FREEZE.json",
          "sha256": "b9d3e03e847abe71638876d773bd49c4aa8ac537aa44b1414c590f2ec85480c9"
        },
        {
          "path": "results/alphabet_967_20261103/COST_FREEZE.json",
          "sha256": "930959bf62b62cd61f41cb35383ff99eeeebe98a839b3def4d8b61f8bc70e8b4"
        },
        {
          "path": "results/alphabet_967_20261103/EYE_FREEZE967.json",
          "sha256": "18b68b5a1a01fdff3a2bd45090161cb5c0f4a956f521b8d881a2ce3d405133e1"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_PN_A30P.json",
          "sha256": "7100c00b2b425115e5fc907f0d968a77fe340d98830ac683f583b761b0e36680"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V1_A26.json",
          "sha256": "13b7dacd358da40d257d07758fb396577d3c4c9d00fbfe2fc745466a638662e0"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V1_A29.json",
          "sha256": "0cd651df3fe4bfab654dd77de98da0e925339d25bb03ffabe3438c20c1e28074"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V1_A30P.json",
          "sha256": "57d9a95c691e1cf8dc5dcc7efba7e22b6c513330ac4e3c8c00f9fa739eb03466"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V2_A26.json",
          "sha256": "e3bd1d67d7c2760b38d7fd1e23f8f463bc5073b629e48a57eceb453853e4ded3"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V2_A29.json",
          "sha256": "ab8c37744e808e82692f7cafefa4b8cb02e365710ca4fbc6faa853ba1b3faf2c"
        },
        {
          "path": "results/alphabet_967_20261103/GATE_FREEZE_M63_V2_A30P.json",
          "sha256": "b9ee163b91b6b44378bfed355d71a34c86aad51784ebe0a42bd7f5d4d6a5e1b8"
        },
        {
          "path": "results/alphabet_967_20261103/MISMATCH_FREEZE.json",
          "sha256": "9d137b3831c4d54605aeeb7acf91578b63ac89b712234a0bedd848f726ba90c4"
        },
        {
          "path": "results/alphabet_967_20261103/MISMATCH_FREEZE_ABORTED_ABI.json",
          "sha256": "3c36c083991f7478f214baef7b806a1d75b38bf647c124bc8ad5173db9891b5b"
        },
        {
          "path": "results/alphabet_967_20261103/MISMATCH_FRESH_FREEZE.json",
          "sha256": "13086e8be83654a8b2f15481112b27666bb4d23c0efbfb21ffc439ac66a8ef78"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_DG_A26.json",
          "sha256": "a36d731459845107f7dad4101ecc365c9af36ba2aa4979e203c3f69f9696a29b"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_DG_A29.json",
          "sha256": "3b24810bfa814ee5718fec4eedab2023adf23d749690029d8ffed95d27aec942"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_DG_A30P.json",
          "sha256": "ff27d0e53e76f06927f5a6554a8f0e2591fba75282a7eb795a6d45299eea150e"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_PN_A30P.json",
          "sha256": "7ae670ef84a2c49af32e6bafc2de2aa5b2fe540769eab271baa2da3bd30406a6"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_R1_A26.json",
          "sha256": "dce56323e0cd2cb0f296e2a03a56d8b7d8b8a9fef7f04f85e1e969a7d2432ceb"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_R1_A29.json",
          "sha256": "d4795755e13e041f66cdd7b0770f131b6b97d9bd64bda6b339447ba8868fc0aa"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V1_A26.json",
          "sha256": "c6cf4a576d73f494cb024eb21d6ccfb04a8263917ea14124787170d00494fc36"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V1_A29.json",
          "sha256": "43687fd4cd36aee4839ca286521379978bfb34318c12304e76e4697af6d709cd"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V1_A30P.json",
          "sha256": "97f0d0b0aa311c0f0caaa81f84d6012ebe8dc25ba3fdf77718bed7bb6062df66"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V2_A26.json",
          "sha256": "25abd1be935f9d3f63e1fcc2ba33b92d0ea3032a1f376b13c933c5c0dc17d04a"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V2_A29.json",
          "sha256": "543058d87b720587637bb93e680f627793d69e97571d76d780d1ba02ab0db4b1"
        },
        {
          "path": "results/alphabet_967_20261103/PILOT_FREEZE_M63_V2_A30P.json",
          "sha256": "0a9324eed7b9a990417b684972136174c996724f090bb112c32ae42a720cadd5"
        },
        {
          "path": "results/alphabet_967_20261103/SHORT_COST_FREEZE.json",
          "sha256": "4f40360f584e6945618433fd8ca3e85badeadd8eed4bb7234c0d3c2f32c7a5a1"
        },
        {
          "path": "results/alphabet_967_20261103/SHORT_COST_FREEZE_ABORTED_COPY_PRECHECK.json",
          "sha256": "f244f3c6bdb5eed6b15f4c1dc228702d3fc2eaefbaa0f4ecf7d2215c18511d6b"
        },
        {
          "path": "results/alphabet_967_20261103/SOURCES.json",
          "sha256": "15f14014639b99ef636352ea3d021ae5bf83d8972941d500ae1bbad8eeb7bce2"
        },
        {
          "path": "results/alphabet_967_20261103/SOURCE_FREEZE.json",
          "sha256": "a3a292f81de656b22f78de1daa934301ed2c411c9ec8e05f093119cbe64cfe51"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/ARCH_FREEZE992.json",
          "sha256": "1f7d008ce007849a9ce2e3291b4fdd672d3a4f214fe2bf767b6f45aba8a7db02"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/FREEZE_PUSHED992.json",
          "sha256": "0072b72b8af6b842f8c60f7189e214d96ac9f867fa40f38cfd1c5e50cd640fcf"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/GATE_REPLAY_FREEZE992.json",
          "sha256": "9193f5e5a9a00ab29bf268942367329bd9d8c27b9aa3ead62a327a03901b68f0"
        },
        {
          "path": "results/cl_fn_redteam_992_20261104/REPLAY_FREEZE992.json",
          "sha256": "9c5362f2c26e36d48225a6ec1a43c651d870f7b66f7806e811017ee90c037ea6"
        },
        {
          "path": "results/cl_lookahead_988_20261104/DEVELOPMENT_FREEZE988.json",
          "sha256": "ab5913c7521fac67d09df4e1743bff9de1ed6d7952789428b1fa060f1fa131ae"
        },
        {
          "path": "results/cl_lookahead_988_20261104/FALLBACK_FREEZE988.json",
          "sha256": "3dc311bc98962b866c265df5ce39c4898462d1bfdd61317c163fd828c1e9fb54"
        },
        {
          "path": "results/cl_lookahead_988_20261104/GENERATOR_SOURCE_IDENTITY988.json",
          "sha256": "8857c0829efd896830b658837cdd08108ced6e1e73d7ee501ea01fa8347d108d"
        },
        {
          "path": "results/crib_drag_985_20261103/PILOT_FREEZE985.json",
          "sha256": "2a2e29ee981a2e20a7cf237e2c272d53d04df54b16ea40b3618d502ec8bbd8d4"
        },
        {
          "path": "results/crib_drag_985_20261103/RESOURCE_EXCEPTION985.json",
          "sha256": "4a904b3277447576b680c09ecebcc2c1d9122c067e77190bc7bbdb2c1e911ee8"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961.json",
          "sha256": "25c3bcbc3547b4f29ce881b19a02492ffd8fd1264ec3fea958c49ee563a0649f"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH0.json",
          "sha256": "c4077fc4a9f9c4f2b1855360269be8bafc8a531a6cd98b35920df3e4f2332a70"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH1.json",
          "sha256": "e8b03a310367eca7d682d61d31edeb290020e27d60e1e2e25fd1f0f471f4f7b3"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH2.json",
          "sha256": "94f4e3a8f81256bb13db5e4d7adcb61f9ba9215dd5c705956433fcf824b2c8f6"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH3.json",
          "sha256": "deafc58dbe2f377d03db874be400994e20c4ffd2a314df368a7ef5b9a7f68f36"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH4.json",
          "sha256": "d28ae35f14f804bb72555d701d7ad71ab7fecd5a153e78c1b276b867bf4c6217"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH5.json",
          "sha256": "6b3162d2779cf17a1f92d3789f9e07c4216a33793cf81fde543c92f78b0fd588"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH6.json",
          "sha256": "e0468c47538e94a26dbcd7dbfb201b1fb8c037baaa53b4726e1cac789a971048"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH7.json",
          "sha256": "d01203dcd0dafc10b1544fcbedccc641af01a76a1b0c3c97d4a72d5c4ae34914"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH8.json",
          "sha256": "119e2a43f1f46f6c14a7cb4f300ce82c41cefcb68ac24f558f9ae4869464d7eb"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_BATCH9.json",
          "sha256": "25c3bcbc3547b4f29ce881b19a02492ffd8fd1264ec3fea958c49ee563a0649f"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2.json",
          "sha256": "d1594582950d85b0f422651f1c9dbca6fdc5194e31a5e21ef7e879f53a8955f4"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2_H3O1.json",
          "sha256": "1c13c2b5a087f6a221de85169baf777ffeb8239250e456b3c900587f5b4f9f93"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2_MORE.json",
          "sha256": "3f2c6716161953a2cbf0327133066751de3b7e814aa125ac823f24336880d7c4"
        },
        {
          "path": "results/deck_naming_961_20261103/EYE_FREEZE961_T2_OWNER.json",
          "sha256": "da31c0f57734c3b18b605190b67f308d7d03ba690fd4832d3b2203165c2c19b7"
        },
        {
          "path": "results/deck_naming_961_20261103/PILOT_FREEZE.json",
          "sha256": "7eacf4ceb6a9045f048fa3f1df294a2789530900b1d173abd8569f170f9b6582"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES.json",
          "sha256": "991787c5a8bdea8537dc520aad82ead12bed6008e798006abe75e20f7c8cdab5"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES_R2.json",
          "sha256": "764cd2793b84367259d2dd972f77ad8805a483f2fa1811e5f032aef7b3a80857"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES_R2_VALIDATION.json",
          "sha256": "06e9f3e109fcfbf07c4ac9a94e35510a4b1415531f782fdbbfa6a04a24fdf838"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCES_T2.json",
          "sha256": "008c2e549fa21348955e012020ea3848f2c8ca0798208548eabeabbe104fd033"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCE_FRESHNESS_ADDITIONAL_AUDIT.json",
          "sha256": "fe49d36f8b36b8c413bad99b6b6383144bbb92c3885a3bfbecaca4d290a3a350"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCE_FRESHNESS_HOLD.json",
          "sha256": "b65d20de0396fbe2960011db29f558507a8e29adafb9337e744c952c73c08244"
        },
        {
          "path": "results/deck_naming_961_20261103/SOURCE_REUSE_IMPACT.json",
          "sha256": "0d4dfb620f623c5dc5c4435f923c3503e472ab0dac32855046521b6a710e852c"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/EYE959_FREEZE.json",
          "sha256": "62140c925e808e287263be16d3c12d122223606a8b62d4e52569bb8ded00858a"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/GATE959_FREEZE.json",
          "sha256": "b2b4dc3e783d208eba6e744b27c25b22ab2b8fa48865986ee5094869c61eefa6"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/GATE_SOURCES.json",
          "sha256": "33af4e24a3d5a18641e5cc02056a58d944b182c8c27e22aa63d51ae30696f70d"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/REPLAY_FREEZE.json",
          "sha256": "f17a809fc4f4f81ecae357221d71616eae797e8945e92f0292f8e20104ec7242"
        },
        {
          "path": "results/eye_framing_redteam_959_20261103/SOURCE_FRESHNESS.json",
          "sha256": "112067f2f5b01ea31ffe431044e9b2c82311a4f6ea792f2f21f5a741e0907ee6"
        },
        {
          "path": "results/fn_beam_977_20261103/H_BOOK_LEAK_CHECK.json",
          "sha256": "902ebe575318ae6339e5b7bf4c55a626a71e7f739a5090e21c3d71e1cb6eb0f2"
        },
        {
          "path": "results/fn_beam_977_20261103/PILOT_FREEZE.json",
          "sha256": "40c38ff315e717e12be94eb7608cfad7048512469574c263cbbad5a102c91d14"
        },
        {
          "path": "results/fn_beam_977_20261103/RESOURCE_SUMMARY.json",
          "sha256": "e4c1b52bcc75be1d5163a2217275a2eead5878dc5fe11337953289da62a67b4f"
        },
        {
          "path": "results/fn_beam_977_20261103/SOURCE_FREEZE.json",
          "sha256": "3adadb2a5113368c381d5fea0c86232508a3a85d64bf2a9a079922663b6b066d"
        },
        {
          "path": "results/fn_obeam_979_20261103/PILOT_FREEZE.json",
          "sha256": "e05174b095cdd9e4c035585c5fb55d851a7ba596245494acfde96feeac5cffc5"
        },
        {
          "path": "results/fn_redteam_976_20261103/LADDER_FREEZE976.json",
          "sha256": "4b8b1f089e34e6497bc48e37af2085971162c07dee6f4c66d8e5a30aba138bef"
        },
        {
          "path": "results/fn_redteam_976_20261103/RUN_FREEZE.json",
          "sha256": "5ca10aeb5424bee4718ee21cba6797e244d7e0e228be6937146be24110b4c79f"
        },
        {
          "path": "results/free_naming_crib_972_20261103/LADDER_CONTROL_FREEZE.json",
          "sha256": "94af356701d4721dbf51bac8a75bf4c6399421ce22255e4f45e6ecb89afe29f0"
        },
        {
          "path": "results/free_naming_crib_972_20261103/PILOT_FREEZE.json",
          "sha256": "e240c6023eb4b1bc922be376f8f78001431ddd1fc712ec60a725e0496b92e6ea"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE991.json",
          "sha256": "8efe033cb48addfaa9cab7580a9d4133ca2abb569ca52a5cb0ed9f2b5a6967c8"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE991_V2.json",
          "sha256": "0d2348abb4c35447a3d798e072757d14fa77d6a8e4ac635b531f35bf6895b87a"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE_PUSHED991.json",
          "sha256": "1eadbc9b40d3c2be03f9ca5c335966eb9c292b218f5ff54376f2b81d092bab07"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FREEZE_PUSHED991_V2.json",
          "sha256": "c4b644193b795411602432fe566d05613f71c606a26f00461c42698aee295a77"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS991.json",
          "sha256": "6f283e8d2cca192006e4c45b6285c3ab2d52be1d2bc3a194dfc7533b6556ee21"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS991_V2.json",
          "sha256": "49a87862ad4dc5db723b62c29a6d4d3c265651add830c067d7cf4e90747417f9"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS_CLOSE991.json",
          "sha256": "3c8c9adaa178b9459bf768ffc164487b8cf9d0aedb4b17814d29ad5103f7ec50"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS_CLOSE991_V2.json",
          "sha256": "3c8c9adaa178b9459bf768ffc164487b8cf9d0aedb4b17814d29ad5103f7ec50"
        },
        {
          "path": "results/free_prior_menu_991_20261104/FRESHNESS_PRE_GATE991.json",
          "sha256": "5007e57012024806c90630bd01653b76f867dbe5c5191fa5f842024a3fa5fe10"
        },
        {
          "path": "results/free_prior_menu_991_20261104/LADDER_FREEZE991.json",
          "sha256": "8b896e2f99888fdbe19905b52456259e4c1c7e65a4a3328f9f74eb3720e399ea"
        },
        {
          "path": "results/h3_a27_963_20261103/ADMISSION_freeze_and_eye.json",
          "sha256": "1b65f7e58fa6462df25d0f6e2c960ee60b7147539b466b6f8114ee838392bec5"
        },
        {
          "path": "results/h3_a27_963_20261103/BOOK_PINS.json",
          "sha256": "24751f17361ab26cf6eaf1dd3c5d61ebb2734906700f5dd7d959553695e75dc9"
        },
        {
          "path": "results/h3_a27_963_20261103/FREEZE_PUSHED.json",
          "sha256": "2d3b2ae0dd8061c2c13851aa38887666b6da3c37427f69858b5ec73c263f8cbd"
        },
        {
          "path": "results/h3_a27_963_20261103/FREEZE_PUSHED_H3.json",
          "sha256": "2d3b2ae0dd8061c2c13851aa38887666b6da3c37427f69858b5ec73c263f8cbd"
        },
        {
          "path": "results/joint_longrun_962_20261103/BOOKS.json",
          "sha256": "550627467ab8afb092aebec98b9025aaf82cf597f45b018ec938bceb82eae56f"
        },
        {
          "path": "results/joint_longrun_962_20261103/FORMAL_CODE_FREEZE.json",
          "sha256": "7746fe8d0a6020f56eb3bfe1b85ac58f0ac70ed3f6f0b88c99024405fac26740"
        },
        {
          "path": "results/joint_longrun_962_20261103/RECOVERY_CODE_FREEZE.json",
          "sha256": "4af64e98b3a993a32d8b82cc24ac40d3ab3be1f24884f9f4621c31ab30736d16"
        },
        {
          "path": "results/joint_longrun_962_20261103/RESOURCE_NOTE.json",
          "sha256": "e3749826c5ff20b163bd433dbf305c58bf42c4657bb7770f19f9fa2dcb6dcc5b"
        },
        {
          "path": "results/joint_longrun_962_20261103/STAGE_G_BOOK_PRECHECK.json",
          "sha256": "c0e4a49dbf630f3eed46a732be0c2fd469f3444acedffc256d6f3a9a6efa92ae"
        },
        {
          "path": "results/joint_longrun_962_20261103/STAGE_G_FREEZE.json",
          "sha256": "778a912dd3a21e4914019b5c5e30b197ac299e8a73f585ca45c06f517d38bbf0"
        },
        {
          "path": "results/joint_longrun_962_20261103/STAGE_G_REQUEST_SOURCE.json",
          "sha256": "de7e82a46d1af633f9c09bca35cfffdda9154a5742c64406df35d6403bfe1343"
        },
        {
          "path": "results/kp_redteam_965_20261103/RESUME_FREEZE.json",
          "sha256": "e4a5d4bab4bd6007dbcb50fc322f7c5e4464e8c34f617b7ce338e40772387456"
        },
        {
          "path": "results/kp_redteam_965_20261103/SOURCE_PROVENANCE.json",
          "sha256": "5365df8b52100dbf62c63ba6fb615e69c82ec60f5d45a7777da520a55b1b9c87"
        },
        {
          "path": "results/leading_free_naming_981_20261103/LADDER_FREEZE.json",
          "sha256": "f8313fa02c928dd941bc1f2287e988c6f4634c940543f6d3621b201762a2c0c8"
        },
        {
          "path": "results/leading_free_naming_981_20261103/SOURCES.json",
          "sha256": "fdeb92b3baf95db75c2c34f4e5d3f1923e4549d87d102da0ddcd6eddd2440215"
        },
        {
          "path": "results/leading_free_naming_981_20261103/SOURCE_FREEZE.json",
          "sha256": "b8fc1af4cdde65ce18c0c87d98a5018e71b8a3f3c6bca01c3634c545a7b19429"
        },
        {
          "path": "results/leading_free_naming_981_20261103/WHOLE_FREEZE.json",
          "sha256": "5fb6768f706869ea218a3b1ebb5e3043820d588bbf84f4750de2d6470aeef4e1"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FREEZE984.json",
          "sha256": "d088c97462b253fcd6cc4b2539dbc992f9e9a66d25245302d0a88e3ed042eccf"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FREEZE_PUSHED984.json",
          "sha256": "5778959a02c73363c553ed837cadc2804d3e47a6cca3a8f21c4cf8c2ea00386e"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FRESHNESS984.json",
          "sha256": "c89773ce7b17acfd293b77e8878babb7703cdf30a1248c044d492dd70b9fc1f2"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FRESHNESS_CLOSE984.json",
          "sha256": "012508a14b596d4d96b8eb01055557c71f37fa67254d601fcb8fd738961acedd"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/FRESHNESS_PRE_EYE984.json",
          "sha256": "012508a14b596d4d96b8eb01055557c71f37fa67254d601fcb8fd738961acedd"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/PILOT_FREEZE984.json",
          "sha256": "6cca994b1e85f5bde23479d9eb05c1f2be6bc486f4c6403c2f894308a4a1fc4d"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/PILOT_SOURCE_PINS984.json",
          "sha256": "cce416cd8dbc3bace7c923349d747f2c7ed3014cbc0eecade7c0b5a50a925e64"
        },
        {
          "path": "results/leading_free_naming_menu_984_20261103/SOURCE_LIST_COVERAGE984.json",
          "sha256": "0e388911cc13cbb095e315e49cce207d8d42bb704a5860502fce513ad66e50a1"
        },
        {
          "path": "results/lm_tied_one_978_20261103/BASELINE_BOOKS.json",
          "sha256": "7f19a7d89ec0f1462ca2db3a29f9c8e7befc0e9a787de06480cc35fdebd9a05a"
        },
        {
          "path": "results/lm_tied_one_978_20261103/BASELINE_FREEZE.json",
          "sha256": "1c3c68e7f12e8bc09e37b84d460b2b4316a3419b849a876462c81392069c4fe4"
        },
        {
          "path": "results/lm_tied_one_978_20261103/MODEL_FREEZE.json",
          "sha256": "2e43c25ae268b3b312bba3bb191c19b806f6fef987273bf0dcf4c4134c3dcbab"
        },
        {
          "path": "results/lm_tied_one_978_20261103/PILOT_FREEZE.json",
          "sha256": "741ee8537f265e503c78ebf2ed319f0e350505d8ce9ba97070df5bf40ad3aaec"
        },
        {
          "path": "results/lm_tied_one_978_20261103/PIPELINE_FREEZE.json",
          "sha256": "af5508e0151c3528fd6b755b551f49b035c6513898ed159ba3f050f36f49037a"
        },
        {
          "path": "results/lm_tied_one_978_20261103/SOLVER_FREEZE.json",
          "sha256": "952c1940202c77d13aaa0a4c4cc3386441c3790a76e8d9c331a98fe2dbfa2e1b"
        },
        {
          "path": "results/m65_completion_966_20261103/EYE_FREEZE.json",
          "sha256": "c9aac02f6b1f5e0f281fdac9c3ba95a0b68dd0112d2682d53195321f33264cd1"
        },
        {
          "path": "results/m65_completion_966_20261103/GATE_FREEZE.json",
          "sha256": "c2b0455e90fde3127cad661d5acf0dbd1a4272dba8d41cc07ead2779add26913"
        },
        {
          "path": "results/m65_completion_966_20261103/PILOT_FREEZE.json",
          "sha256": "e6759ad7d06a68bddc4885a909cf5141dc19dab29cae329fd0d3606b6b60f280"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCES.json",
          "sha256": "22d86438e47649d5c2bcfe70a945ef6c146f977f5754abbdcf0e7cd072ae70dd"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCE_DOWNLOAD_FALLBACK.json",
          "sha256": "cb69920dfefa79a752f92a388ae41036991636466dc9f3a57825ebf225fdac73"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCE_PREFLIGHT_CORRECTION.json",
          "sha256": "75ad44694c9f090ba9f5df67343237798b77b6d8ff092ed419f7d8d6073ab4f7"
        },
        {
          "path": "results/m65_completion_966_20261103/SOURCE_PREFLIGHT_CORRECTION2.json",
          "sha256": "21cd04f3194f64e374ed235fae23811f1c275ba7f84368c1c3da8c7ee5b6b302"
        },
        {
          "path": "results/m69c_989_20261103/FREEZE989.json",
          "sha256": "1200fa33e1d8d6c8061cc94482f8cb9534e93e5ad6373267c598295ed3e599ee"
        },
        {
          "path": "results/m69c_989_20261103/PILOT_FREEZE989.json",
          "sha256": "5d9899f5a5d9525914c7d5534e151dec7f12dd27d1d82804ea3b84aaf8266b15"
        },
        {
          "path": "results/m69c_989_20261103/PUSHED_FREEZE989.json",
          "sha256": "54ede1cc071acfdb603c1b7881504f218526fe582e2bb5fc0ba38d74a6161baf"
        },
        {
          "path": "results/m69c_989_20261103/SEED_SOURCE_REPLAY989.json",
          "sha256": "f04219693518e5266ea3c6e06c62bc151d15c28bd27fb89158e631789a13d975"
        },
        {
          "path": "results/m69c_989_20261103/SOURCES989.json",
          "sha256": "013224078338a26ab1d0262e85093dd81f3ee1920979e12b7a0b25354d899cc2"
        },
        {
          "path": "results/m69c_989_20261103/SOURCE_ALLOWLIST989.json",
          "sha256": "fe719a613773d5b6bfe5b3b002693fb18c877df2fc13314b2b6fafc377a7d66b"
        },
        {
          "path": "results/m69c_989_20261103/SOURCE_FREEZE989.json",
          "sha256": "0754f19e2108843da21e877252da284ba1d74b7f3a8dac3cde4736e2463f16dc"
        },
        {
          "path": "results/m69c_989_20261103/SOURCE_PREFLIGHT989.json",
          "sha256": "41f0908143954a1ad666d4d39d67b71befee6f881833242327d526f8652e3dcb"
        },
        {
          "path": "results/map_tied_naming_973_20261103/PILOT_FREEZE.json",
          "sha256": "7b7cc308672a4175ff578973da81df0d726c426adf890584aecb806296fdcbad"
        },
        {
          "path": "results/map_tied_naming_973_20261103/RETENTION_FREEZE.json",
          "sha256": "6c74629bfca7cd7c63c1f6422f136c9971874b948235771d58d7706807fa57b6"
        },
        {
          "path": "results/map_tied_naming_973_20261103/TIE_FREEZE.json",
          "sha256": "9c516354bba9c7ab4c8e0208b1c432bbb251a172897ce31b101061f1fb43c923"
        },
        {
          "path": "results/marathon64_20261103/EYE_FREEZE.json",
          "sha256": "7a7e44773d0d37e9c3527505debed6a4290504e2954b6448e1832ccd326a7a36"
        },
        {
          "path": "results/marathon64_20261103/GATE_FREEZE.json",
          "sha256": "941784b15fe1be35c46d5fec3459fb94f8da3a619931bc61d8fa4c7692b750d1"
        },
        {
          "path": "results/marathon64_20261103/PILOT_FREEZE.json",
          "sha256": "9a8b6be950ea73ef57b36a7ede2cab5fb905aeeff007dda5e0e9bfb95d02a118"
        },
        {
          "path": "results/marathon64_20261103/SOURCES.json",
          "sha256": "55484e7b5ed1bdd87fe0673fc51886261ab9ce68ad4a02b5967244167776557f"
        },
        {
          "path": "results/marathon64_20261103/SOURCE_PREFLIGHT_CORRECTION.json",
          "sha256": "c8e16834be3064114a8c4c88b94b9a49a73b782f12e322d0c95eb0a780750a63"
        },
        {
          "path": "results/marathon66_20261103/AUXILIARY_FREEZE.json",
          "sha256": "307798eff34fa1cd539c1681a27c1642625ee4d90ed8b92aa0b6c92d971dc478"
        },
        {
          "path": "results/marathon66_20261103/ENGINE_FREEZE.json",
          "sha256": "959e97f0b4dd13ce99a7ec20951bf746ef93d458b35292a314c8d1cc76865385"
        },
        {
          "path": "results/marathon66_20261103/EYE_FREEZE.json",
          "sha256": "d5eb912f5552198c4501a1cd0a6d394f713fff5a93e28f69570b762d9f45d1dd"
        },
        {
          "path": "results/marathon66_20261103/PILOT_FREEZE.json",
          "sha256": "c2ee8731ff453aa673498084c7c213576e0b1aa35e6db0b32b9e057dd83ceb4b"
        },
        {
          "path": "results/marathon66_20261103/PUBLISHED_967_SOURCE_RECEIPT.json",
          "sha256": "27820cd8c2410fe9fe74e25e45edcf69a0e8bb1b9a4ac39b534231110703c5f6"
        },
        {
          "path": "results/marathon66_20261103/SOURCES.json",
          "sha256": "92a3269e19da399de6a6273064fc3da52649015f06f206610965ff0c47d14da5"
        },
        {
          "path": "results/marathon66_20261103/SOURCE_HISTORY_AUDIT.json",
          "sha256": "28acbc39dd193292d3ef59160b5a34f22f5cc801bdbc7b8b1624e9cdfec0f72e"
        },
        {
          "path": "results/marathon66_20261103/SOURCE_PREFLIGHT.json",
          "sha256": "0f4e6a49e5fa1acb6dce8a11caf534987f91371241ecd4226f1eb952a14b9adb"
        },
        {
          "path": "results/marathon67_974_20261103/ENGINE_FREEZE.json",
          "sha256": "1bedf418d91ae541ccee1169a68289943895dc713bb4a55881c63901491b3250"
        },
        {
          "path": "results/marathon67_974_20261103/EYE_FREEZE974.json",
          "sha256": "b9188eeec19db4f6c71eb047d2fdb36a89b854fa4ffcb8b47eb2cc0316a3f4af"
        },
        {
          "path": "results/marathon67_974_20261103/GATE_FREEZE974.json",
          "sha256": "e254a2b9fa03408393a15318bb3b26433d0ca3e35883493c291de9e818ca9874"
        },
        {
          "path": "results/marathon67_974_20261103/PILOT_FREEZE.json",
          "sha256": "860f79fbad8930168d814cab511498602720956d9ba8ce9ee189718e52746757"
        },
        {
          "path": "results/marathon67_974_20261103/SOURCES.json",
          "sha256": "2c92710b57a4c0f4653d221909124e4931eb77abf50bf06f4c11a34c830f9169"
        },
        {
          "path": "results/marathon68_980_20261103/FRESHNESS980.json",
          "sha256": "4ad677bb08c12b54816d493e1684e73c769b5d0823d2dbe9f0ca028b45a03ed7"
        },
        {
          "path": "results/marathon68_980_20261103/PILOT_FREEZE980.json",
          "sha256": "20b3e78fe5477f8e419a9eba1699aaeb454f0dca1954fa447901befa22857b40"
        },
        {
          "path": "results/marathon68c_982_20261103/FREEZE982.json",
          "sha256": "136997b3b936d165ff072472a86940ddf87db49513309064a2673f26ab9fd06e"
        },
        {
          "path": "results/marathon68c_982_20261103/FRESHNESS982.json",
          "sha256": "c2d27079c8ce4b2ae5d28cfd6c9289c82300a8c66afb17d4097f50435998c9cd"
        },
        {
          "path": "results/marathon68c_982_20261103/FRESHNESS_CLOSE982.json",
          "sha256": "90d8a4d1a1d244203a17730b9386add89c0b36432f386f58d3c82ccc084325f9"
        },
        {
          "path": "results/marathon68c_982_20261103/FRESHNESS_RULE982.json",
          "sha256": "f9f8a091c5a80bf76bb93d1d729701aacaf95d621b05e2399c3fc1b8da7d1ad3"
        },
        {
          "path": "results/marathon68c_982_20261103/RESOURCES982.json",
          "sha256": "394ce37a7900cf2af90fb49668c11bd73aad038c823273689759d43eecca9c8b"
        },
        {
          "path": "results/marathon68c_982_20261103/SOURCE_RECOUNT982.json",
          "sha256": "b5acf34b379c64415fec060dfe6444b3e07afc01644d0f569a694d0709063761"
        },
        {
          "path": "results/marathon69_986_20261103/FREEZE986.json",
          "sha256": "352348450f54ba3486388cc5f6e1554175cadc9ba96b38361a370c6f33dc3f5c"
        },
        {
          "path": "results/marathon69_986_20261103/PILOT_FREEZE.json",
          "sha256": "5f651465a8040f69819131cd97bf8994e03d2e6f3e532b5b9c273e1206ed5788"
        },
        {
          "path": "results/marathon69_986_20261103/PILOT_FREEZE_V1_UNCREDITED.json",
          "sha256": "fbae128f5d7dbbd6952becb42c880dd19066853b14665259412f89cbc6a582be"
        },
        {
          "path": "results/marathon69_986_20261103/PUSHED_FREEZE.json",
          "sha256": "e3033ed0e8c6bea4fb588b135c98b577f01e0514d7c13e84bea38ca379117ea3"
        },
        {
          "path": "results/marathon69_986_20261103/SOURCES.json",
          "sha256": "d8d9391a72b00d9bf39cdd59b7ceee750e5a646ed3cc0659366dbaa8bf2f5b3f"
        },
        {
          "path": "results/marathon69_986_20261103/SOURCE_AUDIT_ALLOWLIST.json",
          "sha256": "6ac4d2b7bcf2f67384e94ef74267bc372e25c3f9fb1c337a44b9cbff98327b71"
        },
        {
          "path": "results/marathon69_986_20261103/SOURCE_FREEZE.json",
          "sha256": "57ce92e930f4dc90c9bf25246e2dcbcf239af65b4ed84bbc583178f2fd9fd757"
        },
        {
          "path": "results/marathon70_990_20261104/EYE_FREEZE_PUSHED990.json",
          "sha256": "b19af8ea187e4276bb92aeacb930b415bf5051881f973a58658c19d957a648f0"
        },
        {
          "path": "results/marathon70_990_20261104/FRESHNESS_CLOSE990.json",
          "sha256": "9d4b400c5183a23cf96a88b1e97e1a6565d8573d2f38d5c7d4e82d197cebe10e"
        },
        {
          "path": "results/marathon70_990_20261104/LATE_SOURCE_AUDIT990.json",
          "sha256": "253aa5e7ecbae0be3cc9f2da2bc8725cd72ecf6603f8d4220cfe4b4147c8f6d4"
        },
        {
          "path": "results/marathon70_990_20261104/RUN_FREEZE990.json",
          "sha256": "3e94a2183432ca14fd57d57a3488430424395f4b262a66652315f18139babc57"
        },
        {
          "path": "results/marathon70_990_20261104/SOURCES990.json",
          "sha256": "2b1a538ced379714d08e92cf9b3946377c9de56add1c501851512426eb52f6dd"
        },
        {
          "path": "results/marathon70_990_20261104/SOURCE_FREEZE990.json",
          "sha256": "203c14faa1223e61628e3927ad846c7d09dfc1fffd0c00211d43135ebf1edd66"
        },
        {
          "path": "results/marathon71_996_20261104/COMMITTED_BOOKS996.json",
          "sha256": "cbf83bf96506533c51e366a444e2ff94aaf9f71985b802746a4fdaad4b49d3a0"
        },
        {
          "path": "results/marathon71_996_20261104/EYE_FREEZE996.json",
          "sha256": "5f2e25fa547310402b16aa90feab6e504d68ba3fc7995dba5a43cfb477655099"
        },
        {
          "path": "results/marathon71_996_20261104/GATE_FREEZE996.json",
          "sha256": "8f5440cbb41764ec1b3e19d0628d8913e1aaf69d349711efbb4cc0dfd9b7329d"
        },
        {
          "path": "results/marathon71_996_20261104/GATE_SOURCES996.json",
          "sha256": "192e81296aabfa31c04e955da3eaeebcabd4ec7bde91d6f599415af568993430"
        },
        {
          "path": "results/marathon71_996_20261104/PILOT_FREEZE996.json",
          "sha256": "21d1730782ba725bbb57867da4c44867928d2b6fbc4805e886b88cefacbadd28"
        },
        {
          "path": "results/marathon71_996_20261104/PUSHED_GATE_FREEZE996.json",
          "sha256": "77ef80076dcd495bd2da83a96d53bc8d99095b103c2b92427989bd86e0ffc1f1"
        },
        {
          "path": "results/marathon71_996_20261104/SCREEN_FREEZE996.json",
          "sha256": "3d3a042be213d2f6445a55101535d5a7b8fae2db7523640221478cf7ced6ed32"
        },
        {
          "path": "results/marathon71_996_20261104/SCREEN_SOURCES996.json",
          "sha256": "2555ce2366569510ca5e130f8463ac15ad817f753a9f2d6382bc4db94a24e738"
        },
        {
          "path": "results/marathon71_996_20261104/SOURCE_ALLOWLIST996.json",
          "sha256": "087e42b4dd93d283237b669df88abe3d43752635766027ea914e4a59bbbd3fa5"
        },
        {
          "path": "results/marathon71_996_20261104/SOURCE_SUPPLEMENT996.json",
          "sha256": "3640db876f0ea0a99148ed01f53b5ac431987b1d4120161a3a632aa1f51244dd"
        },
        {
          "path": "results/marathon71_996_20261104/SOURCE_SUPPLEMENT_ALLOWLIST996.json",
          "sha256": "09b94265aa50841d7a2eb5115d5076f05324c3e0c7ec4c20baf765e034b81750"
        },
        {
          "path": "results/naming_1x_995_20261104/FRESHNESS995.json",
          "sha256": "a68548aa7ccc82e6d5d3c79a65faa70b942079261919e8f931756f9c035512ca"
        },
        {
          "path": "results/naming_1x_995_20261104/FRESHNESS_CLOSE995.json",
          "sha256": "c661316c5e4cae363cb904e2642a41e7c5fa35079dec6c361af31c55d34d09d8"
        },
        {
          "path": "results/naming_1x_995_20261104/LADDER_FREEZE995.json",
          "sha256": "6ad385336c80e7a4d7c3e3448fefa8075e2178da65f75bc6a732debd04b39f63"
        },
        {
          "path": "results/numeric_free_naming_994_20261104/SOURCES994.json",
          "sha256": "53c706771e9d070c69ee96ab7010431b29f28120e9b77c5ea86a2c71661807c5"
        },
        {
          "path": "results/resync_mask_997_20261104/EXPANSION_FREEZE997.json",
          "sha256": "b1ad52a6dd7daec8330e1e050d23512bd80817dec2f474ced4cfbaac66850ca1"
        },
        {
          "path": "results/resync_mask_997_20261104/EYE_FB_FREEZE997.json",
          "sha256": "4e8f70769012f8cd500c450dd42e0cb0d94f82ecbe8e00e487e5454be2a0f610"
        },
        {
          "path": "results/resync_mask_997_20261104/EYE_FREEZE997.json",
          "sha256": "2bccba683202965174df5ea1d00a964b81e5181bdc817308a033dff229a93712"
        },
        {
          "path": "results/resync_mask_997_20261104/EYE_LOWER_B_FREEZE997.json",
          "sha256": "709eef519b29c471ed75d9e47f2c8cabbe70f76805fb1083602cafbabfde9cce"
        },
        {
          "path": "results/resync_mask_997_20261104/EYE_LOWER_FREEZE997.json",
          "sha256": "eb07e900bba7d67bc57f8a199842cbfd9a9b55ec6817b51a7682441df5a63b51"
        },
        {
          "path": "results/resync_mask_997_20261104/FALLBACK_FREEZE997.json",
          "sha256": "ebfae12b0895700a6282000c55f8ce158d5058f415036e8a6eb3e3f163e3438f"
        },
        {
          "path": "results/resync_mask_997_20261104/FRESHNESS_QUALIFICATION997.json",
          "sha256": "938c367ace710a313131ea0a4e218df6261e3962340b3d83153ca230e4567b3c"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_FB_FREEZE997.json",
          "sha256": "87198423eab34e748b050806f7f26b0b834305f488f46b20b77ee98be4c4ee14"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_FB_SOURCES997.json",
          "sha256": "a730433a2ac4b6043a2dd6284818b101a0bd9523ff9fb03ea82c9d102198e065"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_FREEZE997.json",
          "sha256": "e3cd00f92f3dadc5f52cea11f8d422b505f2abe8d4503be8cb907d4f84f3ae1f"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_LOWER_B_FREEZE997.json",
          "sha256": "31ec4502eafaf8235654dd748a0f6b6a849616554811600db6ef6293be042c92"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_LOWER_FREEZE997.json",
          "sha256": "c411eff0009ca4cfe5314ba84ae8f390ccade754c622fa132a2e5a49bdaa3cac"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_LOWER_SOURCES997.json",
          "sha256": "899202ef1fef3ab3c8a2d4b68655f8504fc7600304be9db253be3f04ace640ea"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_SOURCES997.json",
          "sha256": "6f8d13206dc447023e9db4d654b822ba92c8a5d698a959cad51d031454d531ef"
        },
        {
          "path": "results/resync_mask_997_20261104/GATE_SOURCES_INITIAL997.json",
          "sha256": "eab45d4b900376946284357ee95206d8ead84be7b2468ba63b2a633286bc6444"
        },
        {
          "path": "results/resync_mask_997_20261104/LAWS_FREEZE997.json",
          "sha256": "c2bd3c0cd5ca204aa0f2ef5f5935948a412065f47a05f8e12f12302bea209b19"
        },
        {
          "path": "results/resync_mask_997_20261104/LEADING_POWER_FREEZE997.json",
          "sha256": "5fd8e34d3c42e769bad9006379ea94a93dea3054e86fd1f7d81859391751236b"
        },
        {
          "path": "results/resync_mask_997_20261104/LOWER_FREEZE997.json",
          "sha256": "dba6be20714f23b06ff5ab3b5edfa00f10d6e0db9bd3d593f301d22d2169d481"
        },
        {
          "path": "results/resync_mask_997_20261104/PILOT_FB_FREEZE997.json",
          "sha256": "bbcc05f5d2303da57873f0dbed77f214824a3688e249a97f00c79abd851dbc8d"
        },
        {
          "path": "results/resync_mask_997_20261104/PILOT_FREEZE997.json",
          "sha256": "f9eaba0a1c0e05456d8e1143abeebc8aa421892ecc85de72cb12200f0aa62fd7"
        },
        {
          "path": "results/resync_mask_997_20261104/PILOT_LOWER_FREEZE997.json",
          "sha256": "b69b738319b89b63d70c120adb707f1b6756c27a93174de5075c07b23819b003"
        },
        {
          "path": "results/resync_mask_997_20261104/SOURCE_ID_AUDIT997.json",
          "sha256": "eb44091a3f1ba161a58b65d5f255e6f9527bd81d791366bbfdba9f12f0982500"
        },
        {
          "path": "results/struct_actions_970_20261103/BOOKS.json",
          "sha256": "b58755fdeea2a696f8ce3b14112a94e8cd701c6fb388476e88b319cba299fd71"
        },
        {
          "path": "results/struct_actions_970_20261103/SOLVER_FREEZE.json",
          "sha256": "51436feb3f69d66f03ff07918b6c6b60068975a513c3582401959d04fb0f11f0"
        },
        {
          "path": "results/struct_actions_970_20261103/STAGE1_POSTFREEZE_CHECK.json",
          "sha256": "d4b8e4b44106f251ab52d19a5ec153ff4edc36d56afad6a3152dc22e8cf8fc3a"
        },
        {
          "path": "results/tied_one_975_20261103/SOLVER_FREEZE.json",
          "sha256": "0f321fc162468b1d439084bec60d2d796844e87f6ec3dc2161e4d240236787d4"
        }
      ]
    }
  },
  "identifiability": "ARITHunrestrictedq allows a common firstletter change inall9bodies, with q_new=q+m*(step(old)-step(new))mod83; allpost-firststatesidentical. Fullreencryptioncertifies everyselectedalternative; noexactplaintextuniquenessclaim for thisnontrivialclass.",
  "nulls": "Unchangedm62/759kernel plus strict959independentblockdetector/certifier. Synthetic18copiesprotected. No seedreplacement.",
  "seeds": "A30pilotsource998510000+1000j+100i+attempt;gate998530000+1000j+100i+attempt;keybase+10000;nullpilot998550000+1000j+i,gatenull998560000+1000j+i. ARITHpilotsource998610000+1000j+100i+attempt;gate998650000+1000j+100i+attempt;keybase+10000;nullpilot998630000+1000j+i,gatenull998670000+1000j+i.",
  "eye": "Oneexhaustivewhole-domainEye search perpassedprior,after4certifiedparentnulls. Neverrerun; legalityonly andexactphysicalreencryption. Printalllegaltext; readabletextstopsresearch. Depthreport-only.",
  "eye_null_seeds": "998900000+4j+i; j5..9=A30A4,A1,K1,G1,CL; j10..15=ARITHQW,TD,RJ,LR,GJ,QR.",
  "packet933": {
    "adapter_sha256": "3db0b9ec465c98549fa1c6f12ce55b2d0757cb611607772e930bcf00c730fb6c",
    "doubles": 0,
    "exact_opening_forks": 36,
    "indexing": "original c1 onward; drop c0",
    "label": "INPUT_PASSES",
    "labels": 83,
    "lengths": [
      98,
      102,
      117,
      101,
      136,
      123,
      118,
      119,
      113
    ],
    "names": [
      "east1",
      "west1",
      "east2",
      "west2",
      "east3",
      "west3",
      "east4",
      "west4",
      "east5"
    ],
    "packet_bytes": 10277,
    "packet_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
    "raw_reads": 1,
    "source_sha256": "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
  },
  "engine_sha256": "131c3af85c1d993bbc26bb1f2b4b40978397fe936d8b43efffebe78dbebafa67",
  "files": {
    "scripts/geo998_common.py": "4868e35f7607849bee2a861d76c3d85506e95a68a102a576944edd9371b0d436",
    "scripts/geo998_search.py": "2af61de70c69555b853677db921784b6ec5d162f5765fd76e791daf0590bab42",
    "scripts/geo998_models.py": "ecd6b89b4bdf6396702c45a20478575a3c636455c7cac7abe1e644d66cd44d42",
    "scripts/geo998_physical.py": "06ba9a255573c55a7405528244a53158eb5de6bd886bf5447ebffcdb314b266f",
    "scripts/geo998_port_source.py": "05448eb168fe92be337e39a3af97e0b7664c4d7fdf608133046a5cf3cd7e5d83",
    "scripts/geo998_nulls.py": "34f95182262fe2b1c83ae57469b3aa82b93531602564e09c6f2f1605089493af",
    "scripts/geo998_extra.py": "fc7feb47b375caefd931a50d8e9f4c8a2999e936de936ddd0f641b2f539b0105",
    "scripts/geo998_arithmetic.cpp": "b03926522083620c70b8810d8402d384d72fdc51881101f8246c053291d4ca23",
    "scripts/geo998_arithmetic.py": "0ca492d9cd94a2d46053e5f86defc33a683c869b66bce6552b4a8c25a65d79aa"
  },
  "pilot_only": false
}
