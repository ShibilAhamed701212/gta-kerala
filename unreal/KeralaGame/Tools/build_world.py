"""Turn the world design files into the files the game loads.

    python3 build_world.py /path/to/world-design

Reads world.json, highways.csv, the heightmap, layers/, areas/, nature.json and the list of models.
Then makes the changes in world-changes.json, and takes the sizes of the shops and forts from Models/Buildings.
Writes Content/KeralaData/kerala.json, the layout with every building at its real height, and Content/KeralaData/world/:
    ground.png   height of the ground every 2 m, 16 bit: metres = (value - 32768) / 64
    kind.png     what the ground is made of, see KINDS. 32 more means no plants there. 255 is a hole, for the tunnel
    water.png    height of the water surface, same numbers as ground.png. 0 means no water near
    roads.json   centre lines every few metres, with bridges and the tunnel marked
    nature.json  which plants grow on which ground
It takes about a minute. Needs numpy, scipy and Pillow. Unreal does not run this: the results are kept in the repository.
"""
import csv
import json
import math
import random
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, spatial

from check_layout import corners, overlap, place
from prepare_models import join, read_glb, walk
from prepare_vehicles import prepare as prepare_vehicles

Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent.parent / "Content" / "KeralaData" / "world"
KINDS = ["sea", "beach", "coconut", "town", "rubber", "paddy", "inland_water", "tea", "forest", "homestead", "verge"]
VERGE, HOLE = 10, 255
BARE = 32           # added to a kind where no plant may stand
CELL = 2.0          # metres between two heights
STEP = 5.0          # metres between two road points
UNDER = 0.12        # the ground stays this far under a road
TUNNEL_HIGH = 6.5
STEEPEST = 0.14     # of a street, as rise over length
STEEPEST_LANE = 0.2
# These keep the height the design gave them, because they stand in or hang over water.
AFLOAT = ("vallam_blue", "vallam_red", "trawler", "houseboat", "jetty", "rock")
# What stands in for a plant until its model is imported.
SHAPES = {"coconut_a": "palm", "coconut_b": "palm", "coconut_c": "palm", "areca": "palm", "banana": "bush", "bush": "bush",
          "paddy_tuft": "tuft", "tea_row": "tuft", "grass_green": "tuft", "grass_dry": "tuft", "mango": "round", "jungle": "round", "rubber": "tall"}


def smooth_line(points):
    """A curve through all the points (Catmull-Rom), with a point about every STEP metres."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        count = max(1, int(round(np.hypot(*(c - b)[:2]) / STEP)))
        for t in np.arange(count) / count:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])


def straight_line(points):
    """Straight between the points with only the corners rounded, because the buildings stand along straight streets."""
    p = np.array(points, float)
    far = along(p)
    steps = np.linspace(0, far[-1], max(2, int(round(far[-1] / STEP)) + 1))
    line = np.stack([np.interp(steps, far, p[:, k]) for k in range(3)], 1)
    if len(line) > 4:
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    return line


def along(points):
    return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points[:, :2], axis=0).T))])


class World:
    def __init__(self, source):
        self.design = json.loads((source / "world.json").read_text(encoding="utf-8"))
        height = np.array(Image.open(next(source.glob("heightmap_*.png")))).astype(np.float32)
        self.ground = (height - 32768) / 64
        self.first_ground = self.ground.copy()
        self.areas = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((source / "areas").glob("*.json"))]
        self.nature = json.loads((source / "nature.json").read_text(encoding="utf-8"))
        self.models = json.loads((source / "models" / "index.json").read_text(encoding="utf-8"))["models"]
        self.no_trees = np.array(Image.open(source / self.nature["keep_clear"].split(":")[0]).convert("L")) > 127
        layers = [np.array(Image.open(p)) for p in sorted((source / "layers").glob("*.png"))]
        self.kind = np.argmax(np.stack(layers), axis=0).astype(np.uint8)
        with open(source / "highways.csv", encoding="utf-8") as file:
            self.rows = list(csv.DictReader(file))
        self.roads = []
        self.ours = json.loads((Path(__file__).resolve().parent.parent / "Models" / "index.json").read_text(encoding="utf-8"))["models"]
        self.poles = []
        self.changes = json.loads(Path(__file__).with_name("world-changes.json").read_text(encoding="utf-8"))

    def height_at(self, x, y):
        return ndimage.map_coordinates(self.ground, [np.asarray(y) / CELL, np.asarray(x) / CELL], order=1, mode="nearest")

    def read_roads(self):
        for name, road in self.design["highways"].items():
            points = [[float(r[k]) for k in ("x_m", "y_m", "z_m")] for r in self.rows if r["road"] == name]
            line = smooth_line(points)
            # Distances in the design are along the 20 m points, so scale them to the smoothed line.
            far = along(line)
            scale = far[-1] / along(np.array(points))[-1]
            parts = [("bridge", a, b) for a, b in road["bridges_m"]]
            if road["tunnel_m"]:
                parts.append(("tunnel", *road["tunnel_m"]))
            spans = [[kind, int(np.searchsorted(far, a * scale)), int(np.searchsorted(far, b * scale))] for kind, a, b in parts]
            # A tunnel is only where the hill is high enough to cover it. The rest of that stretch is open road.
            cover = self.height_at(line[:, 0], line[:, 1]) - line[:, 2]
            for span in spans:
                if span[0] == "tunnel":
                    deep = np.flatnonzero(cover[span[1]:span[2] + 1] > 8.5)
                    span[1:] = [int(span[1] + deep[0]), int(span[1] + deep[-1])]
            self.roads.append({"id": name, "name": road["name"], "width": road["width_m"], "line": line, "spans": spans})
        # The highways stop a few metres short of the streets they lead to. Close those gaps.
        corners = np.array([p for street in self.design["streets"] for p in street["points"]], float)
        for road in self.roads:
            line = road["line"]
            for end in (0, -1):
                gap = np.hypot(*(corners - line[end, :2]).T)
                if 0.5 < gap.min() < 15:
                    point = np.array([[*corners[gap.argmin()], line[end, 2]]])
                    if end == 0:
                        line = np.vstack([point, line])
                        road["spans"] = [[kind, a + 1, b + 1] for kind, a, b in road["spans"]]
                    else:
                        line = np.vstack([line, point])
            road["line"] = line
        streets = [{**street, "id": f'{street["place"]}-{street["name"]}', "steepest": STEEPEST} for street in self.design["streets"]]
        streets += [{"id": lane["id"], "name": lane["name"], "width_m": lane["width"], "steepest": STEEPEST_LANE,
                     "points": [p["at"][:2] for p in lane["points"]]}
                    for area in self.areas for lane in area["roads"] if lane["kind"] == "lane"]
        for street in streets:
            steepest = street["steepest"]
            line = straight_line([[x, y, 0] for x, y in street["points"]])
            heights = self.height_at(line[:, 0], line[:, 1])
            # Where a street would be too steep to drive, cut half of it into the hill and bank up the other half.
            far = along(line)
            slope = steepest * np.abs(far[:, None] - far[None, :])
            heights = ((heights[None, :] + slope).min(axis=1) + (heights[None, :] - slope).max(axis=1)) / 2
            heights = ndimage.gaussian_filter1d(heights, 4, mode="nearest")
            # A highway that ends at the street comes up or down to it.
            for other in self.roads:
                if other["id"] in self.design["highways"]:
                    for end in (0, -1):
                        gap = np.hypot(*(line[:, :2] - other["line"][end, :2]).T)
                        if gap.min() < 3:
                            way = along(other["line"])
                            room = steepest * np.abs(way - way[end])
                            z = heights[gap.argmin()]
                            other["line"][:, 2] = np.clip(other["line"][:, 2], z - room, z + room)
            # Where it meets a road made before it, it takes that road's height and climbs away from there.
            for other in self.roads:
                low, high = line[:, :2].min(0) - 3, line[:, :2].max(0) + 3
                if (other["line"][:, :2].max(0) < low).any() or (other["line"][:, :2].min(0) > high).any():
                    continue
                gap = np.hypot(line[:, None, 0] - other["line"][None, :, 0], line[:, None, 1] - other["line"][None, :, 1])
                for i in np.flatnonzero(gap.min(axis=1) < other["width"] / 2 + 2):
                    z = other["line"][gap[i].argmin(), 2]
                    heights = np.clip(heights, z - steepest * np.abs(far - far[i]), z + steepest * np.abs(far - far[i]))
            line[:, 2] = heights
            self.roads.append({"id": street["id"].lower().replace(" ", "-"), "name": street["name"],
                               "width": street["width_m"], "line": line, "spans": []})

    def shape_ground_to_roads(self):
        """Press the ground to just under each road and blend it back into the hill at the sides."""
        h, w = self.ground.shape
        nearest = np.full((h, w), 1e9, np.float32)      # metres outside the edge of the nearest road
        level = np.zeros((h, w), np.float32)
        blend = np.full((h, w), 7.0, np.float32)        # how wide the slope beside the road is
        for road in self.roads:
            line, far = road["line"], along(road["line"])
            fine = np.arange(0, far[-1], 1.0)
            points = np.stack([np.interp(fine, far, line[:, k]) for k in range(3)], 1)
            index = np.interp(fine, far, np.arange(len(line)))
            free = np.zeros(len(fine), bool)
            for _, a, b in road["spans"]:
                free |= (index > a) & (index < b)
            half = road["width"] / 2
            depth = np.abs(self.height_at(points[:, 0], points[:, 1]) - points[:, 2])
            # Evened out along the road, so a cutting has smooth sides.
            sides = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(np.maximum(7.0, 1.5 * depth), 25), 10)
            for (x, y, z), side in zip(points[~free], sides[~free]):
                reach = int(np.ceil((half + side) / CELL)) + 1
                i, j = int(round(x / CELL)), int(round(y / CELL))
                box = np.s_[max(0, j - reach):min(h, j + reach + 1), max(0, i - reach):min(w, i + reach + 1)]
                yy, xx = np.mgrid[box]
                out = np.hypot(xx * CELL - x, yy * CELL - y) - half
                # Where two roads cross, the ground stays under the lower one.
                closer = (out < nearest[box]) & ((nearest[box] > 1) | (z < level[box]))
                closer |= (out < 1) & (nearest[box] < 1) & (z < level[box])
                nearest[box][closer] = out[closer]
                level[box][closer] = z
                blend[box][closer] = side
        # Flat a little past the edge, because the ground between two heights 2 m apart is a straight slope.
        t = np.clip((nearest - 2.0) / (blend - 2.0), 0, 1)
        t = t * t * (3 - 2 * t)
        self.ground = np.where(nearest < blend, (level - UNDER) * (1 - t) + self.ground * t, self.ground)
        # Where two steep roads meet, a corner of the ground can still reach a road's surface. Lower just those corners.
        for _ in range(4):
            for road in self.roads:
                line = road["line"]
                free = np.zeros(len(line) - 1, bool)
                for _, a, b in road["spans"]:
                    free[max(a - 1, 0):b + 1] = True
                step = np.diff(line, axis=0)[~free]
                side = np.stack([-step[:, 1], step[:, 0]], 1) / np.hypot(step[:, 0], step[:, 1])[:, None] * road["width"] / 2
                for t in np.linspace(0, 1, 11):
                    for u in np.linspace(-1, 1, 9):
                        at = line[:-1][~free] + step * t
                        x, y = (at[:, :2] + side * u).T
                        i, j = (x / CELL).astype(int), (y / CELL).astype(int)
                        a, b = x / CELL - i, y / CELL - j
                        g = self.ground
                        high = np.where(a > b, g[j, i] + (g[j, i + 1] - g[j, i]) * a + (g[j + 1, i + 1] - g[j, i + 1]) * b,
                                        g[j, i] + (g[j + 1, i] - g[j, i]) * b + (g[j + 1, i + 1] - g[j + 1, i]) * a) - at[:, 2] + 0.04
                        for k in np.flatnonzero(high > 0):
                            g[j[k]:j[k] + 2, i[k]:i[k] + 2] -= high[k]
        self.kind[(nearest < 2.5) & (self.kind != 0) & (self.kind != 6)] = VERGE

    def level_forts(self):
        """Flat ground with a bank around it for each fort, lower where the fort has a ditch, and no plants on it."""
        for fort in self.changes["forts"]:
            (x, y, level), f = fort["at"], math.radians(fort["faces"])
            left, back, right, front = fort["ground"]
            reach = int((max(-left, -back, right, front) * 1.5 + fort["slope"]) / CELL)
            i, j = int(x / CELL), int(y / CELL)
            box = np.s_[j - reach:j + reach + 1, i - reach:i + reach + 1]
            yy, xx = np.mgrid[box] * CELL - np.array([y, x])[:, None, None]
            aside, ahead = -math.cos(f) * xx - math.sin(f) * yy, math.sin(f) * xx - math.cos(f) * yy

            def outside(x0, z0, x1, z1):
                return np.hypot(np.maximum(0, np.maximum(x0 - aside, aside - x1)), np.maximum(0, np.maximum(z0 - ahead, ahead - z1)))

            away = outside(left, back, right, front)
            t = np.clip(away / fort["slope"], 0, 1)
            t = t * t * (3 - 2 * t)
            # A little under the floor that some pieces bring along.
            ground = (level - UNDER) * (1 - t) + self.ground[box] * t
            for *dip, depth in fort["dips"]:
                ground -= np.where(outside(*dip) == 0, depth, 0)
            self.ground[box] = ground
            self.no_trees[box] |= away < 3

    def open_tunnels(self):
        h, w = self.ground.shape
        for road in self.roads:
            for kind, a, b in road["spans"]:
                if kind != "tunnel":
                    continue
                line = road["line"]
                half = road["width"] / 2 + 2.0
                # Clear the ground in front of each mouth and 2.5 m into it. The stone front stands over the edge.
                for mouth, inner in ((line[a], line[a + 1]), (line[b], line[b - 1])):
                    way = (inner[:2] - mouth[:2]) / np.hypot(*(inner[:2] - mouth[:2]))
                    i, j = int(mouth[0] / CELL), int(mouth[1] / CELL)
                    box = np.s_[j - 14:j + 15, i - 14:i + 15]
                    yy, xx = np.mgrid[box]
                    ahead = (xx * CELL - mouth[0]) * way[0] + (yy * CELL - mouth[1]) * way[1]
                    aside = np.abs((xx * CELL - mouth[0]) * way[1] - (yy * CELL - mouth[1]) * way[0])
                    low = mouth[2] - np.maximum(0, -ahead) * 0.12 - 0.15
                    clear = (ahead > -18) & (ahead < 2.5) & (aside < half + 2)
                    self.ground[box][clear] = np.minimum(self.ground[box], low)[clear]
                for (x, y, z), (x1, y1, _) in zip(line[a:b], line[a + 1:b + 1]):
                    reach = int(np.ceil((half + STEP) / CELL)) + 1
                    i, j = int(x / CELL), int(y / CELL)
                    length = np.hypot(x1 - x, y1 - y)
                    dx, dy = (x1 - x) / length, (y1 - y) / length
                    for jj in range(max(0, j - reach), min(h - 1, j + reach)):
                        for ii in range(max(0, i - reach), min(w - 1, i + reach)):
                            px, py = (ii + 0.5) * CELL - x, (jj + 0.5) * CELL - y
                            if not (-1 <= px * dx + py * dy <= STEP + 1 and abs(px * dy - py * dx) < half):
                                continue
                            corners = self.ground[jj:jj + 2, ii:ii + 2]
                            if corners.max() > z + 0.1 and corners.min() < z + TUNNEL_HIGH:
                                self.kind[jj, ii] = HOLE

    def add_water(self):
        h, w = self.ground.shape
        water = np.full((h, w), -1000.0, np.float32)
        levels = self.design["water_levels"]

        # Rivers: the level of the nearest point of the middle line.
        nearest = np.full((h, w), 1e9, np.float32)
        level = np.zeros((h, w), np.float32)
        for river in self.design["rivers"].values():
            line = np.array(river, float)
            far = along(line)
            fine = np.arange(0, far[-1], 2.0)
            for x, y, z, wide in np.stack([np.interp(fine, far, line[:, k]) for k in range(4)], 1):
                reach = int(np.ceil((wide / 2 + 6) / CELL)) + 1
                i, j = int(round(x / CELL)), int(round(y / CELL))
                box = np.s_[max(0, j - reach):min(h, j + reach + 1), max(0, i - reach):min(w, i + reach + 1)]
                yy, xx = np.mgrid[box]
                out = np.hypot(xx * CELL - x, yy * CELL - y) - wide / 2
                closer = (out < nearest[box]) & (out < 6)
                nearest[box][closer] = out[closer]
                level[box][closer] = z
        river = (nearest < 6) & (self.ground < level)
        water[river] = level[river]

        def flood(where, seeds):
            """The parts of an area that are joined to one of the seeds, given as x, y in metres."""
            pools, _ = ndimage.label(where)
            found = {pools[int(y / CELL), int(x / CELL)] for x, y in seeds} - {0}
            return np.isin(pools, list(found))

        # The lake stays near where water was painted, because low fields touch it, and stops where its river runs downhill.
        painted = ndimage.binary_dilation(self.kind == 6, iterations=8)
        mouths = [p[:2] for line in self.design["rivers"].values() for p in (line[0], line[-1]) if abs(p[2] - levels["lake"]) < 0.01]
        downhill = (nearest < 6) & (level < levels["lake"] - 0.05)
        lake = flood((self.ground < levels["lake"]) & painted & ~downhill, mouths)
        water[lake] = levels["lake"]
        # The sea and the lagoon are everything below zero that is painted as water, or joined to it.
        pools, _ = ndimage.label((self.ground < levels["sea"]) & ~lake & ~river)
        sea = np.isin(pools, np.setdiff1d(np.unique(pools[(self.kind == 0) | (self.kind == 6)]), [0]))
        water[sea] = levels["sea"]

        # Carry each level a few cells onto the shore, so the surface reaches into the bank instead of stopping short.
        wet = water > -999
        near = ndimage.distance_transform_edt(~wet, return_distances=False, return_indices=True)
        shore = ndimage.binary_dilation(wet, iterations=3)
        self.water = np.where(shore, water[near[0], near[1]], -1000.0)
        self.wet = {"sea": sea, "lake": lake, "river": river}

    def road_place(self, near, ahead, aside):
        """A place on the road nearest to a map point: so many metres on, and so far to its left, the side to drive on."""
        road, i = min(((road, int(np.hypot(*(road["line"][:, :2] - near).T).argmin())) for road in self.roads),
                      key=lambda it: np.hypot(*(it[0]["line"][it[1], :2] - near)) - it[0]["width"])
        line, far = road["line"], along(road["line"])
        # Turn round where the road ends.
        way = 1 if far[i] + ahead + 5 < far[-1] else -1
        (x, y, z), (x1, y1, _) = ([np.interp(far[i] + way * m, far, line[:, k]) for k in range(3)] for m in (ahead, ahead + 1))
        length = math.hypot(x1 - x, y1 - y)
        dx, dy = (x1 - x) / length, (y1 - y) / length
        aside = min(aside, road["width"] / 2 - 1.0)
        return {"at": [round(float(x + dy * aside), 2), round(float(y - dx * aside), 2), round(float(z), 2)],
                "faces": round(math.degrees(math.atan2(dx, -dy)) % 360, 1)}

    def place_things(self):
        """Every building at its real height, on the ground as it is after the roads were cut into it."""
        models, buildings, self.moved = {}, [], []
        for area in self.areas:
            for model in area["building_models"]:
                models[model["id"]] = {key: model[key] for key in ("id", "asset", "min", "max")}
            for item in area["buildings"]:
                x, y, up = item["at"]
                right, front = self.changes["move"].get(item["id"], (0, 0))
                if right or front:
                    x, y = (round(v, 2) for v in place((x, y), item["faces"], right, front))
                model = self.swapped(item, models)
                before = float(ndimage.map_coordinates(self.first_ground, [[y / CELL], [x / CELL]], order=1, mode="nearest")[0]) + up
                z = before
                if item["model"] not in AFLOAT:
                    # The lowest corner decides, so nothing stands in the air on a slope.
                    f = math.radians(item["faces"])
                    points = [(x, y)] + [(x + math.sin(f) * front - math.cos(f) * right, y - math.cos(f) * front - math.sin(f) * right)
                                         for right in (model["min"][0], model["max"][0]) for front in (model["min"][2], model["max"][2])]
                    z = float(min(self.height_at([p[0] for p in points], [p[1] for p in points]))) - 0.05
                if abs(z - before) > 1.5:
                    self.moved.append((round(z - before, 1), item["id"]))
                buildings.append({**item, "at": [x, y, round(z, 2)]})
        gone = set(self.changes["remove"])
        buildings = [item for item in buildings if item["id"] not in gone]
        models = {name: model for name, model in models.items() if name in {item["model"] for item in buildings}}
        for fort in self.changes["forts"]:
            x, y, z = fort["at"]
            for k, (name, right, front, up, turned) in enumerate(fort["pieces"], 1):
                models[name] = {"id": name, "asset": f"/Game/Kerala/Buildings/{name}.{name}"}
                buildings.append({"id": f'{fort["id"]}-{k}', "model": name,
                                  "at": [*(round(v, 2) for v in place((x, y), fort["faces"], right, front)), round(z + up, 2)],
                                  "faces": (fort["faces"] + turned) % 360})
        self.rework(models, buildings)
        for model in models.values():
            if model["asset"].startswith("/Game/Kerala/Buildings/"):
                model["min"], model["max"] = self.size_of(model["asset"].split(".")[-1])
        vehicles = prepare_vehicles()[1]
        starts = {area["name"]: area["player_spawns"][0]["at"][:2] for area in self.areas}
        town = next(at for name, at in starts.items() if "town" in name and "hill" not in name)
        # Everyone starts together in the town, with cars there and a few in every other place.
        spawns = [self.road_place(town, 16 + 2.0 * k, 6.0) for k in range(8)]
        cars = [(town, 38 + 9 * k) for k in range(6)] + [(at, 9 * k) for at in starts.values() if at != town for k in range(2)]
        cars = [{"id": f"car-{k + 1}", "model": vehicles[k % len(vehicles)]["id"], **self.road_place(at, ahead, 5.6)} for k, (at, ahead) in enumerate(cars)]
        self.raise_poles(models, buildings)
        self.park(vehicles, models, buildings, [item["at"][:2] for item in cars + spawns])
        head = {"version": 1, "name": "Kerala", "about": "Made by Tools/build_world.py from the world design. Heights are metres above the sea.",
                "world": "world", "origin": self.areas[0]["origin"], "ground_from": [0, 0],
                "ground_to": [(self.ground.shape[1] - 1) * CELL, (self.ground.shape[0] - 1) * CELL]}
        lists = {"building_models": list(models.values()), "car_models": vehicles, "buildings": buildings,
                 "cars": cars, "player_spawns": spawns, "roads": []}
        rows = [f'"{key}": {json.dumps(value)}' for key, value in head.items()]
        rows += [f'"{key}": [\n' + ",\n".join(json.dumps(item, separators=(",", ":")) for item in items) + "\n]" for key, items in lists.items()]
        (OUT.parent / "kerala.json").write_text("{\n" + ",\n".join(rows) + "\n}\n", encoding="utf-8")

    def raise_poles(self, models, buildings):
        """A power line along one side of the wide streets of the town. The game hangs the wires."""
        middles = spatial.cKDTree([item["at"][:2] for item in buildings])
        lines = spatial.cKDTree(np.vstack([road["line"][:, :2] for road in self.roads]))
        owner = np.concatenate([np.full(len(road["line"]), k) for k, road in enumerate(self.roads)])
        shapes, count, pole = {}, 0, models["electric_pole"]
        arms = {**pole, "min": [-0.9, 0, -0.3], "max": [0.9, 9, 0.3]}
        for k, road in enumerate(self.roads):
            if not road["id"].startswith("town-") or road["width"] < 10:
                continue
            line, far = road["line"], along(road["line"])
            at = 14.0
            while at < far[-1] - 10:
                (x, y, z), (x1, y1, _) = ([np.interp(m, far, line[:, c]) for c in range(3)] for m in (at, at + 0.5))
                dx, dy = (x1 - x) / math.hypot(x1 - x, y1 - y), (y1 - y) / math.hypot(x1 - x, y1 - y)
                x, y = float(x + dy * (road["width"] / 2 + 0.55)), float(y - dx * (road["width"] / 2 + 0.55))
                item = {"id": f"line-{count + 1}", "model": "electric_pole", "at": [round(x, 2), round(y, 2), round(float(z), 2)],
                        "faces": round(math.degrees(math.atan2(dx, -dy)) % 360, 1)}
                near = middles.query_ball_point((x, y), 40)
                for n in near:
                    if n not in shapes:
                        shapes[n] = corners(buildings[n], models[buildings[n]["model"]])
                free = not any(overlap(corners(item, arms), shapes[n]) for n in near) and all(
                    owner[n] == k or math.dist(lines.data[n], (x, y)) > self.roads[owner[n]]["width"] / 2 + 1.5 for n in lines.query_ball_point((x, y), 12))
                if free:
                    self.poles.append(item)
                    count += 1
                    at += 36
                else:
                    at += 1.5
        buildings.extend(self.poles)

    def park(self, vehicles, models, buildings, free):
        """Cars and autos that stand along the wide streets of the town. They are part of the street, so nobody can drive them."""
        kinds = [v for v in vehicles for _ in range({"auto_bajaj_re": 7, "emerg_kerala_police_suv": 0}.get(v["id"], 2))]
        nearby = spatial.cKDTree(np.vstack([road["line"][:, :2] for road in self.roads]))
        owner = np.concatenate([np.full(len(road["line"]), k) for k, road in enumerate(self.roads)])
        count = 0
        for k, road in enumerate(self.roads):
            if not road["id"].startswith("town-") or road["width"] < 10:
                continue
            line, far = road["line"], along(road["line"])
            for side in (1, -1):
                for step in range(3, int(far[-1] / 5.5) - 3):
                    dice = random.Random(f"{road['id']} {side} {step}")
                    # They come in groups with gaps between, as in front of shops.
                    group = random.Random(f"{road['id']} {side} {step // 5}").random()
                    if dice.random() > (0.75 if group < 0.45 else 0.12):
                        continue
                    m = step * 5.5 + dice.uniform(-0.35, 0.35)
                    (x, y, z), (x1, y1, z1) = ([np.interp(far_m, far, line[:, c]) for c in range(3)] for far_m in (m, m + 0.5))
                    dx, dy = (x1 - x) / math.hypot(x1 - x, y1 - y), (y1 - y) / math.hypot(x1 - x, y1 - y)
                    if any(owner[n] != k for n in nearby.query_ball_point((x, y), road["width"] / 2 + 9)):
                        continue
                    car = dice.choice([v for v in kinds if (v["id"] == "auto_bajaj_re") == (group < 0.16)] if group < 0.45 else kinds)
                    aside = side * (road["width"] / 2 - 0.35 - car["max"][0] - dice.uniform(0, 0.25))
                    x, y = x + dy * aside, y - dx * aside
                    if min(math.hypot(x - a, y - b) for a, b in free) < 7:
                        continue
                    faces = (math.degrees(math.atan2(dx, -dy)) + (0 if side > 0 else 180) + dice.uniform(-2.5, 2.5)) % 360
                    count += 1
                    f = math.radians(faces)
                    parts = [(car["id"], car["asset"], car["min"], car["max"], (0, 0, 0))]
                    for wheel in car["wheels"]:
                        if wheel["asset"]:
                            r = wheel["radius"]
                            parts.append((wheel["asset"].split(".")[-1], wheel["asset"], [-0.1, -r, -r], [0.1, r, r], wheel["hub"]))
                    for part, (name, asset, low, high, (right, up, front)) in enumerate(parts):
                        models.setdefault(name, {"id": name, "asset": asset, "min": low, "max": high})
                        buildings.append({"id": f"parked-{count}-{part}", "model": name, "faces": round(faces, 1),
                                          "at": [round(float(x + math.sin(f) * front - math.cos(f) * right), 2),
                                                 round(float(y - math.cos(f) * front - math.sin(f) * right), 2), round(float(z + up), 2)]})
        self.parked = count

    def swapped(self, item, models):
        """The model of a building. A share of the most repeated ones becomes another model, always the same ones."""
        other, share = self.changes["swap"].get(item["model"], (None, 0))
        if zlib.crc32(item["id"].encode()) % 1000 < share * 1000:
            self.our_model(other, models)
            item["model"] = other
        return models[item["model"]]

    def our_model(self, name, models):
        if name not in models:
            size, low = (self.ours[name][key] for key in ("size", "below_ground"))
            models[name] = {"id": name, "asset": f"/Game/Kerala/World/{name}.{name}", "min": [-size[0] / 2, -low, -size[2] / 2],
                            "max": [size[0] / 2, round(size[1] - low, 2), size[2] / 2]}
            if "box" in self.ours[name]:
                x0, z0, x1, z1 = self.ours[name]["box"]
                models[name].update(min=[x0, -low, z0], max=[x1, models[name]["max"][1], z1])
        return models[name]

    def rework(self, models, buildings):
        """Put our own houses in place of the weak models. Around Main Road the plots get uneven as well: some houses stand
        farther back or a little askew, others fill the land behind them, trees grow in the yards, and a few grounds stay open."""
        town = self.changes["town"]
        middle, reach, weak = np.array(town["at"], float), town["reach"], set(self.changes["replace"])
        homes = ["town_house_" + k for k in "abcdefghi"] + ["town_old_a", "town_old_a", "town_old_b", "town_flats_a"]
        shops = ["town_shops_" + k for k in "abcde"]
        for name in homes + shops:
            self.our_model(name, models)
        lines = spatial.cKDTree(np.vstack([road["line"][:, :2] for road in self.roads]))
        width = np.concatenate([np.full(len(road["line"]), road["width"]) for road in self.roads])
        squares, shapes = {}, {}

        def keys(shape):
            xs, ys = [int(x // 25) for x, _ in shape], [int(y // 25) for _, y in shape]
            return [(x, y) for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1)]

        def put(item):
            # The shops of Main Road get their sizes later.
            model = models[item["model"]]
            if "min" not in model:
                model = {**model, **dict(zip(("min", "max"), self.size_of(item["model"])))}
            shapes[item["id"]] = corners(item, model)
            for key in keys(shapes[item["id"]]):
                squares.setdefault(key, set()).add(item["id"])

        def take(item):
            for key in keys(shapes.pop(item["id"])):
                squares[key].discard(item["id"])

        def fits(at, faces, model, room, clear):
            grown = {"min": [model["min"][0] - room, 0, model["min"][2] - room], "max": [model["max"][0] + room, 0, model["max"][2] + room]}
            shape = corners({"at": at, "faces": faces}, grown)
            for x, y in shape + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(shape, shape[1:] + shape[:1])]:
                far, near = lines.query((x, y), k=6)
                if (far < width[near] / 2 + clear).any():
                    return False
            return not any(overlap(shape, shapes[other]) for other in {o for key in keys(shape) for o in squares.get(key, ())})

        def high(at, faces, model):
            points = corners({"at": at, "faces": faces}, model)
            heights = self.height_at([p[0] for p in points], [p[1] for p in points])
            return float(min(heights)) - 0.05, float(max(heights) - min(heights))

        def ahead(at, faces, front, right=0.0):
            f = math.radians(faces)
            return [at[0] + math.sin(f) * front - math.cos(f) * right, at[1] - math.cos(f) * front - math.sin(f) * right]

        for item in buildings:
            put(item)
        changed, count, order = 0, 0, sorted(range(len(buildings)), key=lambda k: zlib.crc32(buildings[k]["id"].encode()))
        rows = []
        for k in order:
            item = buildings[k]
            name, old = item["model"], models[item["model"]]
            if not name.startswith(("house_", "indian_", "flats_", "shop_", "shops_")) or name == "houseboat":
                continue
            dice, near = random.Random("plot " + item["id"]), math.dist(item["at"][:2], middle) < reach
            is_shop = name.startswith("shop")
            if near and not is_shop:
                rows.append(item)
            new = name in weak or (near and dice.random() < town["share"])
            if not new and (not near or is_shop):
                continue
            choices = [name] if not new else dice.sample(shops if is_shop else homes, 5 if is_shop else 10)
            front = ahead(item["at"], item["faces"], old["max"][2])
            take(item)
            for turn in range(3 * len(choices)):
                model = models[choices[turn % len(choices)]]
                back = dice.uniform(0, 4.5) if near and not is_shop and turn < 2 * len(choices) else 0.0
                faces = (item["faces"] + (dice.uniform(-5, 5) if near and not is_shop else 0)) % 360
                at = ahead(front, item["faces"], -model["max"][2] - back, dice.uniform(-0.8, 0.8) if near and not is_shop else 0)
                if fits(at, faces, model, 0.1, 0.4):
                    z, slope = high(at, faces, model)
                    # A house with a foundation can stand on a slope of its depth.
                    if slope < 0.9 or model is old:
                        item.update(model=model["id"], at=[round(at[0], 2), round(at[1], 2), round(z + (min(slope, 0.5) if model is not old else 0), 2)],
                                    faces=round(faces, 1))
                        changed += model is not old
                        break
            put(item)
        # The widest empty places stay open, as grounds where children play.
        x0, y0 = (int((v - reach) / CELL) for v in middle)
        n = int(2 * reach / CELL)
        empty = Image.new("L", (n, n), 1)
        draw = ImageDraw.Draw(empty)
        for shape in shapes.values():
            draw.polygon([(x / CELL - x0, y / CELL - y0) for x, y in shape], fill=0)
        for road in self.roads:
            draw.line([(x / CELL - x0, y / CELL - y0) for x, y in road["line"][:, :2]], fill=0, width=max(2, int(road["width"] / CELL)))
        room = ndimage.distance_transform_edt(np.pad(np.array(empty), 1)[1:-1, 1:-1]) * CELL
        room *= np.hypot(*(np.indices(room.shape) - n / 2)) * CELL < reach - 40
        self.grounds = []
        for _ in range(4):
            j, i = np.unravel_index(room.argmax(), room.shape)
            size = min(float(room[j, i]) - 4, 30.0)
            if size < 14:
                break
            self.grounds.append(((i + x0) * CELL, (j + y0) * CELL, size))
            room[np.hypot(np.arange(n)[:, None] - j, np.arange(n)[None] - i) * CELL < 130] = 0
        # Houses behind the houses.
        while rows:
            front = rows.pop(0)
            dice = random.Random("behind " + front["id"])
            if dice.random() > 0.72 or math.dist(front["at"][:2], middle) > reach:
                continue
            for name in dice.sample(homes[:-1], 6):
                model, turned = models[name], dice.choice((0, 0, 0, 90, -90, 180))
                faces = (front["faces"] + turned + dice.uniform(-7, 7)) % 360
                deep = model["max"][2] if turned in (0, 180) else model["max"][0]
                at = ahead(front["at"], front["faces"], models[front["model"]]["min"][2] - dice.uniform(2.5, 8) - deep, dice.uniform(-5, 5))
                if any(math.dist(at, (x, y)) < size + 8 for x, y, size in self.grounds) or not fits(at, faces, model, 1.3, 3.0):
                    continue
                z, slope = high(at, faces, model)
                if slope > 0.9 or self.kind[int(at[1] / CELL), int(at[0] / CELL)] % BARE != KINDS.index("town"):
                    continue
                count += 1
                item = {"id": f"behind-{count}", "model": name, "at": [round(at[0], 2), round(at[1], 2), round(z + min(slope, 0.5), 2)], "faces": round(faces, 1)}
                buildings.append(item)
                put(item)
                rows.append(item)
                break
        # Yards with trees behind the streets, and no plants inside the houses or on the open grounds.
        j, i = np.indices((n, n)) + np.array([y0, x0])[:, None, None]
        x, y = i * CELL, j * CELL
        part = self.kind[y0:y0 + n, x0:x0 + n]
        wide = spatial.cKDTree(np.vstack([road["line"][:, :2] for road in self.roads if road["width"] >= 7.5]))
        yard = (np.hypot(x - middle[0], y - middle[1]) < reach) & (part % BARE == KINDS.index("town")) & (part < HOLE)
        yard &= (wide.query(np.stack([x, y], -1).reshape(-1, 2))[0].reshape(n, n) > 20)   # the game looks for the town 10 m beside a street before it makes a footpath
        taken = Image.new("L", (n, n), 0)
        draw = ImageDraw.Draw(taken)
        for item in buildings:
            if item["id"] in shapes and not item["model"].startswith(("wall_", "electric", "street_l")) and math.dist(item["at"][:2], middle) < reach + 20:
                draw.polygon([(u / CELL - x0, v / CELL - y0) for u, v in shapes[item["id"]]], fill=1, outline=1)
        taken = np.array(taken, bool)
        for u, v, size in self.grounds:
            circle = np.hypot(x - u, y - v) < size
            yard &= ~circle
            taken |= circle
        part[yard] += np.uint8(KINDS.index("homestead") - KINDS.index("town"))
        # Plants may come closer to the houses than the design allows, but not onto the lanes.
        far, near = lines.query(np.stack([x, y], -1).reshape(-1, 2))
        part[yard & (part >= BARE) & ((far - width[near] / 2).reshape(n, n) > 3.5) & ~ndimage.binary_dilation(taken)] -= BARE
        part[taken & (part < len(KINDS))] += BARE
        left = sum(item["model"] in weak for item in buildings)
        print(f"{changed} houses replaced, {left} weak ones had no room for another, {count} houses behind others, open grounds {[tuple(round(v) for v in g) for g in self.grounds]}")
        for name in [name for name in models if name not in {item["model"] for item in buildings} and name != "electric_pole"]:
            del models[name]

    def size_of(self, name):
        doc, blob = read_glb(OUT.parent.parent.parent / "Models" / "Buildings" / f"{name}.glb")
        corners = [join(doc, blob, name, glass)[1:] for glass in {is_glass for _, _, is_glass in walk(doc)}]
        return ([round(min(low[k] for low, _ in corners), 2) for k in range(3)], [round(max(high[k] for _, high in corners), 2) for k in range(3)])

    def write_nature(self):
        plants, grows = [], []
        for ground, rules in self.nature["ground"].items():
            for rule in rules:
                name = rule["model"]
                if name not in [plant["id"] for plant in plants]:
                    plants.append({"id": name, "asset": f"/Game/Kerala/World/{name}.{name}", "size": self.models[name]["size"], "shape": SHAPES[name]})
                grows.append({"ground": ground.split("_", 1)[1], "tree": name, "per_hectare": rule["per_hectare"], "from": rule["scale"][0], "to": rule["scale"][1],
                              "pattern": rule.get("pattern", ""), "rows": rule.get("rows_m", 0), "in_row": rule.get("in_row_m", 0),
                              "within": rule.get("only_within_m", 0)})
        about = "Made by Tools/build_world.py. per_hectare is how many stand in 100 by 100 metres. from and to are sizes, 1 is as modelled."
        text = [f'{{\n"about": {json.dumps(about)}']
        text += [f'"{key}": [\n' + ",\n".join(json.dumps(item) for item in items) + "\n]" for key, items in (("trees", plants), ("grows", grows))]
        (OUT / "nature.json").write_text(",\n".join(text) + "\n}\n", encoding="utf-8")

    def save(self):
        OUT.mkdir(parents=True, exist_ok=True)
        bare = np.zeros(self.kind.shape, bool)
        bare[:self.no_trees.shape[0], :self.no_trees.shape[1]] = self.no_trees
        self.kind[bare & (self.kind < len(KINDS))] += BARE
        self.place_things()
        self.write_nature()

        def code(metres):
            return np.clip(np.round(metres * 64 + 32768), 1, 65535).astype(np.uint16)

        Image.fromarray(code(self.ground)).save(OUT / "ground.png", optimize=True)
        Image.fromarray(np.where(self.water > -999, code(self.water), 0).astype(np.uint16)).save(OUT / "water.png", optimize=True)
        Image.fromarray(self.kind).save(OUT / "kind.png", optimize=True)
        text = ['{', '\t"about": "Made by Tools/build_world.py. Points are metres east, south, up. A span is kind, first point, last point.",',
                f'\t"cell": {CELL:g},', f'\t"kinds": {json.dumps(KINDS)},', '\t"roads": [']
        rows = []
        for road in self.roads:
            points = [[round(float(v), 2) for v in p] for p in road["line"]]
            rows.append("\t\t" + json.dumps({"id": road["id"], "name": road["name"], "width": road["width"],
                                             "spans": road["spans"], "points": points}, separators=(",", ":")))
        text += [",\n".join(rows), "\t]", "}"]
        (OUT / "roads.json").write_text("\n".join(text) + "\n", encoding="utf-8")

    def report(self):
        for road in self.roads:
            line, inside = road["line"], np.ones(len(road["line"]), bool)
            for _, a, b in road["spans"]:
                inside[max(a - 1, 0):b + 2] = False
            way = np.gradient(line[:, :2], axis=0)
            way /= np.hypot(*way.T)[:, None]
            worst = max(float((self.height_at(line[:, 0] - way[:, 1] * o, line[:, 1] + way[:, 0] * o) - line[:, 2])[inside].max())
                        for o in np.linspace(-road["width"] / 2, road["width"] / 2, 9))
            steep = np.abs(np.diff(line[:, 2]) / np.maximum(np.diff(along(line)), 0.1)).max() * 100
            if "-lane-" in road["id"] and worst < 0 and steep < 20.5:
                continue
            print(f'{road["id"]:28} {along(line)[-1]:6.0f} m  steepest {steep:4.1f}%  ground over road {worst:+.2f} m  {road["spans"] or ""}')
        self.moved.sort()
        print(len(self.moved), "things moved more than 1.5 m up or down with the ground:", self.moved[:6], self.moved[-6:])
        for name, area in self.wet.items():
            print(f"{name}: {area.sum() * CELL * CELL / 1e6:.2f} km2")
        print(self.parked, "parked vehicles,", len(self.poles), "poles along the wide streets")
        print("tunnel opening cells:", int((self.kind == HOLE).sum()))
        for path in sorted(OUT.iterdir()):
            print(f"{path.name}: {path.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    world = World(Path(sys.argv[1]))
    world.read_roads()
    world.shape_ground_to_roads()
    world.level_forts()
    world.open_tunnels()
    world.add_water()
    world.save()
    world.report()
