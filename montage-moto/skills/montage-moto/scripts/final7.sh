# V4 : rendu en 4 parties parallèles, son repris des mixages de moto4.py. OUT = dossier de sortie
export TEXTE=noir
for q in 0 1 2 3; do venv/bin/python -I s/comp7.py $((q*639)) $((q*639+639)) w/b_$q.mp4 & done; wait
for q in 0 1 2 3; do echo "file b_$q.mp4"; done > w/bl.txt
for p in mix4:musique_et_moto solo4:moto_seule; do O=${OUT:-out}/montage_${p#*:}.mp4
ffmpeg -v error -y -f concat -i w/bl.txt -i au/${p%%:*}.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 21.3 -movflags +faststart $O
ffprobe -v error -count_packets -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_read_packets -of compact $O; done
venv/bin/python -I s/chk2.py $O
