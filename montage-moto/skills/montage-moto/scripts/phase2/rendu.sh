# bash rendu.sh SORTIE.mp4 : rendu complet en morceaux, 4 à la fois, puis assemblage avec music.wav
N=$(python -c "from edl import N;print(N)");export N;mkdir -p seg;rm -f seg/s_*.mp4
seq 0 131 $((N-1)) | xargs -P4 -I{} sh -c 'e=$(({}+131)); [ $e -gt $N ] && e=$N; python comp.py {} $e $(printf seg/s_%05d.mp4 {}) && echo ok {}' || exit 1
ls seg/s_*.mp4 | sed "s#seg/\(.*\)#file '\1'#" > seg/l.txt
ffmpeg -v error -y -f concat -i seg/l.txt -i music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "$1" && echo FINI
