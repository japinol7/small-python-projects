#!/usr/bin/env bash

# Preview all 16 ANSI colors
for i in {0..15}; do
  printf "\e[48;5;%sm  %2s  \e[0m" "$i" "$i"
  if (( i == 7 )); then echo; fi
done
echo

# Preview custom colors
printf "\n"
printf "\e[38;2;246;118;10mKEYWORD  Orange #F6760A\e[0m\n"
printf "\e[38;2;238;232;90mFUNCTION Yellow #EEE85A\e[0m\n"
printf "\e[38;2;131;205;113mSTRING   Green  #83CD71\e[0m\n"
printf "\e[38;2;202;114;252mCONSTANT Purple #CA72FC\e[0m\n"
printf "\e[38;2;51;215;180mPARAMETER Cyan   #33D7B4\e[0m\n"
printf "\e[38;2;91;173;236mNUMBER   Blue   #5BADEC\e[0m"
printf "\n"
printf "\e[38;2;234;0;119mMETADATA Pink   #EA0077\e[0m\n"
printf "\n"
printf "\e[48;2;2;2;3m  BACKGROUND #020203  \e[0m\n"
printf "\e[48;2;0;15;89m  SELECTION  #000F59  \e[0m\n"
