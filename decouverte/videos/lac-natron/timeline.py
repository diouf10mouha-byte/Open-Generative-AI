"""Build voice.wav + timeline.json from the ElevenLabs line MP3s (noe/lineN.mp3)."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
LINES = [
 "Il existe un lac en Afrique qui transforme les animaux en statues… et pourtant, des millions d'oiseaux viennent y naître.",
 "Le lac Natron, en Tanzanie. Vu du ciel, il est rouge sang.",
 "Son eau peut monter à quarante degrés. Et son pH atteint dix et demi : presque autant que l'ammoniaque.",
 "La faute aux volcans autour, qui remplissent le lac de natron : le sel que les Égyptiens utilisaient… pour momifier leurs morts.",
 "Résultat : les animaux qui meurent dans ce lac ne pourrissent pas. Ils se calcifient… et restent figés, comme des statues.",
 "En 2013, le photographe Nick Brandt a ramassé ces oiseaux pétrifiés sur la rive. Ses photos ont fait le tour du monde.",
 "Mais attention : le lac ne transforme personne en pierre d'un coup. Les animaux meurent d'abord… puis le natron les conserve.",
 "Et le plus fou ? Ce lac mortel est la plus grande nurserie de flamants nains au monde. Environ trois sur quatre y naissent.",
 "Leurs prédateurs ne peuvent pas les suivre dans cette eau. Pour eux, l'enfer est l'endroit le plus sûr de la planète.",
 "Et toi, tu oserais t'approcher de ce lac ? Dis-le en commentaire.",
]
GAP, LEAD = 0.25, 0.15
def dur(f):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
# trim leading/trailing silence of each line to keep the pace tight
t, tl, inputs, filt = LEAD, [], [], []
for i, text in enumerate(LINES):
    src = os.path.join(D, "noe", f"line{i}.mp3"); out = os.path.join(D, "noe", f"trim{i}.wav")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
        "-ar","44100","-ac","1",out], check=True)
    d = dur(out); tl.append({"text": text, "start": round(t,3), "end": round(t+d,3)})
    inputs += ["-i", out]; ms = int(t*1000); filt.append(f"[{i}:a]adelay={ms}|{ms}[a{i}]"); t += d + GAP
total = t + 0.8
filt.append("".join(f"[a{i}]" for i in range(len(LINES))) + f"amix=inputs={len(LINES)}:normalize=0,apad,atrim=0:{total:.2f}[out]")
subprocess.run(["ffmpeg","-y","-loglevel","error",*inputs,"-filter_complex",";".join(filt),"-map","[out]","-ac","2",os.path.join(D,"voice.wav")], check=True)
json.dump({"total": round(total,2), "lines": tl}, open(os.path.join(D,"timeline.json"),"w"), ensure_ascii=False, indent=1)
print("total", round(total,2)); [print(l["start"], l["end"], l["text"][:50]) for l in tl]
