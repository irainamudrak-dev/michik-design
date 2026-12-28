# slow motion pieces for the 60 s cut:  name scene start raw_len factor crop
V=/home/user/michik-design/poka-gorit-ogon/film-2/video
one(){ C=""; U=""; [ -n "$6" ] && { C="crop=$6,"; U=",scale=1080:1920:flags=lanczos,unsharp=5:5:0.5"; }
ffmpeg -y -loglevel error -threads 1 -ss $3 -t $4 -i $V/scena-$2.mp4 -vf "${C}setpts=$5*(PTS-STARTPTS),minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1${U}" -an -c:v libx264 -threads 1 -crf 14 -preset fast -pix_fmt yuv420p -r 24 m3/$1.mp4 && echo $1 >> m3/done; }
export -f one; export V
printf '%s\n' "el 2 4.55 3.45 2.05" "elc 3 5.0 3.0 2.15 634:1126:230:480" "s4a 4 0 2.6 1.75" "gc 3 5.0 3.0 1.5 744:1322:0:560" "bow 3 5.0 2.2 1.85" "br 3 0 1.08 2.85" "fire 2 0 1.0 2.5" "s4b 4 4.05 3.95 1.12" | xargs -P 4 -I{} bash -c 'one {}'
sed 's/p=t\/7.5;/p=t\/11.8;/; s/(t-5.2)\/2.3/(t-8.9)\/2.9/; s/k\*45,k\*45+45/k*71,k*71+71/; s/m2\/s1_/m3\/s1_/' s1b.py > s1c.py
sed 's/ss(0,8,/ss(0,12,/; s/k\*48,k\*48+48/k*70,k*70+70/; s/m2\/fin/m3\/fin/' comp2.py > comp3.py
for k in 0 1 2 3; do python3 s1c.py $k & done; wait; echo s1 >> m3/done
for k in 0 1 2 3; do python3 comp3.py f $k & done; wait; echo ALL >> m3/done
