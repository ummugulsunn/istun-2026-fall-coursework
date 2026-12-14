#!/bin/zsh
cd ~/Desktop/CSE464_Assignment4
print -r -- %\ g++\ -O2\ -std=c++17\ -pthread\ Ummugulsun_Turkmen_Pthreads_1.cpp\ -o\ pthreads_1
g++ -O2 -std=c++17 -pthread Ummugulsun_Turkmen_Pthreads_1.cpp -o pthreads_1
print -r -- %\ ./pthreads_1\ 8
./pthreads_1 8
print -r -- %\ ./pthreads_1\ 64
./pthreads_1 64
printf '[?25l'
