V=/home/user/michik-design/poka-gorit-ogon/film-2/video
I="-i m2/s1.mp4 -i m2/s2a.mp4 -i m2/s2b.mp4 -i m2/s3a.mp4 -i m2/s3b.mp4 -i m2/s4.mp4 -i $V/scena-5.mp4 -i $V/scena-6.mp4 -i m2/fin.mp4"
F=""; for i in 0 1 2 3 4 5 6 7 8; do F="$F[$i:v]settb=1/24,setpts=N,setsar=1,format=yuv420p[a$i];"; done
F="$F[a0][a1]xfade=fade:0.6:6.9[b1];[b1][a2]xfade=fade:0.7:7.7[b2];[b2][a3]xfade=fade:0.6:11.225[b3];[b3][a4]xfade=fade:0.5:12.515[b4];[b4][a5]xfade=fade:0.6:15.5[b5];[b5][a6]xfade=fade:0.7:22[b6];[b6][a7]xfade=fade:0.6:26.94[b7];[b7][a8]xfade=fade:0.8:32.31,fade=t=out:st=39.8:d=0.5,format=yuv420p[v]"
ffmpeg -y -loglevel error $I -i m2/mix.wav -filter_complex "$F" -map "[v]" -map 9:a -t 40.3 -c:v libx264 -preset fast -crf 19 -maxrate 13M -bufsize 26M -r 24 -c:a aac -b:a 256k -movflags +faststart m2/film2.mp4 && echo JOIN_OK
