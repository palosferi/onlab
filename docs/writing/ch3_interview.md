# Chapter 3 interview — the student's own answers, verbatim

Raw material for the text: the student's words, unedited. Claude asks, the
student answers; this file only records the answers. Notes in [brackets] are
Claude's feedback, not text to use.

## 3.5 Egy látogatás menete

**1. Mi történik egy látogatás elején, milyen sorrendben?**

> Elindítom a Tor browsert, aztán az odaadja az egyik Tor versionnek baseline-nak
> OBFS4-nek, vagy Snowflake-nek az adatokat, a TCP dump recorddal, és átmegy a Tor
> circuiten, a Tor networkön, majd eléri a weboldalt.

[Use "Tor-példány", not "version". Order in the code: browser → tcpdump → 1 s →
page load. The arm is set by the schedule (→ 3.4). The network-path part fits
3.1 too.]

**2. Miért indul előbb a böngésző, mint a tcpdump?**

> Hogyha a TCP-dumpot azért indítanánk el, mint hogy a Tor browsert elindítjuk,
> akkor zajos lenne minden egyes pcap file, minden egyes traffic adat, mert a Tor
> browser is lekér dolgokat az internetről, és az összevegyülne az igazi
> traffikkal.

["azért" → "előbb". Optional: the same at the end (tcpdump stops before the
browser quits); DF reads the trace from the start, so the noise would sit where
the model looks.]

**3. Mikor áll le a rögzítés, miért nem fix 18 s?**

> A fixidőablak, mint például az önabban lévő 18 másodperc azért nem megfelelő.
> Mert egy gyors oldalnál az oldalbetöltés utáni trafikot is elkapjuk, ami zajossá
> teszi a forgalmat. Egy lassú snowflake alapú betöltésnél pedig például az oldal
> nem is biztos, hogy be tud tölteni az adott időablakon belül. Ezért fontos, hogy
> csak akkor állítsuk le az elkapást, mikor egy-két másodperce már nem jött trafik.

[Fix the last sentence: the criterion is not "no traffic" but "no new resource
started" (browser's Resource Timing API) for 2 s, max 15 s, then 1 s more; page
load timeout 120 s on every arm. "No traffic" may never happen (keep-alives).
"önabban" → "önlabban".]

**4. Miért utólag szűrsz a baseline-nál és a Snowflake-nél, és miért kivétel az obfs4?**

> Az OBFS 4 híd fix míg a Snowflake híd az változhat. Még akár kapcsolat közben
> is. Így fontos, hogy OBFS-nél legyen szűrő, még baseline-nál és Snowflake-nél
> flexibilisek legyünk.

[Snowflake: the volunteer *proxy* (and its UDP port) changes, not the Snowflake
bridge. Baseline reason missing: unpinned guard, Tor may open a connection to a
second guard mid-visit. Concrete mechanism: every 0.5 s record the ports/peers
the Tor process uses, cut the pcap to them afterwards. Both cases seen in the
pilots. "még" → "míg".]

**5. Mi történik a látogatás után: siker/hiba, NEWNYM?**

> Azért küldök nyúni, mert minden látogatás után mert fontos, hogy a az összes
> elkapás per látogatás különböző áramkört használjon.

["nyúni" = NEWNYM. Add why: independent samples; same circuit = same
middle/exit and latency, the model could learn the circuit, not the site.
NEWNYM keeps the guard, so the attacker's vantage point stays the same.
Missing: classification (ok / load_timeout / load_error / blocked /
redirected / empty / browser_error), failed pcaps moved to `_rejected/`, every
attempt in the manifest, one retry only for network-caused failures, not for
blocked/redirected.]

**4b, 5b, 5c (follow-ups, one message):**

> A baseline-nál azért kell utólag szűrni, mert nincs fixálva a guard relay,
> ezért hogyha forgalom elkapás közben változik, és az elején lefixáltuk volna,
> szűréssel, akkor a végét nem kapta volna el. A forgalomnak. A vágás a
> gyakorlatban úgy működik, hogy browser elmondja, hány resource betöltésére
> vár. És hogyha ez a megadott idő tartam alatt például 2 másodperc, nem
> változik, utána még 1 percig recordol, vagyis elkap forgalmat. A rendszer
> utána pedig lezárja. Ha 2 egymás utáni látogatás ugyanazt az áramkört
> használná, akkor a machine learning modell nem feltétlenül arra tanulna rá,
> hogy mi hogy néz ki a weboldal, hanem arra, hogy néz ki az adott áramkör. A
> newnym ezt a változást úgy valósítja meg, hogy megváltoztatja a middle és az
> end relay-t, viszont a guard relay marad ugyanaz, hiszen az fontos, hogy a
> támadó szempontja ugyanaz maradjon. Aki a guard relay és a forrás között van,
> a mi támadó modellünkben. Egy sikertelen látogatást ugyanúgy elmentünk, de
> egy másik mappába, egy másik helyre. Sikertelenek közé tartozik a rejected, a
> timeout, a redirect és így tovább. Onnan tudjuk, hogy egy látogatás
> sikerült-e, hogy van elkapott csomag, ugyan ott van a böngésző mint ahonnan
> lekértük az adatot, és nem volt kihasználva a maximum 120 másodperc, így nem
> lett timeout sem.

[The "vágás" part describes the stop rule (already in para 3), not the cut;
"1 percig" → 1 másodpercig. The cut: every 0.5 s the ports/addresses the Tor
process uses are recorded, other packets are dropped afterwards (4c, still to
answer). "rejected" is the folder, not a status. "end relay" → exit.]

**4c. Hogyan működik a pcap levágása?**

> Békebb levágásának módja az, hogy rendszer fél másodpercenként nézi meg, hogy
> milyen portokat, milyen címeket használ a forgalom, és minden más forgalom,
> amely nem ezeket használja, az eldobódik.

["Békebb" = "A pcap" (dictation). "a forgalom" → "a Tor-folyamat"; the drop
happens after the visit.]

## 3.4 Ütemezés

**1. Miért nem gyűjtötted a transzportokat egymás után?**

> Ha batchekben gyűjtöttem volna 3 különböző transportot, akkor az adatba zaj
> került volna a weboldalak időbeli változásának formájában.

["batchekben" → "egymás után, transzportonként külön" (the real method uses
batches). Stronger than noise: transport and time would be confounded, a drop
between arms could be the transport or the days. The Tor network changes too
(load, relays).]

**2. Mi egy batch és egy slot?**

> egy slot, az egy adott megfigyelt oldal háromkar által közvetlenül egymás után
> meglátogatott forgalma. Egy batch az összes megfigyelt oldal egy slotjának
> összessége.

["forgalma" → "látogatásai". Arms in random order within a slot. Batch k also
holds ~1/40 of the unmonitored (3 arms) and background (baseline only) visits,
and is shuffled. 40 batches = 40 visits per monitored site.]

**3. Miért kell, hogy a tesztvágás minden karnál ugyanakkor legyen?**

> Mert különben akarok teszthalmazai más időpontokból, más napokból
> gyűjtenének forgalmat, így az adatban benne lenne az a hiba, hogy a Tor
> hálózat és az adott weboldalak is változtak.

["akarok" = "a karok" (dictation). Correct.]

Also in 3.5 already (moved later to 3.1): the paragraph in adatgyujtes.tex
about the network path.

## 3.1–3.3, 3.6–3.7 and ethics (one dictation, 2026-12-06)

> A headless Chromium böngésző azért váltottam Tor browserre, mert igazából ezt használják a felhasználók. Vannak új lenyomatvédelmei, és más a HTTP működése a kettő között. Valamint oldalanként külön áramkört használtam. Mivel realisztikus támadó és támadott modellt akarok mintázni, ezért fontos, hogy amikor az áldozatot imitálom, a Tor browsert használjam, mert ők is ezt teszik. A 3 külön Tor példány azért van, mert a 3 kar transportban eltér. Azért kellett privát OBFS4 híd, az önkéntes híd helyett, mert ezzel már tavasszal és most ősszel is voltak a kísérlet során problémák, Volt, amikor leállt, volt, amikor az összes önkéntes Tor által biztosított híd nem volt funkcionális. Ezért egy saját magam által futtatott, nem publikus híddal limitáltam ezt a részét a kísérletnek. A Snowflake-nél ugye a hidat a Tor projekt üzemelteti, és ez fix, és van egy önkéntes WebRTC proxy, ami pedig gyakran változik. Akár egy forgalomelkapás közben is. A baseline guard azért nincs rögzítve, mert az gyakran változhat. És hogyha az elején kiválasztott guard lenne lerögzítve, az közben elveszhetne, és ezzel adat veszne el. A forgalomelkapásból. Ezzel végül nem volt sok teendő, a 3553 S2 baseline látogatásból 3551 nek ugyanaz volt a guardja. Két féle oldalhalmazzal dolgoztam, az S2-vel és a TB mainnel. Az egyik az egy lefedettségi támadó, az S2, a az internet legnépszerűbb oldalait vizsgáljuk és az a cél, hogy minél több látogatást felismerjünk. A TB main az egy célzott támadót imitál, érzékeny részben magyar oldalak, például hírportálok, adatvédelmi oldalak és hasonlókból áll. A .6000 Tranco domainből, ami a top 6000 oldal, .50 lett a végére, a leszűkítésem után, miután kivettem a duplikáltakat, miután megnéztem, hogy az egyes oldalak esetleg hova irányítanak át, vagyis redirecternek, valamint az infrastruktúra domainnek, például CDN-ek, DNS-ek, hirdetések, API oldalak, azokat kihagytam, továbbá voltak olyanok, amelyek a próbagyűjtés során mondtak csődöt, így a tartalék oldalak közül cseréltem őket. .500 nem megfigyelt oldallal, 100 háttéroldallal és az S2 extra .1182 oldalával dolgoztam. Ezekre azért volt szükség, mert volt, hogy nyílt világot szimuláltam, volt, hogy volt második böngészőfül, és precizitás méréséhez nagyobb teszthalmazra volt szükségem. TB-main 50 oldala, $35 az önlapból szedtem, $15 pedig újonnan választottam. A szakdolgozathoz. Csak körülbelül a felét választottam a célzott modellhez, őszintén szólva. Az S2 az október 13 és 17 között gyűjtöttem. $8385 sikeres látogatás jött ki a végére. Mind az 50 leghíresebb oldal megmaradt. Míg a TB-main halmaznál 7 oldal is kiesett. Ez azért volt, ez az aránybeli különbség, mert az S2-nél előtte leszűrtem az oldalakat a fent említett módokon, és volt próbagyűjtés is. Október 14-én 2-szer is belefutott egy nagyobb hibába a gyűjtésem. Amit a rosszul általam és AI által megírt hibás kód eredményezett. Mert betelt a per TMP, mivel a Selenium minden indításnál profilmásolatot hagyott ott, és utána ezt nem törölte ki, amikor már nem kellett. Ezért 206 látogatást újra kellett elkapnom. Továbbá lejárt az Azure előfizetés, így leállt a híd, ilyenkor szüneteltettem a gyűjtést, aztán megújítottam. Csak a saját forgalmamat és nyilvános oldalakat publikálok. Részben ezért, részben pedig a PKP-ek és a hídcím nem kerülnek el nyilvánosságra. Ezért elfogadható a mérésem.

[Corrections applied in the text: "oldalanként külön áramkört használtam" → Tor
Browser uses them; the volunteer-bridge failures were in spring only (the
autumn outage was the own Azure bridge); "$", "." are dictation artefacts;
"per TMP" = /tmp; "PKP-ek" = pcap-ek; the ethics sentence read as "I record
only my own traffic and visit only public pages". Missing: why the instances
must differ *only* in transport and the control port; the Tor screen (2226 of
5647) before filtering; why the run was paused during the bridge outage.]

## Chapter 4 Módszer (one dictation, 2026-12-06)

Note: the questions carried factual tips (numbers, settings) and this answer
follows them closely; logged as such in AI_LOG.md.

> Azért nem csomagokat adok a df-nek, mert a különböző fajta transportok különböző méretű obfuszkáló bufferrel dolgoznak például a Snowflake kb. 4-szer annyi csomagot küld ugyanarra az oldalra. mint a baseline traffic. Így a csomag nem összehasonlítható egység, ezért cellákkal dolgoztam. Minden csomag byte-számát elosztottam 514-jel, ez lett egy torcella, kerekítettem, és így írtam be az irányokat plusz egy ki, mínusz egy be, így a tiszta akkok például 0 cellára kerekedtek és kiestek, továbbá a cellákban a 3 transport 15%-on belül egyezett is, ez mutatta, a módszer hatékonyságát, pont. A tavaszi adaton például ez a módszer jobb eredményt adott, mint a sima irányokkal dolgozás. A medián forgalom körülbelül 8000 cellára jön ki. A forgalmak kb. 60%-a teljesen belefér a $10,000 cella hosszú bemenetbe. A rövidebbet nullákkal töltöm fel, a hosszabbakat pedig levágom. Ugyanaz a hossz mindhárom transportra. És az eredeti DF például 5000-et használ. A DF modell négy konvolúciós blokkból áll. Ami -32-es, 64-es, 128-as és 256-os szűrő. -8-as kernel, batch normal, max poolingolás, droppálta. Az elsőben elu, a többiben relut használok. Utána 2512-es teljesen összekötött réteg és softmax. Adamax -0,002, batch 128, az eredeti fix 30 epochot használ, oldalonként 800 plusz forgalommal, nekem 30-40 van, általánosságban, ezért legfeljebb 150 epochot használok. Korai leállítással, a validációs veszteség alapján. Türelem 30, és legalább 50 epoch a minimum. Az adatot időrendben használom. Mármint az adatot időrendben osztom rá. Minden utolsó oldal 20% a teszt részbe megy, tanító rész legkisebbik 2-3 forgalma a validáció. Seedek 42, 43, 44, és átlag plusz-minusz szórást közlök. Egy futás nem mérés, mondja a mondás. Így ugyanaz a kód 2 gépen egyszer 73%-ot, egyszer 28%-ot adott. Ezért is futtattam mindent 3 seed-tel. Kaggle T4 GPU-n futott. Zárt világkísérletet futtatok karonként. – 3x3-as mátrixsal dolgozok, tanítás az egyik, a teszt a másik transporton. Ez egy másik fajta kísérlet. Van ugye a live one out, ami 2-n tanít, a harmadikon tesztel. Van a pooled, amikor a mindhárom együtt. Van, háttérfülnél van a tiszta modell versus a háttérfület is látott modell. És van a nyílt világ. Továbbá az R1, ott az a kérdés, hogy hány célforgalom kell, a baseline plusz K OBFS 4 per Snowflake forgalom oldalanként. Az R2 kérdés az az, hogy a megfigyelt halmaz mérete mekkora, 5, 10, 20, 50, R4, a tanulási görbére mondd el, adatokat. A modell akkor riaszt, ha egy megfigyelt oldalra adott biztonság egy küszöb fölött van. Nem pontosságok mérek, hanem TPR-t, FPR-t és precizitást. TPR a megfigyelt látogatások hányadát ismeri fel, FPR a nem megfigyeltek hányadát, hiszi megfigyeltnek, a valóságban a látogatások túlnyomó része nem megfigyelt, bázisráta például 1%, ezért a precizitás dönti el hasznos eltámadás. Riasztások hány százaléka igazi. A legjobb küszöböt a teszthalmazon választom, ez optimista, OBFS 4-en Snowflake-en csak 96, nem megfigyelt tesztforgalom van, így 1% alatti FPR nem látszik, ezért kellett a baseline-hoz az S2 extra 1182 oldal. Háromszít hamis pozitívjait összegzem, és 95%-os Klopper-Pearson tartományt adok.

[Corrections: not "obfuscating buffers" but different splitting of the traffic
(WebRTC framing, GRO); dictation fixes (2512 → két 512, live one out →
leave-one-out, háromszít → a három seed, Klopper → Clopper, legkisebbik →
legkésőbbi); R4 garbled → TODO.]

## Chapter 5 Eredmények (one dictation, 2026-12-06)

Questions gave only the numbers, no conclusions; the interpretation is the
student's.

> Az 5. fejezet az eredményekről szól. Többek között arról fogunk beszélni, hogy milyen a zárt világ a kísérletemben, milyen a nyílt világ, az átvitelről, vagyis tanításból tesztbe, baseline-ból Snowflake-be, és így tovább. Az átvitel a transportok között, hogy melyik irányok működnek jól, és melyikek rosszul. A leave and out és a pull technikákra, amit alkalmaztam, vagyis ha a harmadik transportot kihagyom a tanításból, és azon tesztelek, ezek milyen eredménnyel szolgáltak. Továbbá, ha mindhárman együtt tanítok, például célforgalomról is szót ejtek, arról, hogy mennyibe kerül a támadónak a modellemben egy új transport, és hogy miért lassú a Snowflake. A háttérfül kísérletről, amely azt próbálja behozni a Tor kísérletek, a Tor website fingerprinting kísérletek világába valamennyire egyedülálló módon egy reality checkként, hogyha nem csupán egy modellt tisztán nézek egy weboldalon, hanem ha belekeverek más TCP forgalmat is a dologba. A nyílt világról is fogok beszélni, hogy azt hogyan szimuláltam és hogyan értelmeztem. És hogy az S2 baseline miért volt gyenge, arról, hogy az OBFS 4-nél miért nem volt egy hamis pozitív sem, és hogy az R2-nél az 5 megfigyelt oldal precizitásai miért ennyire eltérőek, hogy használható-e a támadás a gyakorlatban, és mitől, vagy mitől nem. A tanulási görbe. A görbét majd meg fogjuk tekinteni, és hogy a két oldalhalmaz között pontosan mi is a különbség, vagyis hogy a két gyűjtés között történt szerver operációs rendszer, Tor verziója, browserje, és még más változók is változtak. Zárt világnál mindhárom transport pontossága 90% fölötti, abban az esetben, ha ugyanazon a transporton tesztelek és tanítok. Ez azt jelenti, hogy ha a támadó felkészül nem csak a Tor baseline forgalomra, hanem obfuszkációs eszközökre is, egy modell tanításával, akkor az élesben is jól fel fogja ismerni a weboldalakat. Így például az OBFS 4 egy olyan támadó ellen, aki OBFS 4 forgalomon tanít, és az a célja, hogy felismerje az áldozat weboldalát, rendkívül sikeres lesz, így ez nem lesz túl hatékony. Beszéljünk az átvitelről, amikor a tanítást és a tesztet különböző transport típuson végzem. A baseline-ban tanított OBFS 4-en tesztelt 39,2, baseline-on tanított Snowflake-en tesztelt 42,4, OBFS 4-en tesztelt baseline-on tanított OBFS 4-en tanított baseline-on tesztelt 47,4, OBFS 4-en tanított Snowflake-en tesztelt 51, Snowflake-en tanított baseline-on tesztelt 71,4, Snowflake-en tanított OBFS 4-en tesztelt 41,8% precizitást ér el. Ebből tisztán látszik, hogy a Snowflake-ből a baseline-ba való átmenet messze a legjobban működik, és hogy a baseline-ból OBFS 4-be való átmenet a legrosszabbul. Számokból azt vonhatjuk le, hogy ha a támadónak csak egy transporton való tanításra vannak erőforrásai, a Snowflake éri meg legjobban, és az OBFS 4 tisztán második, a baseline pedig a leggyengébb eredményt érni el ilyenkor. Leave and out esetben, azaz ha a harmadik transportot kihagyom a tanításból és azon tesztelek, a baseline 73,4, az OBFS 4 42,9, a Snowflake 54,9% precizitást ér el. Ez azt mutatja, hogy az OBFS 4 tanításból való kihagyása fáj legjobban a támadónak, és azt, hogy a baseline messze a legkevésbé. Vagyis ha csak kétféle tanításra van erőforrását támadónak, akkor egyértelműen a baseline-t éri meg legjobban kihagyni. Ha mindhárom transporton együtt tanítok messze 90% fölötti értékeket érek el, még akkor is, ha külön tanítom a modelleket. Ebből látszik, hogy egy felkészült támadó ellen nincs menekvés, azonban a különös együttanítás során is a Snowflake érte a legkisebb precizitási százalékot, mutatva annak robosztusságát a három közül. Ha a baseline forgalom mellé oldalanként különböző számú webfs 4 forgalmat adok a modellnek, hogy tanuljon belőle, az drasztikusan növeli a modell hatékonyságát. 0 OVFS 4 forgalom esetén 39,2, míg 10 OVFS 4 forgalom esetén meg 93,8%-ot ér el precizitásban ez a modell. Snowflake-kel ugyanez a logika hasonlóan drasztikus növekedést ad, azonban 10 Snowflake oldalankénti forgalom esetén még mindig csak 72,1% a modell precizitása. És az összesnél is csak 92,9%, ami mutatja, hogy a Snowflake-re nehezebb felkészülni. Ezzel ellensúlyozza a Snowflake lassúságát, amely abból adódik, hogy a Tor által biztosított, rögzített guard előtt még egy önkéntes relayen át kell mennie a forgalomnak, és hogy a transport feltördeli a forgalmat kisebb csomagokban, mint a másik kettő. A háttérfüles kísérletnél a tiszta modell mindössze 16%-ot ér el, ezzel mutatva, hogy mennyire bezavar egy másik weboldal konkurens TCP forgalma a felismerésbe. Egy háttérfőt is látott modell pedig még mindig csak 19,8%-ot ér el. Többi mainen ez 19 és 28% körülbelül, de ezekből a számokban egyértelműen láthatjuk, hogy mennyire keveset segít a háttérfüles tanítás a felismerő modellnek, és látva, hogy a háttéroldal fél kötőjel 3 másodperccel cél előtti indulása milyen sokat bezavar. A nyílt világ esetében true positive rate 89 és 94% között, a false positive rate 34 és 49% között mozgott, küszöb nélkül. 1%-os bázisrátánál az S2 baseline legjobb precizitása mindössze 30% volt körülbelül, annak ellenére, hogy érdekesség, hogy az OBFS 4-nél 288 nem megfigyelt forgalomból 0 darab hamis pozitív volt. Viszont ez az alacsony nem megfigyelt forgalmi szám a tartományt eléggé nagyra növeli, 33 és 100% közöttire. Öt megfigyelt oldalnál 91%, 10-nél 54%, 20-nál 66%, és 50-nel 33% volt a precizitás. Érdekes, hogy a 10 kakuktojás, mivel a megfigyelt oldal duplájára növelése után az elvárt csökkenés helyett nőtt a precizitása 20 megfigyelt oldallal végzett kísérlet esetén. Ez viszont mutatja, hogy a nyílt világot szimuláló kísérlet esetén 50 megfigyelt oldalnál mindössze a tippjeink 1/3 korrekt. Ez csökkenti a támadás használhatóságát a való életben. Azt is figyeltem továbbá, hogy egy támadónak mennyi adatot kell gyűjtenie. Annak érdekében, hogy precíz legyen a modellje. Oldalanként 5 tanítóforgalomban kb. 80%, 10-el 91, 15-tel 94 és 20-szal 95,6. % volt a precizitás. Az összessel pedig 97,7%. Ahogy elvártuk, a legnagyobb precizitásbeli különbség a az első lépcsőnél van felfelé. És egyre kevesebb mértékkel nő a modell pontossága. Két oldalhalmaz. Az S2 és a TB main közötti különbségekkel zárnám ezt a részt. Az S2-n a transporton belüli pontosság jobb, azonban nem drasztikus, 97,7, versus 94,6%. Viszont az átvitel tisztán megfigyelhetően rosszabb, például a baseline és az OBFS4 átvitel 39%, az 55-höz képest, a Snowflake-ből baseline-ba való átvitel pedig 71, a 88,5%-hoz képest. Ugyancsak kiemelném, hogy fontos vigyázni két oldalhalmaz összevetésénél a kísérleti környezet változására.

[Corrections: "precizitás" → "pontosság" outside the open world; dropped the
"egyedülálló" claim (multi-tab WF is studied) and "browserje" (same Tor
Browser); the R1 "lassúság" explanation was about network latency, which cells
do not carry, so it became a TODO (the real reason: Snowflake traces are
noisier); added the ±23/±26 spread to the R2 dip at 10 sites.]

## Chapter 6 Elemzés (one dictation, 2026-12-07)

> Ez a fejezet a pontosság esését vizsgálja, annak okát, a forgalom mezőiben keressük, és az adatokban, amelyek az 5. fejezetben belettek mutatva. Az oldalak sorban rendezésével tisztán látjuk, hogy méret, hossz, löketszám szerint minden transport ugyanolyan. Ez nem az információ elvesztését mutatja, hanem annak eltolódását, viszont ez a 10.000 cellás vágás miatt végzetes az eredményeket tekintve. Láthatjuk a számokban, hogy míg a bejövő cellák száma alig változik, a kimenőké majdnem, hogy 2-szeres. Ezeknél például baseline transporton 77% csupán akk, viszont OVFS 4-en ez leesik a kimenő forgalom mindössze felére. Azt is láthatjuk, hogy a DF modellt rendkívül zavarja a bejövő löketek medián hosszának rövidsége. Mivel a DF modell a löket mintákra tanul rá, ezért a kimenő cellák nagyobb számossága feldarabolván a bejövő löketeket rendkívül megnehezíti a modell dolgát. Az OVFS 4 obfuszkáció azon alapul, hogy kitölti és keretezi a kis kimenő csomagokat, ezzel elrejtve a forgalom metaadatait, viszont ez azt eredményezi, hogy a csomagok cellányi méretűek lesznek és nem esnek ki. A Snowflake-nél ezt a paddinget nem látjuk. A löketekből levonható adat, például a hosszuk és a kimenő arányuk baseline-éhoz hasonló az OVFS 4-jel ellentétben. A Snowflake-nél a datagramok rendkívül kicsiek, így ezek gyakran 0 cellára kerekednek. Bejövő cellák 1,3-szorosra nőnek, ezt láthatjuk, hogy az OVFS 4-nél azért jóval kisebb érték. Ez zajnak tekinthető, de korán sem átformálásnak. A Snowflake baseline átvétel a löketek hasonlóságából adódik, viszont a baseline Snowflake átvitel sokkal kevésbé, mivel a modell a tiszta környezetből megy a zajosabbba, ahol jóval nagyobb a szórás. Azt láthattuk kísérlet során, hogy a df és egy $8 jellemzőn alapuló random forest ugyanolyan mintát ad, viszont transportot átskálázva címkék nélkül körülbelül 15%-ról 65%-ra javul az eredmény. Snowflake-nél azért a baseline-hoz képest jóval kisebb javulást láthatunk. Ez azt mutatja, hogy a baseline, amely 40-ről 80-ra emelkedik, bocsánat, ez azt jelenti, hogy az OBFS4 és a baseline sokkal különbözőbb, mint a Snowflake. és a baseline. Nem, sokkal kevésbé különböző. Bocsánat. A kísérletnek van egy fontos korlátozó tényezője. Amely az, hogy a TCP nem segítségével én igazából nem a torcellákat látom. hanem a konkrét bytokat. Amik be és bejönnek és kimennek. Ez valid, mert a támadó ezt látja, de például az OBFS4 kitöltése és a Snowflake kerekítése ebben a visszaszámolásban, amit az én kísérletem csinál, fokozódik, így valódi torcellákkal nem pedig bytokkal kisebb lenne a különbség.

[Corrections: the 10 000-cell cut is not the cause (the shift fools a model
trained elsewhere); the rescaling conclusion got tangled → TODO for the
student; dictation fixes (TCP nem → tcpdump, mezőiben → jellemzőiben).]

## Last round: ch. 6 close, ch. 2, ch. 7, intro, acknowledgement (2026-12-07)

> az OPFS 4 obfuszkációja. Szisztematikus, viszont ennek a transportnak a forgalomelemzése nélkül messzebb ül a baseline-tól, mint a Snowflake. A szisztematikusságból az adódik, hogy átskálázásnak köszönhetően az obfuszkáció nagy része hatástalanná válik, míg Snowflake esetén az átskálázás nem tudja kiszűrni a transport által behozott zajt. Tor rétegzett titkosítással működik. A kliens és a szerver között 3 csomópont ül, amelyen a forgalom átmegy. Ez a guard, middle és exit node. Ez azért van, hogy az adatátvitelben szereplő bármely részlevő csak önmagáról és a mellette lévő kettőről tudjon, amely a rendszernek köszönhetően sosem fogja magába foglalni egyszerre a kliens és a szerver személyét. Egy áramkör az ebből a guard, middle és exit node 3-asból jön. Egy cella, 514 byte. A guard az első hop. Tudja, ki az a kliens, de nem tudja, hogy hova megyünk, vagyis ki a szerver. Az exit pedig fordítva, ő tudja, ki a szerver, hiszen tőle kapja meg a választ, de fogalma sincs, hogy kinek válaszol, vagyis ki a kliens. Pluggable transportok azért vannak, hogy segítsék a Tor alapvető célját, amely az anonim böngészés az interneten. A Tor forgalom cenzúrázott országokban könnyen felismerhető és blokkolható. Ebben nagy segítségre vannak a pluggable transportok, amelyek a Tor forgalmot elbújtatják, obfuszkálják. Az OPFS ezt véletlennek látszó byte folyammal segíti, úgy, hogy kitölti a csomagokat, és úgy, hogy az OPFS 4 bridge jack alapvetően a címeik nem nyilvánosak. Snowflake az egy önkéntes WebRTC proxyn keresztül éri el a Snowflake hidat brokerrel. Ezzel segít az, hogy az ilyen cenzúrázást elkerüljük. Támadó egy passzív megfigyelő a kliens és a guard, vagyis az első hop között. Ez lehet a helyi hálózat, ez lehet az internet szolgáltató, viszont az mindig igaz, hogy titkosított csomagokat lát, hiszen HTTPS protokollal működik a böngészés, viszont a forgalom metadataiból tájékozódhat, tehát látja a csomagok méretét, irányát, idejét, kettő között eltelt időt, és a többi. A DF, vagyis Deep Fingerprinting, vagyis mély új lenyomatozás lényege, hogy egy 1D-s, vagyis egy dimenziós konvolúciós hálóból áll, és a forgalom irány sorozatán tanul kézi jellemzők nélkül teljességében. Az eredeti cikkben, amelyen ez az egész ötlet alakult, a zárt világban 98%-os pontosság volt, és a DF bizonyos védelmek ellen is erős volt. Ezért választottam ezt, a cikkből inspirálódva. Az onlab primitívebb eszközökkel dolgozott, mert nem láttam rá, hogy mekkora hatása van a kísérleti környezetnek a végeredményeken, és le akartam egyszerűsíteni a saját dolgomat. Így Tor browser helyett Chromiummal dolgoztam. Olyankor a Snowflake még nem is volt egyáltalán ötlet sem. Így baseline-nal és OPFS 4-jel kísérleteztem. Továbbá egy random forest modell is volt a DF mellett, amelyet a szakdolgozatnál kivettem, mert úgy gondoltam, hogy a kísérlet életszerűségéhez nem tesz hozzá minőségben. Végeredményeim a DF-nél baseline-on 83, OPFS 4-en 73, átvitelnél pedig 17% voltak. A szakdolgozatnál betettem a Tor browser és a Snowflake változtatáson kívül összefésült gyűjtést. Az időbeli zaj kiszűrésére nyílt világot, a támadói realitás megtartásaképpen, háttérfület hasonlók miatt 2 oldalhalmazt alkalmaztam, mert a konzolán sem sikeresen ráébresztett, hogy nem feltétlenül csak célzott támadó modell lehetséges, hanem általános lefedő is. A 2 fenyegetési modell, amelyet most említettem, célzott. Abból áll nálam, hogy specifikus, érzékeny témákat vizsgálok, például magyar weboldalak, hírportálok, politikai oldalak, míg a a lefedő böngészés során a világ által leggyakrabban böngészett internet legnépszerűbb oldalait vizsgálom. Fontos megemlíteni a munkakorlátait, mely többek között a 3 seed, az, hogy fix időrendi vágást alkalmaztam, egyetlen OBFS 4 híddal dolgoztam, ami azért fontos, mert az OBFS 4 obfuszkáció a híd alapján működik, a padding méretét és módját a híd dönti el. Az S2 és a TB main oldalhalmazok között a környezet is változott, így direkt összehasonlítás nem fair a kettő között. Az R3 küszöböt a teszten választottam, nem pedig a tanításnál. Így ez sem egy 100%-osan valid döntés a részemről. Rövid volt a gyűjtés, 4-5 nap alatt meg volt az egész, nyilván ezt egy soknapos bevezetés, ötletelés, véglegesítés és sikertelen próbálkozási időszak előzte meg. Fontos, hogy headless böngészővel dolgoztam ugyanúgy a nap végén. Igaz, hogy Chromium helyett Tor browserrel, de akkor sem volt konkrét kijelző, ahol kattingatott az automatizáció. És fontos, hogy minden weboldalnak a fő oldalait néztem. Eleinte ki akartam térni a mellékoldalakra is, de ez sajnos annyira eltérő minden egyes weboldalnál, hogy ez időben nem fért volna bele egy szakdolgozat keretei közé még fő vizsgálandó témaként sem. Továbbá az egyik fő hátráltató tényező az, hogy a cellák bájtokból vannak visszaszámolva, nem pedig konkrét csomagokat nézek. De, mint már mondtam, ez a támadó szemszöge, úgyhogy ez egy valós megoldás. Ha tehetném, több OBFS 4 hidat alkalmaznék, hogy különböző paddingeket, kitöltéseket is vizsgálhassak. Időbeli driftet vizsgálnám, azaz hetente ismételném a gyűjtést. Nem csak a támadást, hanem a védelmet tesztelném. Több adatot szednék és több seeddel dolgoznék, valamint több flash forgalmat szétválasztanám. A Tor website fingerprinting mint téma elég fontos, mert azok az emberek vannak rászorulva a Torra, akik cenzúrázott hálózatból csatlakoznak. És pont, hogy ezek az embereknek van legnagyobb szükségük rá, és vannak legjobban kitéve annak, hogy cenzúrázzák az országukban, vagy tartományukban a Tor forgalmat, így rá vannak maradva a pluggable transport használatára. Ha a website fingerprinting, vagyis új weboldal új lenyomatozás transporton át is működik, akkor éppen ezek az emberek, akik a legjobban szorulnak rá az anonimizációra és a safe and secure elvre, ők vannak a legnagyobb veszélyben. A dolgozatot alapvetően logikai fejezetekre bontottam. Az elején a Tor website fingerprinting, a személyes kötődés és személyes múlt, vagyis az onlab, valamint a DF hátteréről beszélek. A harmadik fejezetben rátérek magára az adatgyűjtés módjára, mikéntjére, hogy hogyan zajlott, hogy mit javítottam az onlabhoz képest, miért, és hogy mi lehetett volna tovább dolgozni, vagy mi lehet majd a jövőben tovább dolgozni. A negyedik fejezetem alapvetően a módszertanról szólt, hogy mi volt mégis a Tor website fingerprinting módja, és hogyan értem el a végeredményeket, amelyeket az 5. fejezetben taglaltam. A konkrét százalékok, az átvitel, a leave and out, a pool, és így tovább különböző technikáknak a konkrét számai. 6. fejezetet elemzéssel töltöttem, hogy mégis mit jelentenek az előző fejezetben lévő adatok, számok, statisztikák és trendek. A 7. fejezetben pedig összegeztem a dolgozatot, a potenciális jövőbeli kitekintést, a korlátokat, és megismételtem pár mondatban, hogy mégis mit csináltam, és mik voltak a legfontosabb eredményeim. Köszönöm az önlap konzulensemnek, dr. Ladóczki Bencének, hogy egy jó útra terelt az önlap témájával kapcsolatban, és hogy utána abból a munkából, amit az ő keze alatt végeztem, inspirálódni tudtam, és továbbvinni, valamint átalakítani a saját érdekeltségem szerint a szakdolgozatomat egy rendkívül érdekes kísérletbe. A legnagyobb köszönettel dr. Sonkoly Balázsnak tartozok, aki kívülálló szemmel látta meg a hibákat és zagyvaságokat, amiket az elején gondoltam, és jó iránynak gondoltam. A kísérlet fő témájaként, valamint azt is köszönöm, hogy a kreativitásával egy olyan oldalát vizsgálatmotor weboldal, úgy lenyomotozásnak. Amely releváns a szakirodalmat tekintve is.

[Corrections: the önlab used RF and Triplet MLP + KNN, not DF (Claude's A5 tip
was wrong); DF ran on the spring data in September; the RF stays in ch. 6 as
an analysis tool. The attacker sees encrypted packets because Tor encrypts,
not because of HTTPS. "politikai oldalak" → adatvédelmi oldalak (tb-main has
none political). Dictation fixes: mély új lenyomatozás → ujjlenyomatozás,
flash → többfüles, konzolán sem → a konzulensem, zagyvaságokat dropped. Last
acknowledgement sentence reconstructed. Missing: B1, C2, D1.]

## B1, C2, D1 in one dictation (2026-12-07)

> Pálos Ferenc vagyok, és a szakdolgozatomat a mély tanulás alapú weboldal új lenyomatázás általánosításáról írtam Tor hálózatokon. A Tor hálózat elrejti, hogy az interneten böngésző felhasználó melyik weboldalt látogatja meg. A titkosított forgalomnak és a 3 hopból álló Tor circuitnek köszönhetően, viszont a forgalom metaadatai, vagyis csomagméret, irány, időzítés, sok információt hordoz egy potenciális támadónak, aki azt szeretné megtudni, hogy az áldozat éppen melyik weboldalt látogatja meg. A fent említett forgalom metaadatok vizsgálatára épül a weboldal új lenyomatozás, vagyis Website Fingerprinting VF, amikor is az áldozat, vagyis felhasználó és a Tor hálózat belépési pontja, azaz a guard node, vagy guard hop között hallgatja le a forgalmat a támadó. Ez lehet az ISP, vagyis az Internet Service Provider, magyarul az internet szolgáltató, vagy akár az otthoni router segítségével. Lehallgatásával. A támadó gépi tanulás segítségével felismeri a meglátogatott oldalt, így olyan információt megszerezve az áldozatról, amelyre nem jogosult. A legismertebb mélytanulás alapú változat a DF, vagyis Deep Fingerprinting, vagyis mély új lenyomatozás. nevű konvolúciós neurális háló. amely egydimenziós és kísérleti környezetben rendkívül nagy pontossággal bír, vagyis a 95-98%-kal azonosítja a az oldalakat, amelyeken tanult. Az ilyen támadások jellemzően egyetlen egységes körülmények között gyűjtött adathalmazon mérik, kevésbé ismert, hogy mennyire működnek, ha a forgalom álcázott kapcsolaton egy pluggable transport segítségével történik a toron belül, ez lehet OVFS 4 híd, vagy Snowflake. A direkt közvetlen torforgalom mellett ezt a kettő módot is vizsgáltam a dolgozatomban. A három legfontosabb eredményem, amelyet elértem, az, hogy transporton belül és a három említett transporton belül (92-98%-os pontosságot tudtam elérni. Konzisztensen. Transportok között ez lecsökkent a 39-71% közé, és egyértelműen az OVFS 4 lógott ki, amely szisztematikus padding segítségével megakadályozta a modellt baseline trafficra jellemző burst-ök való tanulásról. Viszont mivel mondtam, ez a kitöltés, ez viszonylag egységes, így már egyetlen OBFS 4 forgalom látása után a modell 39%-ról 80%-ra emelkedett. Pontosságban. És az együttes tanítás pedig semmiben sem kerül így ez nem jelent óriási előnyt, egy olyan támadó ellen, aki felkészült az OBFS 4 használatára. Nyílt világban 1%-os bázisrátánnal riasztások csak kb. harmada igazi. Ez mutatja, hogy nyílt világ esetén azért elég gyenge a modell, a háttérfül kísérleteknél pedig ahol a fő browser tabon kívül volt egy másik a backgroundban, ami fél-3 másodperccel előbb indult. Ott 16-20%-ra rontja a pontosságot, ezzel is mutatva, hogy amikor kilépünk a kísérleti környezetből, a sterilitás hiánya a pontosság drasztikus csökkenésével is jár. A célom az volt, hogy releváns szakirodalom, vagyis a Tor weboldal újra lenyomatozás és deep fingerprinting irodalmak ba belássam magamat, és áttekintsem a Tor transportjainak kísérleteit, továbbá célom volt az önlapomhoz hasonlóan egy automatizált mérőkörnyezet kialakítása, ami ezúttal valódi Tor browsert használta, a Chromium helyett, viszont fontos, hogy még mindig headless volt, és ezt a kettő helyett már 3 kapcsolódási módon felváltva látogatva a weboldalakat rögzítettem a keletkező hálózati forgalmat, majd később ezeken tanítottam a modellt. Az adathalmazom két részből állt. mivel a kísérlet első felében ráébredtem, hogy nem feltétlenül a legérdekesebb kérdést vizsgálom ebben a témakörben, és egy másik oldalhalmaz gyűjtésével jobb irányba terelhetném a dolgozatomat. Ilyenkor az 50 kiválasztott oldal az 500 és 500 további weboldal az internet legnépszerűbbei közé tartozott. És a DF modell implementálása és kiértékelése is fontos szempont volt a szakdolgozatom során. Hogy a modell mennyire ismeri fel az oldalakat, ha ugyanazon vagy ha egy másik kapcsolódási módforgalmán tanítják, javít-e, ha a tanítóadat több módot is tartalmaz, vagy ha egy specifikusat mondjuk kihagyunk a 3-ból. A támadás vizsgálata nyílt világ esetén is fontos volt, amikor a felhasználó megfigyelt oldalakon túl bármely oldalt látogat. A kapcsolódási módok közötti teljesítménycsökkenés okainak elemzése a forgalmi jellemzői alapján egyértelmű célom volt már az elejétől. Valamint az, hogy a párhuzamosan töltődő második oldal hatása hogyan befolyásolja a különböző pontossági mutatókat. Erre a konzulens a legfontosságára és érdekességére a konzulensem ébresztett rá. Az eredmények értékelése valamint a módszer korlátainak és etikai szempontjainak bemutatása továbbfejlesztési lehetőségek megfogalmazása a fél év végén került hangsúlyba. És rájöttem, hogy annak ellenére, hogy nagy javításokat tudtam elérni a fél év elejé koncepcióhoz, és különösen az önlaphoz képest, még mindig lenne hova fejlődni ennek a kísérletnek de ezeket a szempontokat a számomra elérhető erőforrások szűkében mint idő és számítási kapacitás nem tudtam véghez vinni. Összegzésképpen a pluggable transportok, amelyek főleg a cenzúrázott országokból, régiókból és hálózatokból csatlakozó felhasználónak jutnak segítségére. Nem jelentenek teljes megoldást a torforgalom jellemzőinek felismerése és kiszűrése ellen. Fordítsd le.

[Split into the abstract (shortened, ~230 words), 7.1 and 1.2. The English
abstract is Claude's translation, on request. Fixes: name dropped from the
abstract; VF → WF; "nem jelent óriási előnyt" → obfs4 gives no real
protection against a prepared attacker; garbled "50 … 500 és 500" sentence
rebuilt.]

## Round E (background) and F (gaps), one dictation (2026-12-07)

Questions carried literature facts as tips (logged under Irodalomkutatás).
The verbatim dictation is in the conversation of 2026-12-07; corrections
applied: iat-mode=0 belongs to the obfs4 bridge, not Snowflake; base → naiv
Bayes, GoFlow → BuFLO, MIG → meek, Great Fire → Great Firewall; k-FP (RF
features) is 2016, not 2018; Walkie-Talkie "nem jött be" → not deployed; the
control port is for NEWNYM, not arm switching; 2226/5647 is the first Tor
screen; the bridge-outage pause was for retries/interleaving (Claude's
wording, marked); R4 points are 5/10/15/20/all; the Snowflake "leghatásosabb
védelem ... cenzúra ellen" claim softened; Tik-Tok uses timing.

## Round G (gaps), one dictation (2026-12-07)

Answered G1, G2, G4, G5, G8-G12; G3 (tbselenium), G6 (R4 in ch. 4) and G7
(precision formula) not yet. Corrections: "Transportokat egymás után gyűjtöm"
→ conditional (they were not); S2 vs tb-main did not differ in Tor Browser
vs Chromium (both Tor Browser) → removed; −0,67 → ×0,67; alnapon → A napon;
UBFS → obfs4; "intended feature" → szándékos viselkedés.

## G3, G6 (2026-12-07)

G3 (tbselenium) and G6 (R4) answered; "100% egyre növekvő" → the accuracy
kept growing; "resource to accuracy ratio" → erőforrás–pontosság arány. G7
(precision formula) not known yet: explained, still TODO.

## G7, H11, H12 (2026-12-07)

Answered. Corrections: G7 example arithmetic (990 × 1% ≈ 10 false alarms,
not 99; conclusion "about half the alarms are real" holds); "$3" → három;
átskalázás → átskálázás; "az átviteli mérések hatékonysága" → how well the
attack works across transports.

## H1-H10 (2026-12-07)

Answered in one dictation. Corrections: H3 tip was wrong (all arms had ~96
unmonitored test traces; s2-extra extended baseline only); control visits
145, not ~150; Gardonát → guardon; akkarány → ACK-arány; 85% → 84%;
félkötője 3 → 0,5–3; kivéthető → kivédhető; stray "Ráta." dropped.

## I1-I8 (2026-12-07)

Answered. Corrections: Azure was for the bridge, not DF (removed from I5);
the spring önlab did not use cells; the cells-vs-direction comparison ran in
September on spring data (I4); I8's claim that results generalise to other
bridges and periods contradicted the bridge-specific padding limitation, so
it was softened and backed by the control visits (marked); gárrögzítés →
guard rögzítése; kapcsa → captcha; "Fogalmam nélkül." dropped.

## Last gaps and recent literature (2026-12-07)

GRO, the pinned-guard incident, DF reads the start, both filter cases in the
pilots, NetCLR and Robust Fingerprinting. Corrections: guard incident cause
and effect reversed (descriptor change → no circuits); the changing Snowflake
port is the volunteer proxy's, not a private Snowflake bridge's; GRU → GRO,
PKP → pcap, Bahrami → Bahramali, Sen → Shen, USNX → USENIX; trailing fragment
dropped.
