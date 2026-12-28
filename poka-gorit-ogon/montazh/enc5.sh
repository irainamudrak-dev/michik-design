ffmpeg -y -loglevel error -framerate 24 -start_number 1 -i g5/%04d.png -frames:v 82 -c:v libx264 -crf 12 -pix_fmt yuv420p a5.mp4
ffmpeg -y -loglevel error -framerate 24 -start_number 130 -i g5/%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p b5.mp4
ffmpeg -y -loglevel error -i a5.mp4 -i b5.mp4 -filter_complex "xfade=duration=0.5:offset=2.9,format=yuv420p" -c:v libx264 -crf 17 -preset medium -movflags +faststart s5.mp4
