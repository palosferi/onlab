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
