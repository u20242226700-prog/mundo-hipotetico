#!/bin/bash
# uso: ./procesar_voz.sh TEMPO_NARRADOR TEMPO_PERSONAJES
python3 - "$1" "$2" <<'P'
import json, subprocess, sys
tn, tc = sys.argv[1], sys.argv[2]
for x in json.load(open('lineas.json')):
    t = tn if x['voz'] == 'N' else tc
    i = 'voz/v%03d.wav' % x['i']; o = 'voz/v%03d_f.wav' % x['i']
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.3:stop_threshold=-45dB,"
          "atempo=%s,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" % t)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", i, "-af", af, "-ar", "44100", "-ac", "1", o], check=True)
P
