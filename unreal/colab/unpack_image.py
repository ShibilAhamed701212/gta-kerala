"""Runs on the Colab machine, which has no Docker. Unpacks one folder of a container image.

    python3 unpack_image.py links.json home/ue4/UnrealEngine /content/ue
"""
import hashlib, json, shutil, subprocess, sys, tarfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

BIGGEST = 20 * 2**30  # one 5.8.1 image held a file that grows to 1 TB when unpacked


PIECE = 256 * 2**20
LINES = ThreadPoolExecutor(32)


def fetch_piece(url, path, start, end):
    for attempt in range(5):
        try:
            at = start
            request = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
            with urllib.request.urlopen(request, timeout=60) as reply, open(path, "r+b") as f:
                if reply.status != 206 and start:
                    raise RuntimeError("the server does not send pieces")
                f.seek(start)
                while block := reply.read(2**20):
                    f.write(block)
                    at += len(block)
            if at == end + 1:
                return
        except OSError as error:
            print("trying a piece again:", type(error).__name__, getattr(error, "code", ""), flush=True)
        time.sleep(2 ** attempt)
    raise RuntimeError("a piece would not download. The links may have run out, make new ones")


def fetch(layer, folder):
    """Downloads a layer and checks it is the one the image names."""
    path = folder / layer["digest"].split(":")[1]
    if not (path.exists() and path.stat().st_size == layer["size"]):
        # One connection is slow, so big layers come in pieces over several.
        pieces = [(start, min(start + PIECE, layer["size"]) - 1) for start in range(0, layer["size"], PIECE)]
        with open(path, "wb") as f:
            f.truncate(layer["size"])
        list(LINES.map(lambda piece: fetch_piece(layer["url"], path, *piece), pieces))
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(2**24):
            digest.update(block)
    if "sha256:" + digest.hexdigest() != layer["digest"]:
        path.unlink()
        raise RuntimeError("a layer arrived damaged, run this again")
    return path


def inside(name, want):
    """The path below the wanted folder, or None."""
    parts = PurePosixPath(name.lstrip("/")).parts
    parts = tuple(p for p in parts if p != ".")
    if ".." in parts or parts[:len(want)] != want:
        return None
    return parts[len(want):]


def remove(path):
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def unpack(path, want, out, skipped):
    tool = "zstd" if open(path, "rb").read(4) == b"\x28\xb5\x2f\xfd" else "pigz" if shutil.which("pigz") else "gzip"
    with subprocess.Popen([tool, "-dc", str(path)], stdout=subprocess.PIPE) as source:
        with tarfile.open(fileobj=source.stdout, mode="r|") as tar:
            for item in tar:
                rest = inside(item.name, want)
                if not rest:
                    continue
                target = out.joinpath(*rest)
                if target.name == ".wh..wh..opq":      # the folder starts again from empty
                    for old in list(target.parent.iterdir()) if target.parent.is_dir() else []:
                        remove(old)
                    continue
                if target.name.startswith(".wh."):     # a later layer deleted this file
                    remove(target.parent / target.name[4:])
                    continue
                if item.size > BIGGEST:
                    skipped.append([item.name, item.size])
                    continue
                if item.islnk():
                    link = inside(item.linkname, want)
                    if not link:
                        skipped.append([item.name, "links outside the folder"])
                        continue
                    item.linkname = "/".join(link)
                item.name = "/".join(rest)
                if not item.isdir():
                    remove(target)
                tar.extract(item, out, filter="tar")
        source.stdout.read()
    if source.returncode:
        raise RuntimeError(f"{tool} stopped with {source.returncode}")


def main():
    layers, want, out = json.load(open(sys.argv[1])), PurePosixPath(sys.argv[2].strip("/")).parts, Path(sys.argv[3])
    store = out.parent / (out.name + "-layers")
    out.mkdir(parents=True, exist_ok=True)
    store.mkdir(exist_ok=True)
    start, skipped = time.time(), []
    with ThreadPoolExecutor(8) as pool:  # all at once, because the links run out after some minutes
        jobs = [pool.submit(fetch, layer, store) for layer in layers]
        for n, job in enumerate(jobs, 1):
            path = job.result()
            unpack(path, want, out, skipped)
            path.unlink()
            print(f"layer {n} of {len(layers)}, {time.time() - start:.0f} s, "
                  f"{shutil.disk_usage(out).free / 1e9:.0f} GB free", flush=True)
    store.rmdir()
    print("Left out:", skipped or "nothing")


if __name__ == "__main__":
    main()
