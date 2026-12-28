python3 - <<'P'
import subprocess as sp
V='/home/user/michik-design/poka-gorit-ogon/film-2/video/'
C=[('m3/s1.mp4',0,0),('m4/gc.mp4',11.2,.6),('m3/fire.mp4',14.9,.6),('m4/el.mp4',16.6,.7),('m4/br.mp4',22.9,.6),('m4/bow.mp4',25.3,.5),('m4/cl.mp4',28.5,.6),('m4/elc.mp4',31.8,.6),('m3/s4.mp4',34.1,.6),(V+'scena-5.mp4',41.8,.7),('m4/fr.mp4',45.7,.5),(V+'scena-6.mp4',48.5,.5),('m3/fin.mp4',51.5,.8)]
end=63.0; F='';cur='a0'
for i,(f,st,x) in enumerate(C):
    need=(C[i+1][1]+C[i+1][2] if i+1<len(C) else end)-st; d=float(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',f]))
    print(f.split('/')[-1],round(d,2),'need',round(need,2),'' if d>=need-.05 else 'SHORT')
    F+=f'[{i}:v]settb=1/24,setpts=N,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1,trim=duration={need+.04}[a{i}];'
for i in range(1,len(C)): F+=f'[{cur}][a{i}]xfade=fade:{C[i][2]}:{C[i][1]}[b{i}];'; cur=f'b{i}'
F+=f'[{cur}]fade=t=out:st=62.4:d=0.6,format=yuv420p[v];[{len(C)}:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[au]'
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',c[0]] for c in C],[])+['-i','m4/mix_v0.wav','-filter_complex',F,'-map','[v]','-map','[au]','-t','63.0','-c:v','libx264','-preset','veryfast','-crf','19','-maxrate','12M','-bufsize','24M','-r','24','-c:a','aac','-b:a','256k','-movflags','+faststart','m4/film.mp4']
print('exit',sp.call(cmd))
P
