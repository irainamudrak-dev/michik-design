V=/home/user/michik-design/poka-gorit-ogon/film-2/video
h(){ mkdir -p h$1; ffmpeg -y -loglevel error -threads 1 -ss $2 -t 1.05 -i $V/scena-2.mp4 -vf "minterpolate=fps=120:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -threads 1 -q:v 1 -qmin 1 h$1/%04d.jpg; echo h$1 >> hi.done; }
rm -f hi.done; h 0 4.75 & h 1 5.55 & h 2 6.35 & h 3 7.15 & wait; echo ALL >> hi.done
