"""Keeps the prepared game in the notebook owner's Google Drive, so that the next machine doesn't have to make it again.

Run it in the notebook with "%run /content/dev/unreal/colab/save.py". Google first asks the owner to allow it. It writes
only to the folder "GTA Kerala Unreal" and lets go of the Drive when it is done.
"""
import hashlib
import shutil
from pathlib import Path

from google.colab import drive

PACKS = ["models.tar.zst", "built.tar.zst", "ddc.tar.zst"]  # made or brought in when the machine was set up
HERE, MOUNT = Path("/content"), Path("/content/drive")


def fingerprint(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def main():
    missing = [name for name in PACKS if not (HERE / name).is_file()]
    if missing:
        print("The game isn't ready to save yet. Missing:", *missing)
        return
    drive.mount(str(MOUNT))
    try:
        folder = MOUNT / "MyDrive" / "GTA Kerala Unreal"
        need, free = sum((HERE / name).stat().st_size for name in PACKS), shutil.disk_usage(MOUNT / "MyDrive").free
        if free < 1.1 * need:
            print(f"Your Drive has {free / 1e9:.1f} GB free and the game needs {need / 1e9:.1f} GB, so nothing was saved.")
            return
        folder.mkdir(exist_ok=True)
        for name in PACKS:
            print(f"Saving {name}, {(HERE / name).stat().st_size / 1e9:.1f} GB ...", flush=True)
            shutil.copyfile(HERE / name, folder / (name + ".part"))
            if fingerprint(HERE / name) != fingerprint(folder / (name + ".part")):
                print("It did not arrive whole. Please run this again.")
                return
            (folder / (name + ".part")).replace(folder / name)
        print("Sending the last of it to Drive ...", flush=True)
    finally:
        drive.flush_and_unmount()
    print('Saved in your Drive, in the folder "GTA Kerala Unreal".')


main()
