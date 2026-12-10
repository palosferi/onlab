# AI use log (for the nyilatkozat table)

Keep one line per use while writing; at the end this fills
`szakdolgozat/include/AI_nyilatkozat_tablazat_HU.tex`. Categories are the
table's rows.

| Date | Category | Tool | Sections | What was asked |
|---|---|---|---|---|
| 2026-11-26 | Creating an Outline | Claude (Claude Code) | whole thesis | Proposed chapter and section structure from the repo and the status doc |
| 2026-11-26 | Other: fact collection | Claude (Claude Code) | ch. 3 | Collected facts and numbers for the data collection chapter from code and manifests, as bullet points (no prose) |
| 2026-11-26 – | Other: interview prompts | Claude (Claude Code) | ch. 3, 4 | Asked questions about my own work, each with a factual tip (numbers, settings from my code); I answered by dictation, in ch. 4 largely following the tips (answers kept verbatim in docs/writing/ch3_interview.md) |
| 2026-11-29, 12-06 | Other: editing own text | Claude (Claude Code) | ch. 1-7, acknowledgement | Put my dictated answers in order as paragraphs; fixed spelling, accents, grammar and factual errors; no new content (gaps left as TODO for me) |
| 2026-12-06 | Data Visualization | Claude (Claude Code) | ch. 3 and 5 tables | Set the environment, dataset counts and result numbers as LaTeX tables from the manifests and result files |
| 2026-12-06 | Literature | Claude (Claude Code) | bib | BibTeX entries for the cited papers (DF, Clopper-Pearson, Tor, Cherubin, obfs4, Snowflake, Juarez, Tranco, Random Forest); placed the citations |
| 2026-12-07 | Other: reuse of own text | Claude (Claude Code) | ch. 2 | Copied my own paragraphs from the önlab report into chapter 2, with minimal adjustment |
| 2026-12-07 | Other: translation | Claude (Claude Code) | English abstract | Translated my Hungarian abstract into English |
| 2026-12-07 | Other: AI table prefill | Claude (Claude Code) | appendix F.1 | Prefilled the AI declaration from this log; percentages and justification are mine |
| 2026-12-07 | Literature | Claude (Claude Code) | ch. 2 (2.2, 2.4-2.6) | Interview questions on attack history, defences, censorship and realism critiques carried literature facts as tips (authors, years, results); my dictated answers followed them; BibTeX for 13 more papers |
| 2026-12-07 | Other: code map | Claude (Claude Code) | appendix (Forráskód) | Listed the repository's key files and their roles for the source-code appendix |
| 2026-12-07 | Other: style pass | Claude (Claude Code) | ch. 1-7 | Flagged repetitions, casual words, leftover plural forms and terminology (docs/writing/style_pass.md); applied all on my instruction |
| 2026-12-09 – | Creating Text Blocks: style rewrite | Claude (Claude Code) | ch. 1–7 (one commit per chapter) | Rewrote sentences for flow and readability (structure, word order, connectives, repetitions); facts, numbers and claims unchanged. Re-check the 30% estimate in the table when done |
| 2026-12-10 | Creating Text Blocks: logic and consistency corrections | Claude (Claude Code) | ch. 1–7, both abstracts | On my request, checked the text's reasoning against the result files and the cited papers and rewrote the affected paragraphs, with new wording where needed: spring DF numbers aligned between ch. 2 and 4; Cherubin et al. 2022 stated as they report it (5 vs 25 sites); R3 defined; 0-FP bound corrected to ~1.3%; CPU/GPU agreement stated per scenario; Snowflake rounding split into outgoing/incoming; S2-only ranges marked; the 30-visit rule, the S2/tb-main difference, the generalisability of hand-picked tb-main sites and the conclusion on transports (censorship vs WF) corrected. Each change listed in chat for my review |
| 2026-12-10 | Creating Text Blocks: humanizer pass | Claude (Claude Code) | ch. 2–7 | Polished the Hungarian against the humanizer-hu rules (github.com/Dexxter182/humanizer-hu, a friend's recommendation) and its lint script: fewer viszont/tehát/azonban chains, no "tisztán/egyértelműen látszik" openers, no AI words (ökoszisztéma, lényegében, végső soron, alapvetően), one meaning per word (rögzít = pin vs felvétel = capture); thesis register kept (first person, no particles). Facts and numbers unchanged |
| 2026-12-10 | Creating Text Blocks: abstract clarity | Claude (Claude Code) | both abstracts | On my questions about the Kivonat, rewrote it for a non-specialist reader: Tor, obfs4, Snowflake, bursts, open world/base rate and background tab explained in words; "baseline", "transzporton belül", "együttes tanítás semmibe sem kerül" replaced; research gap narrowed to transfer between connection modes; conclusion kept. EN translation updated; both still one page each |
| | Program Code Generation | Claude (Claude Code) | whole project | Collection and evaluation code was written with Claude Code's help throughout (fill in a fair estimate) |
| | Data Visualization | Claude (Claude Code) | figures | `src/thesis_figures.py` and the figures (check and fill in) |
