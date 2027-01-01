N=$(python3 -c "print(int(($3)*120+6))")
ffmpeg -v error -y -threads 2 -ss $2 -i ../clip2/v.bin -an -frames:v $N -vf "scale=1440:810:flags=lanczos+accurate_rnd+full_chroma_inp:in_color_matrix=bt2020:in_range=tv,format=rgb48le" -f rawvideo w/$1.raw
