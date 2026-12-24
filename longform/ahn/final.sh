#!/bin/bash
# python-free final encode: two halves at the same time (video only), then joined with the sound.  bash final.sh <crf> <out.mp4>
cd /home/claude/yt/long; CRF=$1; OUT="$2"
python3 - <<'PY'
from filmar import shots
S=shots(); h=min(range(1,len(S)),key=lambda i:abs(S[i]['a']-S[-1]['b']/2))
for n,q in (('A',S[:h]),('B',S[h:])): open(f'lista_{n}.txt','w').write(''.join(f"file '{x['f']}'\n" for x in q)); open(f't0_{n}','w').write(str(q[0]['a']/30))
PY
half() { t=$(cat t0_$1); ffmpeg -v error -y -f concat -safe 0 -i lista_$1.txt -vf "split[a][b];[b]bilateral=sigmaS=1.6:sigmaR=0.09:planes=7[c];[a][c]blend=all_mode=average,hqdn3d=0:0:6:6,setpts=PTS-STARTPTS+$t/TB,ass=textos.ass:fontsdir=ttf,setpts=PTS-STARTPTS,format=yuv420p" -an -c:v libx264 -preset medium -crf $CRF -aq-mode 3 -g 60 -profile:v high -level 4.1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 -progress prog_$1.txt mitad_$1.tmp.mp4 && mv mitad_$1.tmp.mp4 mitad_$1.mp4; }
rm -f mitad_*.mp4; half A & half B & wait
printf "file 'mitad_A.mp4'\nfile 'mitad_B.mp4'\n" > lista_AB.txt
ffmpeg -v error -y -f concat -safe 0 -i lista_AB.txt -i son/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT" && echo "done $(stat -c %s "$OUT")"
