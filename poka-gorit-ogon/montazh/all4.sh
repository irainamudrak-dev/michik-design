M="minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1"; O="-an -c:v libx264 -threads 1 -crf 14 -preset fast -pix_fmt yuv420p -r 24"
s(){ ffmpeg -y -loglevel error -threads 1 -framerate 24 -start_number $2 -i $1/%04d.png -frames:v 400 -vf "trim=end_frame=$3,$4setpts=$5*(PTS-STARTPTS),$M$6" $O m4/$7.mp4; echo $7 >> m4/done; }
U=",scale=1080:1920:flags=lanczos,unsharp=5:5:0.6"; rm -f m4/done
while ! grep -q ALL hi.done; do sleep 1; done
s x3 1 27 "" 2.85 "" br & s x3 121 51 "" 1.85 "" bow & s x3 121 72 "crop=744:1322:0:560," 1.5 "$U" gc & s x3 168 25 "crop=800:1422:150:330," 2.9 "$U" elc & wait
s f7 12 34 "crop=405:720:490:0,hqdn3d=1.5:1.5:3:3," 2.5 "$U" fr & python3 ramp.py el & python3 ramp.py cl & wait
echo ALL >> m4/done
