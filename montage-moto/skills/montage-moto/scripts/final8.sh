# V5 : intro lecteur iPhone (288 images) + montage, en parties parallèles. OUT = dossier de sortie
export TEXTE=noir
venv/bin/python -I s/intro_audio.py
venv/bin/python -I s/comp8.py -288 0 w/b_i.mp4 & for q in 0 1 2 3; do venv/bin/python -I s/comp8.py $((q*639)) $((q*639+639)) w/b_$q.mp4 & done; wait
for q in i 0 1 2 3; do echo "file b_$q.mp4"; done > w/bl.txt
for p in mix5:musique_et_moto solo5:moto_seule; do O=${OUT:-out}/montage_${p#*:}.mp4
ffmpeg -v error -y -f concat -i w/bl.txt -i au/${p%%:*}.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 23.7 -movflags +faststart $O
ffprobe -v error -count_packets -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_read_packets -of compact $O; done
venv/bin/python -I s/chk2.py $O
