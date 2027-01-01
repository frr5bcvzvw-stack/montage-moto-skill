seq 0 300 3300 | xargs -P4 -I{} sh -c 'python3 py/comp.py out/$(printf %04d {}).mp4 {} $(({}+300))'
(cd out; for f in 0*.mp4 1*.mp4 2*.mp4 3*.mp4; do echo "file $f"; done > l.txt)
ffmpeg -v error -y -f concat -safe 0 -i out/l.txt -i an/son.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -tag:v hvc1 -movflags +faststart -t 30 out/LOSER_2K_HDR_120.mp4; echo FINI
