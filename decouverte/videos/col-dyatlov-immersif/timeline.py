"""Build voice.wav + timeline.json from the ElevenLabs line MP3s (vo/lineN.mp3)."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
LINES = [
 "Vingt-huit janvier 1959. Oural du Nord. Tu as vingt et un ans… et ton dos te brûle à chaque pas.",
 "Tu ne peux pas continuer. Tu serres la main d'Igor, ton chef. Et tu regardes tes neuf amis s'enfoncer dans la neige.",
 "[whispering] Tu ne le sais pas encore… mais tu viens de leur dire adieu.",
 "Un mois plus tard, le téléphone sonne. Sur le flanc d'une montagne, les secours ont retrouvé la tente de tes amis.",
 "Elle est vide. Déchirée. Découpée au couteau… de l'intérieur.",
 "Dans la neige, des traces de pas descendent la pente. En chaussettes. Pieds nus. Cette nuit-là, il faisait moins trente.",
 "Sous un grand cèdre, deux de tes amis. En sous-vêtements, près d'un feu éteint. Les branches sont arrachées jusqu'à cinq mètres de haut… comme s'ils avaient grimpé pour voir quelque chose.",
 "Au printemps, la neige fond. Dans un ravin, les quatre derniers. Côtes brisées. Crâne fracturé. Et Lioudmila… n'a plus de langue.",
 "On te demande d'identifier leurs affaires. Chaque pull. Chaque gant. Tu les reconnais tous.",
 "Tu passes ta vie à chercher. Une avalanche ? L'armée ? Autre chose ? Personne ne te donne de réponse.",
 "[whispering] En 2013, avant de mourir, tu fais un dernier vœu : pouvoir poser une seule question à Dieu.",
 "Qu'est-il vraiment arrivé à mes amis, cette nuit-là ? … Et toi, tu as une idée ?",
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
