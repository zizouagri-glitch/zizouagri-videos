"""Voix off française + sous-titres FR/EN incrustés (même méthode que la semaine 1).

Utilisé par construire.py quand le module de la semaine définit NARRATION :
  NARRATION = {"09-nom": [(texte_lu, sous_titres_fr, sous_titres_en), ... une entrée par scène (6)]}
- texte_lu : ce que dit la voix. Nombres en toutes lettres, « pé-ache » pour pH.
- sous_titres_fr / sous_titres_en : coupés en morceaux avec « | », MÊME nombre de morceaux dans les deux langues.
- Dernière scène : finir par « Abonne-toi pour une astuce agricole chaque jour ! » / « Subscribe for a farming tip every day! ».
Voix : Piper fr_FR-siwis-medium (variable VOICE, installée par moteur/installer.sh). Police : Montserrat.
"""
import os, subprocess, wave

VOICE = os.environ.get("VOICE", os.path.expanduser("~/.local/share/piper/fr_FR-siwis-medium.onnx"))
ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Montserrat,54,&H00FFFFFF,&H00FFFFFF,&H30234F22,&H30234F22,-1,0,0,0,100,100,0,0,3,14,0,2,90,90,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
_voix = None

def ts(t, srt=False):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",") if srt else f"{int(h)}:{int(m):02d}:{s:05.2f}"

def ajouter_voix(src, durees, narration, out, dossier_srt, tmp):
    """src : MP4 avec musique ; durees : durée de chaque scène (s) ; narration : liste (lu, fr, en) par scène."""
    global _voix
    from piper import PiperVoice, SynthesisConfig
    if _voix is None: _voix = PiperVoice.load(VOICE)
    assert len(durees) == len(narration), "NARRATION : il faut une entrée par scène"
    os.makedirs(tmp, exist_ok=True); os.makedirs(dossier_srt, exist_ok=True)
    base = os.path.basename(out)[:-4]
    inputs, filt, cues, t0 = ["-i", src], [], [], 0.0
    for i, (d, (lu, fr, en)) in enumerate(zip(durees, narration)):
        w = os.path.join(tmp, f"{base}-{i}.wav")
        with wave.open(w, "wb") as f:
            _voix.synthesize_wav(lu, f, syn_config=SynthesisConfig(length_scale=0.95))
        with wave.open(w) as f: L = f.getnframes() / f.getframerate()
        room = d - (0.35 if i < len(durees) - 1 else 0.2)
        tempo = max(1.0, L / room)
        if tempo > 1.25: print(f"ATTENTION {base} scène {i} : texte trop long (x{tempo:.2f}), raccourcir")
        start = t0 + 0.25
        inputs += ["-i", w]
        filt.append(f"[{i+1}]atempo={tempo:.3f},aresample=44100,adelay={int(start*1000)}:all=1,volume=1.25[v{i}]")
        frs, ens = [x.strip() for x in fr.split("|")], [x.strip() for x in en.split("|")]
        assert len(frs) == len(ens), f"{base} scène {i} : pas le même nombre de morceaux FR/EN"
        spk = L / tempo; tot = sum(len(x) for x in frs); t = start
        for k, (a, b) in enumerate(zip(frs, ens)):
            e = t + spk * len(a) / tot
            end = min(t0 + d - 0.05, e + 0.5) if k == len(frs) - 1 else e
            cues.append((t, end, a, b)); t = e
        t0 += d
    n = len(durees)
    filt.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0[vo]")
    filt.append("[0:a]volume=0.25[m]")
    filt.append("[m][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
    ass = os.path.join(tmp, f"{base}.ass")
    with open(ass, "w") as f:
        f.write(ASS_HEAD)
        for a, b, fr_, en_ in cues:
            f.write(f"Dialogue: 0,{ts(a)},{ts(b)},S,,0,0,0,,{fr_}\\N{{\\fs46\\b0\\c&H0040C8F5&}}{en_}\n")
    for lang, idx in (("fr", 2), ("en", 3)):
        with open(os.path.join(dossier_srt, f"{base}.{lang}.srt"), "w") as f:
            for j, c in enumerate(cues, 1):
                f.write(f"{j}\n{ts(c[0], True)} --> {ts(c[1], True)}\n{c[idx]}\n\n")
    filt.append(f"[0:v]ass={ass}[vv]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[vv]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
