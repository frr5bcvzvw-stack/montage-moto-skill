# planche d'apercu en couleurs normales : colonnes puis temps
C=$1; shift; rm -rf im; mkdir im; printf '%s\n' "$@" | xargs -P4 -n4 python3 py/comp.py img
ffmpeg -v error -y -pattern_type glob -i 'im/*.png' -vf "setparams=color_trc=arib-std-b67:color_primaries=bt2020:colorspace=gbr:range=pc,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:r=pc,format=rgb24,scale=${L:-480}:-2,tile=${C}x$(( ($#+C-1)/C )):padding=4" -frames:v 1 an/planche.jpg
