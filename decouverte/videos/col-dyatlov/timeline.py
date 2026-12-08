"""Build voice.wav + timeline.json from the ElevenLabs line MP3s (noe/lineN.mp3)."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
LINES = [
 "Février 1959. Neuf randonneurs expérimentés partent dans les montagnes de l'Oural. Aucun ne reviendra.",
 "Quand les secours retrouvent leur tente, elle a été découpée… de l'intérieur.",
 "Des traces de pas descendent la pente. Certains marchaient en chaussettes, ou pieds nus. Dehors, il faisait moins trente degrés.",
 "Les premiers corps sont retrouvés à peine habillés, sous un grand cèdre, à côté des restes d'un petit feu.",
 "Les derniers ne seront découverts qu'au printemps. Côtes brisées, crâne fracturé… comme après un choc violent.",
 "L'une des victimes n'a plus de langue. Et sur certains vêtements, on détecte des traces de radioactivité.",
 "Le peuple Mansi a un nom pour cette montagne : la Montagne Morte.",
 "Pendant soixante ans, on a tout imaginé : une attaque, un essai militaire secret… même des extraterrestres.",
 "En 2019, la Russie rouvre l'enquête. Sa conclusion : une avalanche. Une plaque de neige tombée sur la tente, en pleine nuit.",
 "Mais une question reste sans réponse.",
 "Qu'est-ce qui pousse neuf montagnards expérimentés à fuir dans la nuit, presque nus, par moins trente ? Et toi… tu crois à l'avalanche ?",
]
GAP, LEAD = 0.55, 0.6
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
