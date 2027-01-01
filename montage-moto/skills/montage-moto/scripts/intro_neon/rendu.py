import subprocess,multiprocessing as mp,scene as s,time
from timing import *
def f(i): return s.hlg10(s.render(i/FPS),i)
if __name__=="__main__":
    c=f"ffmpeg -y -v error -f rawvideo -pix_fmt yuv420p10le -s 1440x2560 -r {FPS} -color_range tv -colorspace bt2020nc -color_primaries bt2020 -color_trc arib-std-b67 -i - -i son.wav -map 0:v -map 1:a -c:v libx265 -preset medium -crf 15 -pix_fmt yuv420p10le -profile:v main10 -tag:v hvc1 -x265-params log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:aq-mode=3:hdr-opt=1:repeat-headers=1:keyint=120:vbv-maxrate=90000:vbv-bufsize=90000 -color_range tv -colorspace bt2020nc -color_primaries bt2020 -color_trc arib-std-b67 -c:a aac -b:a 320k -movflags +faststart intro.mp4".split()
    p=subprocess.Popen(c,stdin=subprocess.PIPE); a=time.time()
    with mp.Pool(4) as P:
        for i,b in enumerate(P.imap(f,range(N))):
            p.stdin.write(b)
            if i%120==0: print(i,round(time.time()-a),flush=True)
    p.stdin.close(); print("fin",p.wait())
