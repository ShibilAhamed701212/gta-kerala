"""Runs here, not on Colab. Prints the download links of a container image's layers as JSON.

Epic's images need a GitHub sign-in. Only this step uses it: the links it prints are short-lived and carry
no token, so the Colab machine never sees one. Set GHCR_USER and GHCR_TOKEN, or leave both out for a public image.

    python3 image_links.py epicgames/unreal-engine dev-slim-5.9 > links.json
    python3 image_links.py epicgames/unreal-engine --tags 5.9
"""
import base64, json, os, sys, urllib.error, urllib.request

HOST = "https://ghcr.io"
TYPES = ", ".join(["application/vnd.oci.image.index.v1+json", "application/vnd.docker.distribution.manifest.list.v2+json",
                   "application/vnd.oci.image.manifest.v1+json", "application/vnd.docker.distribution.manifest.v2+json"])


class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # keep the link, do not follow it


def ask(path, token=None, **headers):
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.build_opener(Stay).open(urllib.request.Request(HOST + path, headers=headers), timeout=60)


def sign_in(name):
    headers = {}
    if os.environ.get("GHCR_TOKEN"):
        pair = f"{os.environ.get('GHCR_USER', 'x')}:{os.environ['GHCR_TOKEN']}"
        headers["Authorization"] = "Basic " + base64.b64encode(pair.encode()).decode()
    return json.load(ask(f"/token?service=ghcr.io&scope=repository:{name}:pull", **headers))["token"]


def tags(name, token):
    found, last = [], ""
    while True:
        page = json.load(ask(f"/v2/{name}/tags/list?n=1000&last={last}", token)).get("tags") or []
        found += page
        if len(page) < 1000:
            return found
        last = page[-1]


def links(name, tag, token):
    manifest = json.load(ask(f"/v2/{name}/manifests/{tag}", token, Accept=TYPES))
    if "manifests" in manifest:
        match = [m for m in manifest["manifests"] if m.get("platform", {}).get("os") == "linux"
                 and m["platform"].get("architecture") == "amd64"]
        manifest = json.load(ask(f"/v2/{name}/manifests/{match[0]['digest']}", token, Accept=TYPES))
    out = []
    for layer in manifest["layers"]:
        try:
            ask(f"/v2/{name}/blobs/{layer['digest']}", token)
            raise SystemExit("the registry sent the layer itself instead of a link")
        except urllib.error.HTTPError as reply:
            if reply.code not in (302, 307):
                raise
            out.append({"digest": layer["digest"], "size": layer["size"], "type": layer["mediaType"],
                        "url": reply.headers["Location"]})
    return out


if __name__ == "__main__":
    image = sys.argv[1]
    token = sign_in(image)
    if sys.argv[2] == "--tags":
        print("\n".join(t for t in tags(image, token) if (sys.argv[3] if len(sys.argv) > 3 else "") in t))
    else:
        print(json.dumps(links(image, sys.argv[2], token)))
