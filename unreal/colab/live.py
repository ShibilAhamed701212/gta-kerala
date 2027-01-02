"""Shows the running game in a notebook on the same Colab machine, for one person, and sends that person's keys back.

The game (KGLiveView.cpp) sends raw pictures (NV12) to ffmpeg, which makes a video on the graphics card. The page plays it.
Nothing here is open to the internet: it only listens on this machine, and Colab shows it to the owner of the notebook.

Run it with "game.sh live", then run this in the notebook:
    from google.colab import output; output.serve_kernel_port_as_iframe(8000, height=760)
"""
import argparse
import asyncio
import os
import re
import signal
import time
import urllib.request
from pathlib import Path

from aiohttp import WSMsgType, web

KEY_LINE = re.compile(r"(keys|run|space|use|reset|look)( -?\d{1,4}(\.\d{1,4})?){0,2}")
MOST_WAITING = 12  # pictures. More than this means the line is too slow, so skip ahead


class Live:
    def __init__(self, options):
        self.options = options
        self.viewer = None  # the page that is open now
        self.queue = None
        self.header = None  # how to read the video, needed before the first picture
        self.game = None
        self.last_key = time.monotonic()
        self.skipped = self.sent = self.size = 0
        # From sharp to light, for slower and slower lines: width and height, pictures a second, rate
        self.levels = [(options.size, options.pictures, options.rate)] + [
            level for level in (("1280x720", 30, "5M"), ("960x540", 30, "2500k"), ("640x360", 24, "1M"))
            if int(level[0].split("x")[0]) < int(options.size.split("x")[0])]
        self.level = min(options.level, len(self.levels) - 1)
        self.maker = None
        self.changed = 0.0

    # Video: game -> ffmpeg -> page

    async def video(self):
        o = self.options
        while True:
            size, pictures, rate = self.levels[self.level]
            smaller = ["-vf", f"fps={pictures},scale={size.replace('x', ':')}"] if self.level else []
            maker = self.maker = await asyncio.create_subprocess_exec(
                "ffmpeg", "-hide_banner", "-loglevel", "warning", "-fflags", "nobuffer", "-f", "rawvideo", "-pix_fmt", "nv12",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-s", o.size, "-framerate", str(o.pictures), "-i", f"tcp://127.0.0.1:{o.game_port}?listen=1",
                *smaller,
                "-c:v", "h264_nvenc", "-preset", "p2", "-tune", "ull", "-zerolatency", "1", "-delay", "0", "-bf", "0",
                "-rc", "cbr", "-b:v", rate, "-bufsize", rate, "-g", str(pictures * 3 // 2), "-flush_packets", "1", "-f", "flv", "-",
                stdout=asyncio.subprocess.PIPE)
            try:
                await self.read_video(maker.stdout)
            except asyncio.IncompleteReadError:
                print("The video ended, starting it again", flush=True)
            finally:
                if maker.returncode is None:
                    maker.kill()
                await maker.wait()
            await asyncio.sleep(0.1)

    async def set_level(self, level):
        """Changes how sharp the picture is, by starting ffmpeg again. The game connects again by itself."""
        level = max(0, min(level, len(self.levels) - 1))
        if level == self.level or time.monotonic() - self.changed < 5:
            return
        self.level, self.changed = level, time.monotonic()
        print("Picture now", *self.levels[level], flush=True)
        if self.maker and self.maker.returncode is None:
            self.maker.kill()
        if self.viewer:
            await self.viewer.send_str(f"level {level} {self.levels[level][0]}")

    async def read_video(self, stream):
        """FLV is a short header, then one tag for each picture, so each one can go out the moment it is ready."""
        await stream.readexactly(13)
        while True:
            head = await stream.readexactly(11)
            body = await stream.readexactly(int.from_bytes(head[1:4], "big") + 4)
            if head[0] != 9 or body[0] & 15 != 7:
                continue
            data = body[5:-4]
            if body[1] == 0:
                self.header = b"\0" + data
                self.offer(self.header)
            elif body[1] == 1:
                self.offer((b"\1" if body[0] >> 4 == 1 else b"\2") + data)

    def offer(self, message):
        queue = self.queue
        if queue is None:
            return
        if queue.qsize() > MOST_WAITING * self.options.pictures // 30:
            while not queue.empty():
                queue.get_nowait()
                self.skipped += 1
            queue.needs_key = True
        if message[0] == 2 and queue.needs_key:
            return
        if message[0] == 1:
            queue.needs_key = False
        queue.put_nowait(message)

    # Keys: page -> game

    async def game_keys(self, reader, writer):
        self.game = writer
        print("The game is listening for keys", flush=True)
        await reader.read()
        if self.game is writer:
            self.game = None
        writer.close()

    def press(self, line):
        if self.game and not self.game.is_closing():
            self.game.write(line.encode() + b"\n")

    # The page

    async def page(self, request):
        return web.FileResponse(Path(__file__).with_name("live.html"), headers={"Cache-Control": "no-store"})

    async def socket(self, request):
        ws = web.WebSocketResponse(heartbeat=20, compress=False)
        await ws.prepare(request)
        if self.viewer is not None:
            await self.viewer.close(message=b"opened again")
        queue = asyncio.Queue()
        queue.needs_key = True
        self.viewer, self.queue = ws, queue
        self.last_key = time.monotonic()
        print("Somebody opened the page", flush=True)
        await ws.send_str(f"level {self.level} {self.levels[self.level][0]}")
        if self.header:
            await ws.send_bytes(self.header)
        sender = asyncio.create_task(self.send(ws, queue))
        try:
            async for message in ws:
                if message.type != WSMsgType.TEXT:
                    continue
                for line in message.data.split("\n"):
                    if line.startswith("ping "):
                        await ws.send_str(line[:40])
                    elif line == "slower":
                        await self.set_level(self.level + 1)
                    elif line == "quality":
                        self.changed = 0.0
                        await self.set_level((self.level + 1) % len(self.levels))
                    elif line == "finish":
                        print("Finished", flush=True)
                        asyncio.create_task(self.switch_off())
                    elif KEY_LINE.fullmatch(line):
                        self.last_key = time.monotonic()
                        self.press(line)
        finally:
            sender.cancel()
            if self.viewer is ws:
                self.viewer = self.queue = None
                self.press("release")
                print("The page closed", flush=True)
        return ws

    async def send(self, ws, queue):
        while True:
            message = await queue.get()
            await ws.send_bytes(message)
            self.sent += 1
            self.size += len(message)

    async def watch(self):
        """Reports how it runs, and switches the machine off when nobody has pressed a key for a while."""
        while True:
            await asyncio.sleep(10)
            if self.viewer:
                print(f"{self.sent / 10:.0f} pictures a second, {self.size * 8 / 1e7:.1f} Mbit/s, skipped {self.skipped}", flush=True)
            self.sent = self.size = self.skipped = 0
            if self.options.idle and time.monotonic() - self.last_key > self.options.idle * 60:
                print(f"No key for {self.options.idle} minutes", flush=True)
                await self.switch_off()
                return

    async def switch_off(self):
        """Gives the machine back to Colab, so that it stops costing units."""
        address = os.environ.get("TBE_RUNTIME_ADDR")
        if self.options.stay_on or not address:
            print("Would switch the machine off now", flush=True)
            return
        await asyncio.sleep(1)
        ask = urllib.request.Request(f"http://{address}/unassign", method="POST")
        await asyncio.to_thread(lambda: urllib.request.urlopen(ask, timeout=30).read())


async def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--game-port", type=int, default=9001, help="the number after -KGLive=")
    parser.add_argument("--size", default="1280x720")
    parser.add_argument("--pictures", type=int, default=30, help="a second, the same as -KGLivePictures=")
    parser.add_argument("--rate", default="6M")
    parser.add_argument("--level", type=int, default=0, help="start with a lighter picture: 1 is 1280x720, 2 is 960x540, 3 is 640x360")
    parser.add_argument("--idle", type=float, default=20, help="minutes without a key before the machine goes off, 0 for never")
    parser.add_argument("--stay-on", action="store_true", help="only say when the machine would go off, for tests")
    live = Live(parser.parse_args())
    app = web.Application()
    app.add_routes([web.get("/", live.page), web.get("/play", live.socket)])
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", live.options.port).start()
    keys = await asyncio.start_server(live.game_keys, "127.0.0.1", live.options.game_port + 1)
    asyncio.get_running_loop().add_signal_handler(signal.SIGTERM, lambda: os._exit(0))
    print("Ready", flush=True)
    async with keys:
        await asyncio.gather(live.video(), live.watch(), keys.serve_forever())


if __name__ == "__main__":
    asyncio.run(main())
