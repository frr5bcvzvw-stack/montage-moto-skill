# nom source debut images
ffmpeg -v error -y -ss $3 -i src/g$2.bin -an -frames:v $4 -vf "scale=1440:810:flags=lanczos+accurate_rnd+full_chroma_inp:in_color_matrix=bt2020:in_range=tv,format=rgb48le" -f rawvideo w/$1.raw
