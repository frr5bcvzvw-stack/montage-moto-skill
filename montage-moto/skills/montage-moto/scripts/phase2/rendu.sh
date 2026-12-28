# bash rendu.sh SORTIE.mp4 [paroles] : fond sans texte, puis paroles et music.wav, en morceaux, 4 à la fois
# avec « paroles » : garde le fond déjà calculé et refait seulement le texte (quelques minutes)
N=$(python -c "from edl import N;print(N)");export N;mkdir -p fond seg
par(){ seq 0 131 $((N-1)) | xargs -P4 -I{} sh -c 'e=$(({}+131)); [ $e -gt $N ] && e=$N; python '$1' {} $e $(printf '$2'/s_%05d.mp4 {}) && echo ok {}'; }
[ "$2" = paroles ] || par comp.py fond || exit 1
par paroles.py seg || exit 1
for i in $(seq 0 131 $((N-1))); do printf "file 's_%05d.mp4'\n" $i; done > seg/l.txt
ffmpeg -v error -y -f concat -i seg/l.txt -i music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "$1" && echo FINI
