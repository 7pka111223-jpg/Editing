#!/usr/bin/env bash
# Music bed for the Ladies Only reel: ACE-Step bed (music/bed_120_s111.wav), offset so its fuller section
# lands on the checklist (music 7.76 s -> video 4.63 s), EQ dip where Arabic consonants live, set to -23 LUFS
# before ducking; the voice ducks it a further ~5 dB in the final mix (see out/ encode).
set -euo pipefail
cd "$(dirname "$0")/.."
OFF=3.126; DUR=22.016
ffmpeg -v error -y -ss $OFF -t $DUR -i music/bed_120_s111.wav \
  -af "highpass=f=35,equalizer=f=2500:t=o:w=1.4:g=-4,equalizer=f=350:t=o:w=1:g=-2,afade=t=in:d=0.06,afade=t=out:st=21.35:d=0.66" \
  -ar 48000 -c:a pcm_f32le sfx/bed_raw.wav
I=$(ffmpeg -hide_banner -i sfx/bed_raw.wav -af ebur128 -f null - 2>&1 | awk '/^ +I:/{v=$2} END{print v}')
G=$(python3 -c "print(round(-23-($I),2))")
ffmpeg -v error -y -i sfx/bed_raw.wav -af "volume=${G}dB" -c:a pcm_f32le sfx/bed.wav
echo "bed measured $I LUFS -> gain $G dB -> sfx/bed.wav"
