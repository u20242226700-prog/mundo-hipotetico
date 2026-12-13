#!/bin/bash
set -e
ffmpeg -y -loglevel error -f concat -safe 0 -i lista.txt -c copy todo.mp4
ffmpeg -y -loglevel error -i todo.mp4 -vf hqdn3d=3:3:6:6 -c:v libx264 -preset faster -tune animation -b:v 1100k -pass 1 -passlogfile p2 -an -f mp4 /dev/null
ffmpeg -y -loglevel error -i todo.mp4 -vf hqdn3d=3:3:6:6 -c:v libx264 -preset faster -tune animation -b:v 1100k -pass 2 -passlogfile p2 -pix_fmt yuv420p -af loudnorm=I=-15:TP=-1.5:LRA=11 -c:a aac -b:a 128k -ar 44100 -movflags +faststart video.mp4
echo LISTO
