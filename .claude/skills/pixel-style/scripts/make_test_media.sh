#!/usr/bin/env bash
# Synthetic 8 s portrait "talking head" (a block figure on a gradient, with a tone for audio) and three card
# clips, for testing pixel_style.py without real footage: bash make_test_media.sh <dir>
set -euo pipefail
D="${1:?usage: make_test_media.sh <dir>}"; mkdir -p "$D"; cd "$D"
F=/usr/share/fonts/opentype/inter/Inter-Bold.otf
ffmpeg -v error -y -f lavfi -i "gradients=s=1080x1920:c0=0x2a3a4a:c1=0x101418:x0=0:y0=0:x1=1080:y1=1920:speed=0.002" \
  -f lavfi -i "sine=f=220:d=8" -t 8 -r 30 \
  -vf "drawbox=x=390:y=420:w=300:h=380:color=0xc89a7a@1:t=fill,drawbox=x=300:y=800:w=480:h=1120:color=0x30343a@1:t=fill,drawtext=fontfile=$F:text='t=%{pts\:flt}':fontsize=40:fontcolor=white:x=40:y=40,format=yuv420p" \
  -af "volume='0.4+0.3*sin(2*PI*3*t)':eval=frame" -c:v libx264 -crf 20 -c:a aac -shortest talk.mp4
ffmpeg -v error -y -f lavfi -i "mandelbrot=s=720x960:rate=30" -t 8 -pix_fmt yuv420p c1.mp4
ffmpeg -v error -y -f lavfi -i "smptehdbars=s=720x960:rate=30" -t 8 -pix_fmt yuv420p c2.mp4
ffmpeg -v error -y -f lavfi -i "cellauto=s=720x960:rate=30:rule=110" -t 8 -pix_fmt yuv420p c3.mp4
ls -la
