"""Story da Lúcia editado pela equipe (legenda + música): só acrescenta a logo azul e o cartão final.
O vídeo não recebe filtro nenhum: só é ampliado para 1080x1920. Total exatamente 60 s.
Uso: python3 logo_e_final.py <video_da_equipe.mp4> <fim.png 1080x1920> <saida.mp4>"""
import sys, subprocess, tempfile, os
from PIL import Image
VID, FIM, OUT = sys.argv[1:4]
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "marca", "logo-azul.png")
D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VID], capture_output=True, text=True).stdout)
DUR = 60.0; XS = 57.25; XF = 0.5          # a fala termina em ~57 s; o final entra depois
tmp = tempfile.mkdtemp(); lg = os.path.join(tmp, "logo.png")
# logo grande sobre um cartão branco arredondado com sombra leve: nítida e fácil de ler em qualquer fundo
from PIL import ImageDraw, ImageFilter
im = Image.open(M).convert("RGBA"); h = 176; im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
P = 24; X, Y = 48, 180; bw, bh = im.width + 2 * P, h + 2 * P
c = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((X, Y + 8, X + bw, Y + bh + 8), 30, fill=(0, 10, 40, 70))
c = Image.alpha_composite(c, sh.filter(ImageFilter.GaussianBlur(14)))
ImageDraw.Draw(c).rounded_rectangle((X, Y, X + bw, Y + bh), 30, fill=(255, 255, 255, 245))
c.alpha_composite(im, (X + P, Y + P)); c.save(lg)
fg = [f"[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration={DUR - D + 1:.3f}[v]",
      f"[1:v]format=rgba,fade=out:st={XS:.3f}:d={XF}:alpha=1[lg]", "[v][lg]overlay=shortest=0:eof_action=pass[vl]",
      f"[2:v]fps=30,format=yuv420p,setsar=1,trim=0:{DUR - XS + 0.1:.3f}[f]",
      f"[vl]format=yuv420p,trim=0:{DUR + 0.5:.3f}[vb]", f"[vb][f]xfade=transition=fade:duration={XF}:offset={XS:.3f},trim=0:{DUR}[vout]",
      f"[0:a]afade=t=out:st={D - 1.0:.3f}:d=1.0,apad,atrim=0:{DUR}[aout]"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VID, "-loop", "1", "-t", f"{DUR}", "-i", lg, "-loop", "1", "-t", f"{DUR - XS + 0.2:.3f}", "-i", FIM,
                "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
