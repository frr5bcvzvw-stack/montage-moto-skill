cd /tmp/claude-0/s/169012270233/scratchpad
python3 py/bruits.py >/dev/null && ffmpeg -v error -y -i son/final_brut.wav -af "aresample=192000,alimiter=limit=0.82:attack=3:release=80:level=false:latency=true,aresample=48000" -c:a pcm_s24le son/final4.wav
rm -rf seg4; mkdir seg4
seq 0 31 | xargs -P 4 -I{} sh -c 'a=$(({}*3139/32)); b=$((({}+1)*3139/32)); python3 py/comp.py $(printf seg4/%02d.mp4 {}) $a $b && echo {} ok >> seg4/log'
for i in $(seq -w 0 31); do echo "file '$PWD/seg4/$i.mp4'"; done > seg4/l.txt
ffmpeg -v error -y -f concat -safe 0 -i seg4/l.txt -i son/final4.wav -map 0:v -map 1:a -c:v copy -tag:v hvc1 -c:a aac -b:a 256k -movflags +faststart reel_v4.mp4; wc -l < seg4/log
ffprobe -v error -count_packets -show_entries stream=nb_read_packets,duration -of compact reel_v4.mp4
