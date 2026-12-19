"""Eye-catching thumbnail: hero close-up + huge punchy text (Hindi or English)."""
import os
import subprocess


def make_thumbnail(frame_png, text, series, out_jpg):
    fontsdir = os.path.join(os.path.dirname(__file__), "..", "fonts")
    ass = out_jpg + ".ass"
    text = text.replace("{", "(").replace("}", ")").strip()
    size = 150 if len(text) <= 12 else 118 if len(text) <= 18 else 92
    with open(ass, "w", encoding="utf-8") as f:
        f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,Poppins,{size},&H0000E6FF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,0,4,1,11,7,9,40,40,48,1
Style: Badge,Poppins,40,&H00FFFFFF,&H00FFFFFF,&H000000C8,&H00000000,-1,0,0,0,100,100,0,0,3,12,0,7,36,36,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:05.00,Hook,,0,0,0,,{{\\q1}}{text}
Dialogue: 0,0:00:00.00,0:00:05.00,Badge,,0,0,0,,{series}
""")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", frame_png,
                    "-vf", f"eq=saturation=1.25:contrast=1.06,ass={ass}:fontsdir={fontsdir}",
                    "-frames:v", "1", "-q:v", "2", out_jpg], check=True)
    os.remove(ass)
    return out_jpg
