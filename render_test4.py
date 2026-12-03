import os, re, sys, shutil, subprocess, uuid
sys.path.insert(0, os.getcwd())
cfg = open("config.example.toml").read()
cfg = re.sub(r'(?m)^llm_provider\s*=.*$', 'llm_provider = "gemini"', cfg)
cfg = re.sub(r'(?m)^gemini_api_key\s*=.*$', 'gemini_api_key = "%s"' % os.environ["GEMINI_API_KEY"], cfg)
cfg = re.sub(r'(?m)^gemini_model_name\s*=.*$', 'gemini_model_name = "gemini-3.5-flash-lite"', cfg)
open("config.toml", "w").write(cfg)
os.makedirs("storage/local_videos", exist_ok=True)
for i, col in enumerate(["0x1b5e20", "0x0d47a1", "0x4e342e"]):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=%s:s=1080x1920:d=8:r=30" % col, "-pix_fmt", "yuv420p", "storage/local_videos/m%d.mp4" % i], check=True)
from app.models.schema import VideoParams, MaterialInfo
from app.services import task as tm
mats = []
for i in range(3):
    m = MaterialInfo(); m.provider = "local"; m.url = os.path.abspath("storage/local_videos/m%d.mp4" % i); mats.append(m)
p = VideoParams(video_subject="Three tips for building a safe Minecraft base", video_source="local", video_materials=mats, voice_name="en-US-GuyNeural-Male", video_aspect="9:16", video_count=1, subtitle_enabled=True, paragraph_number=1)
tid = str(uuid.uuid4())
res = tm.start(task_id=tid, params=p)
print("RESULT", res)
vids = (res or {}).get("videos") or []
if vids:
    os.makedirs("out", exist_ok=True)
    shutil.copy(vids[0], "out/test_render.mp4")
    print("RENDER_OK", os.path.getsize("out/test_render.mp4"))
else:
    print("RENDER_FAILED")
    sys.exit(1)
