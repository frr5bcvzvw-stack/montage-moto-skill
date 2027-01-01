# rendu en 4 morceaux puis assemblage
cd /tmp/claude-0/s/169012270233/scratchpad; mkdir -p seg; rm -f seg/*
N=3139; n=16; seq 0 $((n-1)) | xargs -P 4 -I{} sh -c 'a=$(({}*'$N'/'$n')); b=$((({}+1)*'$N'/'$n')); python3 py/comp.py $(printf seg/%02d.mp4 {}) $a $b && echo {} ok >> seg/log'
for i in $(seq -w 0 15); do echo "file '$PWD/seg/$i.mp4'"; done > seg/l.txt
ffmpeg -v error -y -f concat -safe 0 -i seg/l.txt -i son/final.wav -map 0:v -map 1:a -c:v copy -tag:v hvc1 -c:a aac -b:a 256k -movflags +faststart reel_final.mp4 && echo FINI >> seg/log
