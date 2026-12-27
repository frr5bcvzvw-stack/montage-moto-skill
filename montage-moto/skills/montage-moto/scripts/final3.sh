rm -f w/n_*.mp4 w/nfinal.done
for q in 0 1 2 3; do venv/bin/python -I s/comp3.py $((q*639)) $((q*639+639)) w/n_$q.mp4 & done; wait
for q in 0 1 2 3; do echo "file n_$q.mp4"; done > w/nl.txt
V=/home/user/montage-moto-skill/out/corvuxx_4plans_drop_couleur_2K120.mp4
ffmpeg -v error -y -f concat -i w/nl.txt -ss 4.0 -t 21.3 -i ref/a44.wav -map 0:v -map 1:a -c:v copy -af "afade=in:d=0.02,afade=out:st=21.15:d=0.15" -c:a aac -b:a 256k -movflags +faststart $V
ffprobe -v error -count_packets -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_read_packets -of compact $V
venv/bin/python -I s/chk2.py $V
rm -rf w/q3; mkdir w/q3; ffmpeg -v error -y -i $V -vf "select='eq(n,2)+eq(n,1750)+eq(n,2151)+eq(n,2153)+eq(n,130)+eq(n,650)+eq(n,656)+eq(n,900)+eq(n,1200)+eq(n,1306)+eq(n,1307)+eq(n,1520)+eq(n,1946)+eq(n,2110)+eq(n,2550)',crop=1440:810:0:875,scale=720:-1" -vsync 0 w/q3/%02d.png
montage -label '%t' w/q3/*.png -tile 3x -geometry +3+3 w/q3.jpg
