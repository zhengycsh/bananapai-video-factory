#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""minimal_15s_demo.py — 零第三方依赖 15 秒 9:16 竖屏最小可渲染样板工程（FFmpeg）

生成一段 15 秒 1080×1920（30fps）极简暖白排版演示片（3 幕文字动效 + 干净短促低音转场，
零连续正弦波嗡嗡底噪），用于 1 条命令验证从分镜到真 MP4 的端到端链路。

用法：
    python examples/minimal_15s_demo.py -o out/demo_15s.mp4
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEN_SFX = ROOT / "scripts" / "gen_transient_sfx.py"


def find_font() -> str:
    candidates = [
        r"C:\Windows\Fonts\HarmonyOS_Sans_SC_Bold.ttf",
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).is_file():
            return c
    return ""


def build_demo(out_mp4: Path, width: int = 1080, height: int = 1920, fps: int = 30) -> int:
    if not shutil.which("ffmpeg"):
        print("[ERROR] 未检测到 ffmpeg，请先安装 FFmpeg 并加入 PATH。", file=sys.stderr)
        return 1

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    font = find_font()
    font_opt = f":fontfile='{font.replace(chr(92), '/').replace(':', chr(92) + ':')}'" if font else ""

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        # Generate clean transient SFX (no continuous 50-120Hz hum!)
        sfx_dir = td_path / "sfx"
        subprocess.run([sys.executable, str(GEN_SFX), "--out-dir", str(sfx_dir)], check=True, stdout=subprocess.DEVNULL)
        wavs = sorted(sfx_dir.glob("*.wav"))
        preferred = [w for w in wavs if any(k in w.name.lower() for k in ("impact", "boom", "sub", "slam", "hit"))]
        hit = preferred[0] if preferred else (wavs[0] if wavs else Path())

        # 3 clean beats (0-5s, 5-10s, 10-15s) inside safe zone (top 152px / bottom 1515px)
        vf = (
            f"drawbox=x=84:y=320:w=912:h=8:color=#E5E0D6:t=fill,"
            f"drawbox=x=84:y=320:w='912*min(1,t/15)':h=8:color=#1E293B:t=fill,"
            f"drawbox=x=84:y=420:w=912:h=860:color=#FFFFFF:t=fill,"
            f"drawbox=x=84:y=420:w=912:h=860:color=#DDD5C7:t=2,"
            f"drawtext=text='01 / 03 · 钩子开场'{font_opt}:x=136:y=500:fontsize=34:fontcolor=#64748B:enable='between(t,0,5)',"
            f"drawtext=text='写得越长，AI 越爱糊弄'{font_opt}:x=136:y=620:fontsize=62:fontcolor=#1A1815:enable='between(t,0,5)',"
            f"drawtext=text='302.8 万围观的真相'{font_opt}:x=136:y=730:fontsize=46:fontcolor=#26426B:enable='between(t,0,5)',"
            f"drawtext=text='02 / 03 · 证据转折'{font_opt}:x=136:y=500:fontsize=34:fontcolor=#64748B:enable='between(t,5,10)',"
            f"drawtext=text='把 99% 废话全删光':expansion=none{font_opt}:x=136:y=620:fontsize=62:fontcolor=#1A1815:enable='between(t,5,10)',"
            f"drawtext=text='只留能验货的硬门槛'{font_opt}:x=136:y=730:fontsize=46:fontcolor=#26426B:enable='between(t,5,10)',"
            f"drawtext=text='03 / 03 · 行动收口'{font_opt}:x=136:y=500:fontsize=34:fontcolor=#64748B:enable='between(t,10,15)',"
            f"drawtext=text='今晚只删一条旧废话'{font_opt}:x=136:y=620:fontsize=62:fontcolor=#1A1815:enable='between(t,10,15)',"
            f"drawtext=text='bananapai-video-factory'{font_opt}:x=136:y=730:fontsize=40:fontcolor=#64748B:enable='between(t,10,15)',"
            f"drawtext=text='9\\:16 竖屏安全区演示 · 零嗡鸣底噪'{font_opt}:x=136:y=1180:fontsize=30:fontcolor=#8A8073"
        )

        cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=#FAF7F0:s={width}x{height}:d=15:r={fps}"]
        if hit and hit.is_file():
            cmd += [
                "-i", str(hit),
                "-filter_complex",
                f"[0:v]{vf}[v];[1:a]asplit=3[a1][a2][a3];"
                f"[a2]adelay=5000|5000[d2];[a3]adelay=10000|10000[d3];"
                f"[a1][d2][d3]amix=inputs=3:normalize=0,apad=whole_dur=15[a]",
                "-map", "[v]", "-map", "[a]",
            ]
        else:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-vf", vf, "-shortest"]

        cmd += [
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "22",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out_mp4),
        ]
        subprocess.run(cmd, check=True)
    print(f"[OK] Rendered 15s vertical demo: {out_mp4} ({out_mp4.stat().st_size // 1024} KB)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a minimal 15s 9:16 vertical demo MP4 via FFmpeg")
    ap.add_argument("-o", "--output", default="out/demo_15s.mp4", help="Output MP4 path")
    args = ap.parse_args()
    return build_demo(Path(args.output))


if __name__ == "__main__":
    raise SystemExit(main())
