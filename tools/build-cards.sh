#!/bin/sh
# Rebuilds the round printable card PDFs from cards.html (needs Google Chrome).
# Run from the project folder:  sh tools/build-cards.sh
# (after changing deck.js, first run  python3 tools/card-layouts.py  to lay the cards out again)
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p downloads
for size in letter a4; do
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 \
    --print-to-pdf="$PWD/downloads/shodh-cards-round-$size.pdf" "file://$PWD/cards.html?size=$size"
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 \
    --print-to-pdf="$PWD/downloads/shodh-cards-round-small-$size.pdf" "file://$PWD/cards.html?size=$size&deck=small"
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 \
    --print-to-pdf="$PWD/downloads/shodh-cards-rectangular-$size.pdf" "file://$PWD/cards.html?size=$size&shape=rect"
done
