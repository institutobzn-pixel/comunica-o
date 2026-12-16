"""Story — Coffee break com os vídeos (16/12/2026). 1080x1920.
Vídeos sem filtro, sem correção de cor e sem IA; som ambiente original; fusão suave e final em preto.
Uso: python3 montar_videos.py <video_painel.mp4> <video_mesa.mp4> <pasta_overlays> <saida.mp4>"""
import sys, subprocess
V1, V2, OV, OUT = sys.argv[1:5]
CENAS = [(V1, 0.0, 7.1), (V2, 0.0, 8.95)]   # (vídeo, início, duração)
XF = 0.7; PRETO = 1.5
T2 = CENAS[0][2] - XF; T_FIM = T2 + CENAS[1][2]; DUR = T_FIM + PRETO
ins = []; fg = []
for i, (v, a, d) in enumerate(CENAS):
    ins += ["-ss", f"{a}", "-t", f"{d}", "-i", v]
    fg.append(f"[{i}:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{i}]")
    fg.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
ins += ["-f", "lavfi", "-t", f"{PRETO + XF}", "-i", "color=c=black:s=1080x1920:r=30"]
fg.append("[2:v]format=yuv420p,setsar=1[v2]")
fg.append(f"[v0][v1]xfade=transition=fade:duration={XF}:offset={T2:.3f}[x1]")
fg.append(f"[x1][v2]xfade=transition=fade:duration={XF}:offset={T_FIM - XF:.3f}[x2]")
ins += ["-loop", "1", "-t", "4.6", "-i", f"{OV}/agora.png"]
fg.append("[3:v]format=rgba,fade=in:st=0:d=0.4:alpha=1,fade=out:st=4.2:d=0.4:alpha=1,setpts=PTS+0.4/TB[o]")
fg.append(f"[x2][o]overlay=eof_action=pass,trim=0:{DUR:.3f},format=yuv420p[vout]")
fg.append(f"[a0][a1]acrossfade=d={XF},afade=t=in:d=0.3,afade=t=out:st={T_FIM - 1.0:.3f}:d=1.0,apad,atrim=0:{DUR:.3f}[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, round(DUR, 2), "s")
