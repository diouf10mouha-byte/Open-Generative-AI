"""Build voice.wav + timeline.json from the ElevenLabs line MP3s (noe/lineN.mp3)."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
LINES = [
 "Cent vingt minutes de match. Le Barça n'a mené que six minutes… et pendant ces six minutes, il était en finale de Ligue des champions.",
 "À la pause, l'Inter mène deux à zéro. Lautaro, puis Çalhanoğlu sur penalty.",
 "Le Barça devrait être mort. Mais en six minutes, Eric García et Dani Olmo remettent tout à égalité.",
 "Et puis il y a Lamine Yamal. Dix-sept ans… et la défense de l'Inter qui tombe devant lui, l'un après l'autre.",
 "Quatre-vingt-septième minute : Raphinha. Le Barça passe devant. San Siro se tait.",
 "Il reste trois minutes à tenir. Trois. Et à la quatre-vingt-treizième, Acerbi, un défenseur de trente-sept ans, égalise.",
 "Prolongation. Frattesi. Quatre à trois. C'est fini.",
 "Raphinha en larmes. Cubarsí qui n'arrive plus à respirer. Six minutes de rêve… pour une nuit qu'ils n'oublieront jamais.",
 "Et toi, tu retiens quoi de ce match : la folie de Yamal… ou les trois minutes de trop ? Dis-le en commentaire.",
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
