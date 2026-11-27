#!/bin/sh
# Rebuilds the printable card PDFs from cards.html (needs Google Chrome).
# Run from the project folder:  sh tools/build-cards.sh
# (after changing deck.js, first run  python3 tools/card-layouts.py  to lay the cards out again;
#  after changing the back designs, run  python3 tools/card-backs.py)
# Each deck gets fronts and backs; the back PDF has the same pages, with each card in
# the same spot, for double-sided printing.
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BACK=lattice
mkdir -p downloads
pdf() { "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf="$PWD/downloads/$1.pdf" "file://$PWD/cards.html?$2"; }
for size in letter a4; do
  pdf "shodh-cards-round-$size"             "size=$size"
  pdf "shodh-cards-round-back-$size"        "size=$size&side=back&back=$BACK"
  pdf "shodh-cards-round-small-$size"       "size=$size&deck=small"
  pdf "shodh-cards-round-small-back-$size"  "size=$size&deck=small&side=back&back=$BACK"
  pdf "shodh-cards-rectangular-$size"       "size=$size&shape=rect"
  pdf "shodh-cards-rectangular-back-$size"  "size=$size&shape=rect&side=back&back=$BACK"
done
