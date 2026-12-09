"""Build voice.wav + timeline.json from the ElevenLabs line MP3s (vo/lineN.mp3)."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
LINES = [
 "Vers 1311. Empire du Mali. Le roi le plus puissant d'Afrique de l'Ouest regarde l'océan… et se pose une question.",
 "Abubakari Deux veut savoir ce qu'il y a de l'autre côté de l'Atlantique.",
 "Il fait construire deux cents pirogues, remplies d'hommes, d'or et de vivres pour des années. Un seul ordre : ne revenez pas avant d'avoir trouvé la fin de l'océan.",
 "Les mois passent. Puis, une seule pirogue revient.",
 "Son capitaine raconte : au milieu de la mer, un courant puissant, comme un fleuve. Les autres pirogues s'y sont engouffrées. Aucune n'est revenue.",
 "N'importe quel roi aurait abandonné. Lui, non.",
 "Il fait préparer deux mille pirogues. Mille pour ses hommes. Mille pour l'eau et les vivres. Et cette fois… il monte lui-même à bord.",
 "Avant de partir, il confie le pouvoir à un homme de sa famille. Son nom : Kankou Moussa.",
 "Moussa deviendra l'un des hommes les plus riches de l'histoire. Et c'est lui qui racontera ce départ, au Caire, en 1324.",
 "Abubakari, lui, n'est jamais revenu. Certains pensent qu'il a atteint l'Amérique, près de deux siècles avant Christophe Colomb. Mais aucune preuve ne l'a jamais confirmé.",
 "[whispering] Alors… un roi africain a-t-il traversé l'Atlantique avant Colomb ? Dis-moi ce que tu en penses.",
]
GAP, LEAD = 0.55, 0.6
def dur(f):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
# trim leading/trailing silence of each line to keep the pace tight
t, tl, inputs, filt = LEAD, [], [], []
for i, text in enumerate(LINES):
    src = os.path.join(D, "vo", f"line{i}.mp3"); out = os.path.join(D, "vo", f"trim{i}.wav")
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
