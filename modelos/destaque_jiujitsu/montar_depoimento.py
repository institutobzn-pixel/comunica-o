"""Destaque 'depoimentos alunos – Jiu-Jitsu': o vídeo do aluno dentro da moldura do Instituto (sem legenda, áudio original).
Uso: python3 montar_depoimento.py <video> <saida.mp4> <moldura.png> <crop x:y:w:h>"""
import sys, subprocess
IN, OUT, MOL, CROP = sys.argv[1:5]
x, y, w, h = CROP.split(":")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", IN, "-loop", "1", "-i", MOL, "-filter_complex",
    f"[0:v]fps=30,crop={w}:{h}:{x}:{y},scale=856:1179:flags=lanczos,hqdn3d=1.5:1.5:4:4,unsharp=5:5:0.6,pad=1080:1920:110:274:color=0x001e5a,setsar=1[v];"
    "[v][1:v]overlay=shortest=1,format=yuv420p[out]",
    "-map", "[out]", "-map", "0:a?", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-c:a", "copy", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
