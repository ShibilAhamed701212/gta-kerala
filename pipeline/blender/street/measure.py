"""Back-project clicks on the shop pavement and street via the PR camera files."""

from survey import *
import sys

sources = Path(sys.argv[1])
front = json.load(open(Path(__file__).with_name("fronts.json")))
clicks = {
    "kannan-1": [("edge", 580, 628), ("stripe", 580, 834), ("stripe", 580, 878)],
    "maharaja-1": [
        ("kerb", 540, 581),
        ("kerb bottom", 540, 610),
        ("stripe", 840, 872),
        ("edge", 1050, 596),
    ],
    "setharam-1": [
        ("kerb", 750, 588),
        ("kerb bottom", 750, 618),
        ("edge", 750, 643),
        ("stripe", 680, 850),
    ],
    "mubarak-2": [("kerb", 615, 660), ("kerb bottom", 615, 690), ("edge", 615, 827)],
}
for photo, marks in clicks.items():
    site = "ckh-rukya" if "mubarak" in photo else photo.split("-")[0]
    q = json.load(open(sources / (site + ".json")))["photos"][photo]["camera"]
    l, r = en(front[site]["front"])
    u = (r - l) / np.linalg.norm(r - l)
    for label, x, y in marks:
        a, b = probe(q, x, y, 0 if label == "kerb" else -0.18)
        print(photo, label, x, y, project(l + a * u + b * np.array([-u[1], u[0]])))
