# Handoff: style rewrite of the thesis text (started 2026-12-09)

For the Claude Code session that continues this on another machine. Read
`CLAUDE.md` and `docs/THESIS_STATUS.md` too; this file covers only the rewrite.

## Deadline

**Submission on the BME portal: 2026-12-11 12:00, final** (the student goes on
to MSc, so there is no late submission). Leave time for the student to read
each chapter. On submission day: tag the submitted commit
`szakdolgozat-beadas`, push the tag, and point the Forráskód appendix link at
it (see THESIS_STATUS, Next tasks 2).

## The task

After the v1 went to the konzulens (`2f4bf31`), the student asked for a pass
that makes the Hungarian prose more professional and pleasant to read. It is
an AI use and **it is declared**: the student agreed to that before the work
started. Keep it declared (see "AI declaration" below). Do not help leave it
out if asked later; point back to this.

Order and state, one commit per chapter, files in `szakdolgozat/content/`:

| # | File | State |
|---|---|---|
| 1 | `introduction.tex` | done, `16998ca`; **student has not yet confirmed the style**: ask first |
| 2 | `hatter.tex` | done, `dec8914` |
| 3 | `adatgyujtes.tex` | done, `228fb0c` |
| 4 | `modszer.tex` | done, `ebd7d29` |
| 5 | `eredmenyek.tex` | done, `b5c52f6` |
| 6 | `elemzes.tex` | done, `70202f3` |
| 7 | `osszegzes.tex` | done (2026-12-10); running text 50 223 |
| – | `abstract.tex` (HU) | only if the student asks; the EN abstract is its translation and must follow |

If the konzulens's comments on v1 arrive, they come before this pass.

## Style rules

The student's friend shared two skills (a "hungarian-humanizer" and a BME
"thesis-writer"); they are not in the repo. What was decided from them:

Register (from thesis-writer):
- First person singular (`megvizsgáltam`, `úgy döntöttem`), as everywhere in the text.
- Connected paragraphs: sentences build on each other (`mivel`, `ezért`,
  `így`, `emellett`); a design statement says why, not only what.
- Active, direct sentences; `megvalósításra került`-type forms rarely.
- English software terms with Hungarian suffixes where developers use them.
- No slang or jokes.

Filters (from humanizer), apply these:
- passive circumlocution (`… került`, `-ható/-hető` chains), nominalisation
  (`elvégzi a validálást` → `validálja`);
- filler openers (`Fontos megjegyezni, hogy`, `Érdemes kiemelni`);
- inflated words (`rendkívül`, `kulcsfontosságú`, `jelentős` when not measured);
- stacked possessives, `amely`-chains, the same word 3+ times in a paragraph.

Do **not** take from the humanizer: particles (`hát`, `ugye`, `bizony`),
second person (`kezeled`, `jelentkezz be`), chopping prose into short
punchy sentences, cutting content. Those suit a blog, not a thesis.

Hard limits:
- Facts, numbers, citations, `\ref`/`\label`, figures and tables unchanged.
  No new claims. A short gloss of a term is fine if the thesis defines it
  elsewhere in the same sense (ch. 1 glossed `célforgalom` as ch. 5 does).
- The 2026-12-07 style pass (`docs/writing/style_pass.md`) stays applied:
  `modellez` (not `imitál`), `valószerű`, `Tor-hálózat`, `transzport`,
  `együttes tanítás (pooled)`, `baseline`.
- Running text must stay **≥ 50 000** characters (reviewer precondition):
  `python -X utf8 src/thesis_charcount.py` (`-X utf8` is needed on Windows).
  It was 50 952 before the pass and 50 994 after ch. 1.

## Per chapter

1. Rewrite the file; keep the line width (~78) of the existing text.
2. Count characters, then `szakdolgozat/build.sh` (thesis.pdf) and
   `szakdolgozat/build.sh diff` (build/thesis-diff.pdf, every change since
   `2f4bf31` marked; `build.sh diff HEAD~1` shows only the latest commit).
   Look at the changed pages: render them with `pdftoppm` and check.
3. In `docs/writing/AI_LOG.md`, extend the sections column of the
   2026-12-09 "style rewrite" row (now "ch. 1 (more to follow …)").
4. Commit the chapter, the rebuilt `szakdolgozat/thesis.pdf` and the log
   together; push `szakdolgozat`.
5. Give the student a short Hungarian summary of what changed and ask before
   the next chapter.

## AI declaration

`szakdolgozat/include/AI_nyilatkozat_tablazat_HU.tex`, row "Szövegblokkok
létrehozása": the sentence about the stylistic rewrite is already in. The
30 % estimate there is the student's own figure: do not change it, remind the
student to re-check it once all chapters are done. latexdiff does not mark
changes inside table cells, so this one does not show as marked in the diff PDF.

## Building

`szakdolgozat/build.sh`, from Git Bash on Windows or any shell on Linux.
- Windows work laptop: MiKTeX is installed for the user (2026-12-09) with
  on-the-fly package install on; the script finds it.
- Fedora: `sudo dnf install texlive-scheme-medium texlive-latexdiff texlive-tex-gyre`
  (add packages if xelatex names a missing `.sty`). Not tested there yet.
- `latexmk -xelatex thesis.tex` (as in CLAUDE.md) still works where latexmk
  runs; it builds in place and leaves aux files next to the sources.
