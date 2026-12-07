# Style pass — flags (2026-12-07)

Every item: where (file:line in `szakdolgozat/content/`), what is wrong, a
suggested fix. Nothing is applied yet. Answer with the numbers to apply
("all", "all except C3", …). Fixes in group A remove text: the strict
running-text count is 50 246, so group A costs roughly 1 500–2 500
characters; see "Budget" at the end.

## A. Repetition and structure (biggest effect on the style score)

- **A1** adatgyujtes:18–19 — two sentences in a row say the arms differ in the
  transport ("A három külön Tor-példány azért van…" / "Fontos, hogy a három
  Tor-példány csak a transzportban térjen el…"). Fix: drop the first one.
- **A2** adatgyujtes:400–405 — the bridge outage is told twice ("Emellett
  lejárt az Azure-előfizetés… megújítottam az előfizetést." and "Amikor a
  hidam leállt…"). Fix: drop the first version (end of 400–401).
- **A3** adatgyujtes:412–421 — the ethics section says twice that you recorded
  only your own traffic and that pcaps and the bridge address are not public.
  Fix: merge into one paragraph.
- **A4** adatgyujtes:113–127 — order: "50 maradt" comes before "Az oldalszűrés
  első lépéseként…". Fix: move the first-step paragraph (123–127) to the start.
- **A5** hatter:118–120 and 126–131 — DF's 98% is stated twice, in the history
  paragraph and in the next one. Fix: in 126–131 keep only what is new (1D CNN
  on the direction sequence, no hand-made features, why you chose it).
- **A6** hatter:152–154 and 180–184 — Cherubin et al. is introduced twice.
  Fix: drop the sentence at 152–154.
- **A7** modszer:100–102 — R4 is introduced twice ("Az R4 a tanulási görbe."
  then "Az R4, azaz a tanulási görbe…"). Fix: drop the short one.
- **A8** eredmenyek:9–17 — two chapter introductions in a row. Fix: merge into
  one paragraph.
- **A9** eredmenyek:252–256 — the R4 conclusion twice ("Ahogy vártuk…" and "Az
  eredmény az, amire számítottam…"). Fix: keep the second, drop the first.
- **A10** eredmenyek:282–288 — "vigyázni kell" twice, and "Ez talán azért
  lehetséges…" follows the caution, so "ez" points at the wrong thing. Fix:
  numbers → possible reason → caution (once).
- **A11** eredmenyek:307–312 — the tb-main paragraph repeats the numbers given
  in 5.9 a page earlier. Fix: one sentence pointing to the figures.
- **A12** elemzes:85–97 — the ACK share 77% → 49% was already given in 6.2.
  Fix: "ahogy a 6.2. szakaszban láttuk" instead of repeating the numbers.
- **A13** missing paragraph breaks: these lines start a new thought but have no
  empty line before them, so LaTeX glues them to the previous paragraph:
  hatter:107, 155; adatgyujtes:19, 118, 123, 257, 332, 357, 402;
  modszer:102; eredmenyek:11, 61, 86, 138, 254, 285, 310; elemzes:75, 80.
  Fix: add an empty line (no text change).

## B. Precision and facts

- **B1** modszer:140–142 — "Az obfs4-en és a Snowflake-en csak 96…" — every
  arm had ~96 unmonitored test traces, baseline too (corrected in 3.x already).
  Fix: "Karonként csak kb. 96 nem megfigyelt tesztforgalom van…; a baseline-on
  ezt az s2-extra 1182 oldalával bővítettem, az obfs4 és a Snowflake
  precizitása ezért széles tartományban marad."
- **B2** osszegzes:46–48 — "nem a tanítás során" is imprecise. The point is
  that the threshold was chosen on the test set instead of a separate
  validation set. Fix: "…a teszthalmazon választottam, nem egy külön
  validációs halmazon, így az eredmény optimista."
- **B3** eredmenyek:102 — "a transzport nem nyújt menekvést" is too strong.
  Fix: "a transzport nem nyújt érdemi védelmet".
- **B4** elemzes:94–95 — "mivel az én hidam gyors volt, ebből adódik" is a
  guess stated as fact. Fix: "valószínűleg abból adódik, hogy a saját hidam
  gyors első ugrás volt".
- **B5** osszegzes:21 — "fél--három" vs "0,5--3" everywhere else. Fix: "0,5--3".
- **B6** adatgyujtes:396–397 — "egy általam, AI segítségével írt kód hibája":
  keep or drop is your call (it is true, and the code use is in the AI table).

## C. Leftover "mi" forms (the text is "én" everywhere else)

- **C1** intro:36 "kihagyunk" → "kihagyok"
- **C2** hatter:26 "használunk" → "használ a kliens"
- **C3** adatgyujtes:335 "próbálkozunk" → "próbálkozik a rendszer"
- **C4** eredmenyek:82 "vonhatjuk le" → "vonható le"
- **C5** eredmenyek:138 "látni fogjuk" → "látható lesz"
- **C6** eredmenyek:237 "Láttuk" → "Az eredmények szerint"
- **C7** eredmenyek:252 "Ahogy vártuk" → "Ahogy vártam" (or removed by A9)
- **C8** eredmenyek:310 "Láthattuk" → "Látható"
- **C9** elemzes:54 "nem látjuk" → "nem látható"
- **C10** elemzes:74 "láthatunk" → "látható"
- **C11** elemzes:96 "nézünk" → "kap a modell"
- **C12** osszegzes:22 "kilépünk" → "kilépek"

## D. Too casual for a thesis

- **D1** "rendkívül" ×10: hatter:109, 111, 124, 137; adatgyujtes:124;
  eredmenyek:60; elemzes:50, 56, 91; intro:53. Fix: keep at most two; use
  "nagyon", "erősen", "különösen", or nothing.
- **D2** hatter:111 "rendkívül macerás volt" → "sok kézi munkát igényelt"
- **D3** hatter:176 "nehéz és macerás tesztelni" → "nehéz és költséges tesztelni"
- **D4** hatter:175 "úgymond steril" → "steril"
- **D5** hatter:184 "igencsak alacsony" → "alacsony"
- **D6** osszegzes:72 "az én bénázásom miatt" → "az én figyelmetlenségem miatt"
- **D7** osszegzes:73 "rejtélyét is sokáig kergettem" → "okát is sokáig kerestem"
- **D8** elemzes:83 "és túljár az obfs4 eszén" → "és az obfs4 elfedése hatástalanná válik"
- **D9** eredmenyek:237 "eléggé gyérek" → "alacsonyak"
- **D10** eredmenyek:203 "eléggé nagyra" → "nagyra"; modszer:85 "eléggé
  kiegyensúlyozottak" → "kiegyensúlyozottak"
- **D11** eredmenyek:95 "fáj a legjobban a támadónak" → "rontja a legjobban a támadó eredményét"
- **D12** osszegzes:81 "és nyilván s2-extra sem lenne" → "és s2-extra sem kellene"
- **D13** modszer:106 "amely nyilvánvalóan egyre nőtt" → "amely egyre nőtt"
- **D14** adatgyujtes:137 "Őszintén szólva" → drop
- **D15** adatgyujtes:100 "valahogyan vezérelni kell" → "automatizáltan kell vezérelni"
- **D16** osszegzes:53 "amelyen az automatizáció kattintgatott" → "és nem volt valódi felhasználói interakció"
- **D17** eredmenyek:208–209 "amelyek mögé oda tudok állni" → "amelyek reális működési pontot írnak le"
- **D18** "Érdekes/Érdekesség" ×4: adatgyujtes:343, eredmenyek:201, 230,
  elemzes:132 → drop the word, state the fact
- **D19** eredmenyek:145 "mennyire bezavar" → "mennyire rontja"
- **D20** osszegzes:46 "nem teljesen fair" → "nem teljesen korrekt"

## E. Terminology, one form everywhere

- **E1** "imitál" ×4 (adatgyujtes:99, 110; modszer:33; osszegzes:87) → "modellez"
- **E2** "realisztikus" ×3 (adatgyujtes:97; modszer:33; osszegzes:88) → "valószerű"
- **E3** "pluggable transportok" (intro:11–12) next to "transzport" everywhere
  else → keep "pluggable transport" as the English term once, then "transzport"
- **E4** "Tor hálózat" (hatter:12, 63 and the title) vs "Tor-hálózat" → the
  hyphenated form in running text (the title is official, leave it)
- **E5** "baseline" is used throughout without a Hungarian gloss → explain it
  once at first use in 2.2: "baseline, vagyis közvetlen Tor-kapcsolat"
- **E6** "pooled" → "együttes tanítás (pooled)" at first use, then "együttes tanítás"

## Budget

Group A removes about 1 500–2 500 characters and would put the strict count
just under 50 000. To stay over it, apply A together with something that adds
real content:
- the four optional one-sentence gaps (GRO, the pinned-guard incident, DF
  reads the start of the trace, both filter cases seen in pilots): ~1 000;
- one or two sentences on recent work (2023) in 2.4–2.6: ~400–600;
- E5/E6 glosses: ~150.
Re-count with `python3 src/thesis_charcount.py` after applying.
