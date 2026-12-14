#!/bin/zsh
# prints each command like a prompt line, then runs it
cd ~/Desktop/CSE464_Assignment4
for c in "$@"; do print -r -- "% $c"; eval "$c"; done
