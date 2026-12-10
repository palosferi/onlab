#!/usr/bin/env bash
# Build the thesis, and a PDF that marks every change against a base version.
#
#   ./build.sh            -> thesis.pdf (also copied next to thesis.tex)
#   ./build.sh diff [REF] -> build/thesis-diff.pdf: added text blue, deleted
#                            text red and struck through. REF defaults to
#                            2f4bf31, the v1 sent to the konzulens.
#
# Needs xelatex, bibtex and latexdiff: MiKTeX on Windows (run from Git Bash,
# whose Perl latexdiff uses), or TeX Live on Linux (on Fedora:
# texlive-scheme-medium, texlive-latexdiff, texlive-tex-gyre).
# Everything temporary goes to build/, which is gitignored.
set -euo pipefail
cd "$(dirname "$0")"
MIKTEX="${LOCALAPPDATA:-/nonexistent}/Programs/MiKTeX/miktex/bin/x64"
[ -d "$MIKTEX" ] && PATH="$MIKTEX:$PATH"

latex() { # $1 = path of the .tex to compile, from this folder
  xelatex -interaction=nonstopmode -halt-on-error -output-directory=build "$1" \
    > "build/$(basename "$1" .tex).out.txt" 2>&1 \
    || { grep -A5 '^!' "build/$(basename "$1" .tex).log" | head -20; exit 1; }
}

build_thesis() {
  mkdir -p build/content build/include
  latex thesis.tex
  # MiKTeX's bibtex ignores BIBINPUTS and needs its own flag; TeX Live's has no such flag.
  local inc=""; bibtex --version 2>/dev/null | grep -q MiKTeX && inc="-include-directory=.."
  (cd build && BIBINPUTS=..: BSTINPUTS=..: bibtex $inc thesis > bibtex.out.txt 2>&1) \
    || { cat build/bibtex.out.txt; exit 1; }
  latex thesis.tex
  latex thesis.tex
  cp build/thesis.pdf thesis.pdf
  echo "thesis.pdf built ($(grep -o '([0-9]* pages)' build/thesis.out.txt | tail -1))"
}

build_diff() {
  local ref="${1:-2f4bf31}"
  [ -f build/thesis.bbl ] || build_thesis
  rm -rf build/old build/new && mkdir -p build/old build/new
  git archive "$ref" thesis.tex content include | tar -x -C build/old
  cp -r thesis.tex content include build/new/
  # latexdiff cannot follow \include{include/\declaration}: name the files.
  sed -i -e 's|include/\\declaration}|include/declaration_HU}|' \
         -e 's|include/\\AIdeclaration}|include/AI_nyilatkozat_tablazat_HU}|' \
         build/old/thesis.tex build/old/content/appendices.tex \
         build/new/thesis.tex build/new/content/appendices.tex
  # --flatten inlines the chapters, so the diff covers the whole text
  # (latexdiff-so bundles the Perl module that Git Bash's Perl lacks).
  local ld=latexdiff; command -v latexdiff-so >/dev/null && ld=latexdiff-so
  $ld --flatten --encoding=utf8 --type=UNDERLINE \
     --exclude-textcmd="section,subsection,subsubsection,chapter" \
     build/old/thesis.tex build/new/thesis.tex \
     > build/thesis-diff.tex 2> build/latexdiff.out.txt
  cp build/thesis.bbl build/thesis-diff.bbl
  latex build/thesis-diff.tex
  latex build/thesis-diff.tex
  echo "build/thesis-diff.pdf: changes since $ref marked"
}

case "${1:-}" in
  diff) shift; build_diff "$@" ;;
  "")   build_thesis ;;
  *)    echo "usage: $0 [diff [REF]]"; exit 2 ;;
esac
