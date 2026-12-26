#!/bin/zsh
# gira.sh ripresa[,ripresa] [altre opzioni di gira.mjs]
cd ${0:A:h}; node gira.mjs --esce ../prove12/q --solo $1 ${@:2}
