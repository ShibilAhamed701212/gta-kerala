# Checks this Colab machine for running a 3D game engine, and saves the answer.
import glob, json, os, platform, re, shutil, subprocess, sys, time
from datetime import datetime, timezone

OUT = globals().get("SAVE_DIR", "/content/drive/MyDrive/gta-kerala-colab")
os.makedirs(OUT, exist_ok=True)
R = {"when": datetime.now(timezone.utc).isoformat(timespec="seconds")}

def sh(cmd, timeout=600):
    """Run a shell command, return (exit code, output)."""
    try:
        p = subprocess.run(cmd, shell=True, text=True, errors="replace", timeout=timeout,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return p.returncode, p.stdout.strip()
    except subprocess.TimeoutExpired:
        return -1, f"timed out after {timeout}s"

def step(name, fn):
    print(f"... {name}", flush=True)
    t = time.time()
    try:
        R[name] = fn()
    except Exception as e:
        R[name] = {"error": f"{type(e).__name__}: {e}"}
    R[name + " seconds"] = round(time.time() - t, 1)
    print("   ", json.dumps(R[name])[:400], flush=True)

def machine():
    mem = int(re.search(r"MemTotal:\s+(\d+)", open("/proc/meminfo").read()).group(1))
    d = shutil.disk_usage("/content" if os.path.isdir("/content") else "/")
    return {"os": platform.platform(), "release": sh("grep PRETTY /etc/os-release")[1],
            "cpus": os.cpu_count(), "ram_gb": round(mem / 2**20, 1),
            "disk_free_gb": round(d.free / 1e9, 1), "disk_total_gb": round(d.total / 1e9, 1)}

def gpu():
    c, o = sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader")
    return {"ok": c == 0, "gpu": o}

def packages():
    c, o = sh("apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "
              "vulkan-tools libvulkan1 libgl1 libegl1 libxext6 libx11-6")
    c2, o2 = sh(f"{sys.executable} -m pip install -q wgpu==0.32.0 pillow numpy")
    return {"apt_exit": c, "apt_tail": o[-300:], "pip_exit": c2, "pip_tail": o2[-300:]}

def driver_files():
    """Graphics needs more driver files than AI work does. See which are here."""
    found = {}
    for lib in ["libGLX_nvidia.so.0", "libEGL_nvidia.so.0", "libnvidia-glvkspirv.so",
                "libnvidia-glcore.so", "libnvidia-rtcore.so", "libnvidia-eglcore.so"]:
        hits = []
        for d in ["/usr/lib64-nvidia", "/usr/lib/x86_64-linux-gnu", "/usr/lib/nvidia", "/usr/local/nvidia/lib64"]:
            hits += glob.glob(f"{d}/{lib}*")
        found[lib] = hits[:2]
    icds = glob.glob("/usr/share/vulkan/icd.d/*nvidia*") + glob.glob("/etc/vulkan/icd.d/*nvidia*")
    made = None
    if not icds:
        # The driver is present but Vulkan has not been told about it, so add the pointer file.
        for lib in ("libGLX_nvidia.so.0", "libEGL_nvidia.so.0"):
            if found[lib]:
                os.makedirs("/etc/vulkan/icd.d", exist_ok=True)
                made = "/etc/vulkan/icd.d/nvidia_icd.json"
                json.dump({"file_format_version": "1.0.0",
                           "ICD": {"library_path": found[lib][0], "api_version": "1.3.0"}}, open(made, "w"))
                break
    return {"files": found, "pointer_already_there": icds, "pointer_added": made}

WANTED = ["VK_KHR_ray_tracing_pipeline", "VK_KHR_acceleration_structure", "VK_EXT_mesh_shader",
          "VK_EXT_shader_image_atomic_int64", "VK_KHR_dynamic_rendering", "VK_EXT_descriptor_indexing"]

def vulkan():
    c, o = sh("vulkaninfo --summary", 120)
    names = re.findall(r"deviceName\s*=\s*(.+)", o)
    full = sh("vulkaninfo", 120)[1]
    return {"exit": c, "devices": names, "versions": re.findall(r"apiVersion\s*=\s*(.+)", o),
            "nvidia": any("nvidia" in n.lower() for n in names),
            "features": {w: (w in full) for w in WANTED}, "tail": "" if names else o[-800:]}

def non_root():
    """Unreal's editor will not start as the root user, so check a normal user sees the card too."""
    sh("id kerala || useradd -m kerala")
    c, o = sh("su kerala -c 'vulkaninfo --summary'", 120)
    return {"exit": c, "devices": re.findall(r"deviceName\s*=\s*(.+)", o), "nodes": sh("ls -l /dev/nvidia* /dev/dri")[1][-600:]}

RENDER = r'''
import json, sys, time
import numpy as np, wgpu
from PIL import Image
ads = wgpu.gpu.enumerate_adapters_sync()
ads = [a for a in ads if a.info["backend_type"] == "Vulkan"]
ads.sort(key=lambda a: "nvidia" not in a.info["device"].lower())
a = ads[0]; dev = a.request_device_sync(); W, H = 1920, 1080
code = """
struct V { @builtin(position) p: vec4f, @location(0) uv: vec2f };
@vertex fn vs(@builtin(vertex_index) i: u32) -> V {
  var q = array<vec2f,3>(vec2f(-1,-1), vec2f(3,-1), vec2f(-1,3));
  var o: V; o.p = vec4f(q[i],0,1); o.uv = q[i]; return o; }
fn h(p: vec2f) -> f32 { return sin(p.x*1.3)*cos(p.y*1.1)*0.6 + sin(p.x*3.1+p.y*2.3)*0.15; }
@fragment fn fs(v: V) -> @location(0) vec4f {
  let d = normalize(vec3f(v.uv.x*1.78, v.uv.y-0.25, 1.5)); var t = 0.1; let o = vec3f(0,2,0);
  for (var i=0;i<400;i++) { let p=o+d*t; let g=p.y-h(p.xz);
    if (g<0.002*t) { let n=normalize(vec3f(h(p.xz-vec2f(.01,0))-h(p.xz+vec2f(.01,0)),.02,h(p.xz-vec2f(0,.01))-h(p.xz+vec2f(0,.01))));
      let l=max(dot(n,normalize(vec3f(.5,.7,-.3))),0.); return vec4f(mix(vec3f(.12,.4,.1)*(l+.25),vec3f(.6,.75,.9),1-exp(-t*.04)),1); }
    t+=g*.4; if (t>80) {break;} }
  return vec4f(mix(vec3f(.75,.85,.95),vec3f(.25,.5,.85),clamp(d.y*2,0,1)),1); }
"""
m = dev.create_shader_module(code=code)
tex = dev.create_texture(size=(W,H,1), format="rgba8unorm", usage=wgpu.TextureUsage.RENDER_ATTACHMENT|wgpu.TextureUsage.COPY_SRC)
pipe = dev.create_render_pipeline(layout="auto", vertex={"module":m,"entry_point":"vs"}, primitive={"topology":"triangle-list"},
  fragment={"module":m,"entry_point":"fs","targets":[{"format":"rgba8unorm"}]})
def frame():
    e = dev.create_command_encoder()
    r = e.begin_render_pass(color_attachments=[{"view":tex.create_view(),"load_op":"clear","store_op":"store","clear_value":(0,0,0,1)}])
    r.set_pipeline(pipe); r.draw(3); r.end(); dev.queue.submit([e.finish()])
def read():
    return dev.queue.read_texture({"texture":tex},{"bytes_per_row":W*4,"rows_per_image":H},(W,H,1))
frame(); img = np.frombuffer(read(), np.uint8).reshape(H,W,4)
Image.fromarray(img).convert("RGB").save(sys.argv[1], quality=90)
n = int(sys.argv[2]); t = time.time()
for _ in range(n): frame()
read(); s = time.time()-t
print("RESULT"+json.dumps({"device":a.info["device"],"frames_per_second":round(n/s,1),"size":[W,H],"different_colours":int(len(np.unique(img[::8,::8].reshape(-1,4),axis=0)))}))
'''

def render():
    open("/tmp/kerala_render.py", "w").write(RENDER)
    c, o = sh(f"{sys.executable} /tmp/kerala_render.py '{OUT}/render-test.jpg' {globals().get('FRAMES', 300)}", 300)
    m = re.search(r"RESULT(\{.*\})", o)
    return json.loads(m.group(1)) if m else {"error": o[-800:], "exit": c}

def game_files():
    """The repository is public, so no sign-in is needed to fetch it."""
    shutil.rmtree("/tmp/gta-kerala", ignore_errors=True)
    c, o = sh("git clone -q --depth 1 -b claude/project-thread-ffi8c6 "
              "https://github.com/ShibilAhamed701212/gta-kerala /tmp/gta-kerala", 900)
    g = "/tmp/gta-kerala/unreal/KeralaGame"
    return {"exit": c, "project_file": os.path.exists(g + "/KeralaGame.uproject"),
            "models": len(glob.glob(g + "/Models/**/*.glb", recursive=True)),
            "size_mb": int(sh(f"du -sm {g}")[1].split()[0]) if c == 0 else None, "message": o[-300:]}

def saving():
    """Each run adds a line, so a second run on a new machine proves that work is kept."""
    log = f"{OUT}/runs.txt"
    before = open(log).read().splitlines() if os.path.exists(log) else []
    with open(log, "a") as f:
        f.write(f"{R['when']} {platform.node()}\n")
    blob = os.urandom(2**20) * 200
    t = time.time()
    with open(f"{OUT}/speed.bin", "wb") as f:
        f.write(blob); f.flush(); os.fsync(f.fileno())
    s = time.time() - t
    os.remove(f"{OUT}/speed.bin")
    d = shutil.disk_usage(OUT)
    return {"earlier_runs_found": len(before), "write_mb_per_s": round(200 / s, 1),
            "save_space_free_gb": round(d.free / 1e9, 1), "save_space_total_gb": round(d.total / 1e9, 1)}

# The game download and the tool installs do not depend on each other, so run them together.
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor() as pool:
    download = pool.submit(step, "game_files", game_files)
    for n, f in [("machine", machine), ("gpu", gpu), ("packages", packages), ("driver_files", driver_files),
                 ("vulkan", vulkan), ("non_root", non_root), ("render", render)]:
        step(n, f)
    download.result()
step("saving", saving)

with open(f"{OUT}/report.json", "w") as f:
    json.dump(R, f, indent=1)
good = R["vulkan"].get("nvidia") and "nvidia" in str(R["render"].get("device", "")).lower()
print("\nFINISHED. 3D graphics on the NVIDIA card:", "WORKING" if good else "NOT WORKING YET")
print("Saved in Google Drive, folder gta-kerala-colab. You can go back to Claude now.")
