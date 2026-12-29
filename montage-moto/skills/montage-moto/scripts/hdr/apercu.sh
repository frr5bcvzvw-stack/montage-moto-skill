# $1 plan $2 image : apercu en couleurs normales
python comp.py $1 i$1_$2.png $2; ffmpeg -v error -y -color_trc arib-std-b67 -color_primaries bt2020 -i i$1_$2.png -vf "setparams=color_trc=arib-std-b67:color_primaries=bt2020:colorspace=gbr:range=pc,zscale=t=linear:npl=300,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:r=pc,format=rgb24,scale=1080:-2" s$1_$2.png
