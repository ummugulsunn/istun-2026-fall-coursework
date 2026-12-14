#!/bin/zsh
cd ~/Desktop/CSE464_Assignment4
print -r -- %\ ./pthreads_2\ 32\ 100000000\ nobarrier\ shift\ \|\ grep\ -E\ \'barrier\ =\|Total\|Correct\'
./pthreads_2 32 100000000 nobarrier shift | grep -E 'barrier =|Total|Correct'
print -r -- %\ ./pthreads_2\ 32\ 100000000\ nobarrier\ shift\ \|\ grep\ -E\ \'barrier\ =\|Total\|Correct\'
./pthreads_2 32 100000000 nobarrier shift | grep -E 'barrier =|Total|Correct'
print -r -- %\ ./pthreads_2\ 32\ 100000000\ nobarrier\ shift\ \|\ grep\ -E\ \'barrier\ =\|Total\|Correct\'
./pthreads_2 32 100000000 nobarrier shift | grep -E 'barrier =|Total|Correct'
print -r -- %\ ./pthreads_2\ 32\ 100000000\ barrier\ shift\ \|\ grep\ -E\ \'barrier\ =\|Total\|Correct\'
./pthreads_2 32 100000000 barrier shift | grep -E 'barrier =|Total|Correct'
print -r -- %\ ./pthreads_1\ 32\ 100000000\ barrier\ shift\ \|\ grep\ -E\ \'barrier\ =\|Total\|Correct\'
./pthreads_1 32 100000000 barrier shift | grep -E 'barrier =|Total|Correct'
printf '[?25l'
