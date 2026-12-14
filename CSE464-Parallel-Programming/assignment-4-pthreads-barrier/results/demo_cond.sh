#!/bin/zsh
cd ~/Desktop/CSE464_Assignment4
print -r -- %\ g++\ -O2\ -std=c++17\ -pthread\ Ummugulsun_Turkmen_Pthreads_2.cpp\ -o\ pthreads_2
g++ -O2 -std=c++17 -pthread Ummugulsun_Turkmen_Pthreads_2.cpp -o pthreads_2
print -r -- %\ ./pthreads_2\ 8
./pthreads_2 8
print -r -- %\ ./pthreads_2\ 64
./pthreads_2 64
printf '[?25l'
