#!/usr/bin/env python3
"""Generate minecraft_house.forma (Forma-Pipe). 1 block = 1 m, Z up, door faces -Y."""
L = []
F = 0.3          # foundation top
FL = 0.35        # finished floor top
ZT = F + 4.0     # wall top

def f(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"

def part(name, expr, col=None, grp=None, mat=None):
    s = f"{name} = {expr}"
    if mat:
        s += " | " + mat
    elif col:
        s += f" | color({col[0]},{col[1]},{col[2]})"
    if grp:
        s += f' | group("{grp}")'
    L.append(s)

def blk(name, sx, sy, sz, x, y, z, col, grp=None):
    part(name, f"box({f(sx)},{f(sy)},{f(sz)}) | move({f(x)},{f(y)},{f(z)})", col, grp)

def glow(name, sx, sy, sz, x, y, z, col, grp=None):
    c = f"({col[0]},{col[1]},{col[2]})"
    part(name, f"box({f(sx)},{f(sy)},{f(sz)}) | move({f(x)},{f(y)},{f(z)})", None, grp,
         mat=f'mat("{name}",color={c},emissive={c},roughness=0.4)')

def glass(name, sx, sy, sz, x, y, z, grp="windows"):
    part(name, f"box({f(sx)},{f(sy)},{f(sz)}) | move({f(x)},{f(y)},{f(z)})", None, grp,
         mat=f'mat("{name}",color=(0.6,0.82,0.92),alpha=0.3,roughness=0.1,double_sided=true)')

WOOD = (0.72, 0.58, 0.36)
DARK = (0.28, 0.18, 0.1)
STONE = (0.5, 0.5, 0.5)
COBBLE = (0.42, 0.42, 0.44)
RED = (0.55, 0.2, 0.15)
WHITE = (0.93, 0.93, 0.93)
LEAF = (0.2, 0.5, 0.18)
LOG = (0.4, 0.28, 0.14)

# ---------------- site ----------------
blk("grass", 36, 36, 0.4, 0, 0, -0.2, (0.36, 0.6, 0.28), "site")
blk("foundation", 11, 9, F, 0, 0, F / 2, STONE, "house")
blk("floor", 8, 6, 0.05, 0, 0, 0.325, (0.65, 0.5, 0.3), "house")
# alternate dark floor planks
for i in range(4):
    blk(f"floor_strip{i}", 8, 0.75, 0.01, 0, -2.625 + i * 1.5, FL + 0.003, (0.55, 0.4, 0.22), "house/floor")

# ---------------- shell ----------------
wins_front = [(-3, -3.5), (3, -3.5)]
cuts = "cut(box(1,1.6,2),at=(0,-3.5,1.3)) | cut(box(2,1.6,1.2),at=[(-3,-3.5,2.5),(3,-3.5,2.5),(0,3.5,2.5)]) | cut(box(1.6,2,1.2),at=[(-4.5,0,2.5),(4.5,0,2.5)])"
part("walls", f"box(10,8,4) | move(0,0,{f(F+2)}) | cut(box(8,6,4.2),at=(0,0,{f(F+2)})) | {cuts}", WOOD, "house")
part("walls_base", f"box(10.1,8.1,1) | move(0,0,{f(F+0.5)}) | cut(box(7.9,5.9,2),at=(0,0,{f(F+0.5)})) | {cuts}", COBBLE, "house")
for i, (x, y) in enumerate([(-4.5, -3.5), (4.5, -3.5), (-4.5, 3.5), (4.5, 3.5)]):
    blk(f"corner_log{i}", 1.1, 1.1, 4.1, x, y, F + 2.05, LOG, "house/frame")
part("top_plate", f"box(10.3,8.3,0.25) | move(0,0,{f(ZT-0.125)}) | cut(box(7.9,5.9,1),at=(0,0,{f(ZT)}))", DARK, "house/frame")
part("mid_band", f"box(10.15,8.15,0.2) | move(0,0,{f(F+1.15)}) | cut(box(7.9,5.9,1),at=(0,0,{f(F+1.15)})) | cut(box(1,1.6,2),at=(0,-3.5,1.3))", DARK, "house/frame")

# roof: stepped "stair" layers
roof = f"box(11,9.6,1) | move(0,0,{f(ZT+0.5)})"
for k in range(1, 6):
    roof += f" | add(box({11-2*k},9.6,1),at=(0,0,{f(ZT+0.5+k)}))"
part("roof", roof, RED, "house/roof")
blk("roof_ridge", 1.2, 9.9, 0.2, 0, 0, ZT + 6.1, (0.35, 0.12, 0.1), "house/roof")
# gable end fills (plank) sitting in front/back of roof
for s, yy in (("front", -4.82), ("back", 4.82)):
    blk(f"gable_{s}", 6.0, 0.1, 1.0, 0, yy, ZT + 1.5, (0.8, 0.65, 0.4), "house/roof")
    glass(f"gable_window_{s}", 1.0, 0.1, 1.0, 0, yy + (-0.06 if yy < 0 else 0.06), ZT + 1.5, "house/roof")

# chimney
blk("chimney", 1, 1, 7, 4.5, 2, F + 3.5, COBBLE, "house/chimney")
blk("chimney_cap", 1.3, 1.3, 0.25, 4.5, 2, F + 7.1, (0.35, 0.35, 0.37), "house/chimney")
glow("chimney_ember", 0.5, 0.5, 0.05, 4.5, 2, F + 7.25, (1.0, 0.45, 0.1), "house/chimney")

# windows: glass, frames, sills, flower pots
win_list = [("f0", -3, -3.5, "x"), ("f1", 3, -3.5, "x"), ("b", 0, 3.5, "x"), ("w", -4.5, 0, "y"), ("e", 4.5, 0, "y")]
for n, x, y, ax in win_list:
    if ax == "x":
        glass(f"glass_{n}", 2, 0.08, 1.2, x, y, 2.5)
        part(f"frame_{n}", f"box(2.3,0.2,1.5) | move({f(x)},{f(y)},2.5) | cut(box(2,0.5,1.2),at=({f(x)},{f(y)},2.5))", None, "windows")
        L[-1] += f" | color({DARK[0]},{DARK[1]},{DARK[2]})"
        blk(f"mullion_v_{n}", 0.08, 0.14, 1.2, x, y, 2.5, DARK, "windows")
        blk(f"mullion_h_{n}", 2, 0.14, 0.08, x, y, 2.5, DARK, "windows")
        sgn = -1 if y < 0 else 1
        blk(f"sill_{n}", 2.4, 0.35, 0.12, x, y + sgn * 0.75, 1.85, STONE, "windows")
    else:
        glass(f"glass_{n}", 0.08, 2, 1.2, x, y, 2.5)
        part(f"frame_{n}", f"box(0.2,2.3,1.5) | move({f(x)},{f(y)},2.5) | cut(box(0.5,2,1.2),at=({f(x)},{f(y)},2.5))", None, "windows")
        L[-1] += f" | color({DARK[0]},{DARK[1]},{DARK[2]})"
        blk(f"mullion_v_{n}", 0.14, 0.08, 1.2, x, y, 2.5, DARK, "windows")
        blk(f"mullion_h_{n}", 0.14, 2, 0.08, x, y, 2.5, DARK, "windows")
        sgn = -1 if x < 0 else 1
        blk(f"sill_{n}", 0.35, 2.4, 0.12, x + sgn * 0.75, y, 1.85, STONE, "windows")

# door
blk("door_leaf", 0.12, 1, 2, -0.5, -2.55, F + 1.0, (0.45, 0.3, 0.15), "house/door")
blk("door_knob", 0.08, 0.08, 0.08, -0.5, -2.1, F + 1.0, (0.85, 0.7, 0.2), "house/door")
blk("door_lintel", 1.4, 1.4, 0.25, 0, -3.5, F + 2.12, DARK, "house/door")
blk("step0", 2.2, 1.0, 0.15, 0, -4.6, 0.075, STONE, "house/door")
blk("step1", 1.6, 0.6, 0.3, 0, -4.45, 0.15, (0.45, 0.45, 0.47), "house/door")
blk("doormat", 1.0, 0.7, 0.03, 0.3, -2.45, FL + 0.015, (0.2, 0.45, 0.2), "interior")

# ---------------- interior: carpet / table / chairs ----------------
blk("carpet", 4, 3, 0.04, 0, -0.5, FL + 0.02, (0.6, 0.12, 0.12), "interior/dining")
blk("carpet_inner", 3.4, 2.4, 0.05, 0, -0.5, FL + 0.025, (0.8, 0.55, 0.25), "interior/dining")
blk("table_top", 2, 1.2, 0.12, 0, -0.5, FL + 0.9, WOOD, "interior/dining")
for i, (dx, dy) in enumerate([(-0.85, -0.45), (0.85, -0.45), (-0.85, 0.45), (0.85, 0.45)]):
    blk(f"table_leg{i}", 0.14, 0.14, 0.84, dx, -0.5 + dy, FL + 0.42, DARK, "interior/dining")
blk("cake_base", 0.45, 0.45, 0.22, -0.4, -0.5, FL + 1.07, WHITE, "interior/dining")
blk("cake_top", 0.47, 0.47, 0.07, -0.4, -0.5, FL + 1.215, (0.75, 0.1, 0.15), "interior/dining")
blk("vase", 0.2, 0.2, 0.3, 0.5, -0.5, FL + 1.12, (0.2, 0.4, 0.7), "interior/dining")
blk("vase_flower", 0.05, 0.05, 0.3, 0.5, -0.5, FL + 1.42, (0.2, 0.6, 0.2), "interior/dining")
blk("vase_bloom", 0.22, 0.22, 0.18, 0.5, -0.5, FL + 1.62, (0.9, 0.2, 0.3), "interior/dining")
blk("plate0", 0.35, 0.35, 0.03, 0.0, -0.9, FL + 0.975, WHITE, "interior/dining")
blk("plate1", 0.35, 0.35, 0.03, 0.0, -0.1, FL + 0.975, WHITE, "interior/dining")

def chair(n, x, y, s, col):
    # s = +1: back on +y side, -1: back on -y side
    blk(f"chair{n}_seat", 0.6, 0.6, 0.1, x, y, FL + 0.45, col, f"interior/dining/chair{n}")
    blk(f"chair{n}_back", 0.6, 0.08, 0.7, x, y + s * 0.26, FL + 0.9, col, f"interior/dining/chair{n}")
    for i, (dx, dy) in enumerate([(-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)]):
        blk(f"chair{n}_leg{i}", 0.08, 0.08, 0.4, x + dx, y + dy, FL + 0.2, DARK, f"interior/dining/chair{n}")
chair(0, -0.5, -1.6, -1, (0.6, 0.45, 0.25))
chair(1, 0.5, -1.6, -1, (0.6, 0.45, 0.25))
chair(2, -0.5, 0.6, 1, (0.6, 0.45, 0.25))
chair(3, 0.5, 0.6, 1, (0.6, 0.45, 0.25))

# ---------------- bedroom (NW) ----------------
def bed(n, x, col):
    g = f"interior/bedroom/bed{n}"
    blk(f"bed{n}_frame", 1, 2, 0.3, x, 2, FL + 0.15, DARK, g)
    blk(f"bed{n}_mattress", 0.9, 1.9, 0.2, x, 2, FL + 0.4, WHITE, g)
    blk(f"bed{n}_blanket", 0.94, 1.2, 0.22, x, 1.55, FL + 0.41, col, g)
    blk(f"bed{n}_pillow", 0.7, 0.4, 0.12, x, 2.7, FL + 0.56, (0.95, 0.95, 0.85), g)
    blk(f"bed{n}_headboard", 1, 0.12, 0.9, x, 2.94, FL + 0.45, DARK, g)
    blk(f"bed{n}_footboard", 1, 0.1, 0.45, x, 1.05, FL + 0.225, DARK, g)
bed(0, -3.5, (0.75, 0.1, 0.1))
bed(1, -1.5, (0.15, 0.3, 0.75))
blk("nightstand", 1, 1, 0.6, -2.5, 2.5, FL + 0.3, WOOD, "interior/bedroom")
blk("nightstand_drawer", 0.8, 0.03, 0.2, -2.5, 1.985, FL + 0.38, DARK, "interior/bedroom")
glow("nightstand_lamp", 0.25, 0.25, 0.25, -2.5, 2.5, FL + 0.75, (1.0, 0.85, 0.4), "interior/bedroom")

# chest + barrel (SW)
blk("chest_body", 2, 1, 0.55, -3, -2.5, FL + 0.275, (0.55, 0.35, 0.15), "interior/storage")
blk("chest_lid", 2, 1, 0.2, -3, -2.5, FL + 0.65, (0.45, 0.28, 0.1), "interior/storage")
blk("chest_latch", 0.15, 0.06, 0.25, -3, -1.98, FL + 0.6, (0.85, 0.85, 0.85), "interior/storage")
blk("chest_band0", 0.12, 1.02, 0.77, -3.7, -2.5, FL + 0.38, (0.2, 0.2, 0.22), "interior/storage")
blk("chest_band1", 0.12, 1.02, 0.77, -2.3, -2.5, FL + 0.38, (0.2, 0.2, 0.22), "interior/storage")
part("barrel", f"cyl(0.4,0.8,16) | move(-1.3,-2.55,{f(FL+0.4)})", (0.5, 0.33, 0.15), "interior/storage")
part("barrel_band0", f"cyl(0.43,0.07,16) | move(-1.3,-2.55,{f(FL+0.2)})", (0.2, 0.2, 0.22), "interior/storage")
part("barrel_band1", f"cyl(0.43,0.07,16) | move(-1.3,-2.55,{f(FL+0.6)})", (0.2, 0.2, 0.22), "interior/storage")

# ---------------- bookshelf (N wall) ----------------
niche_x = [0.5, 1.25, 2.0]
niche_z = [FL + 0.55, FL + 1.1, FL + 1.65]
nich = ",".join(f"({f(x)},2.45,{f(z)})" for z in niche_z for x in niche_x)
part("bookshelf", f"box(2.5,0.6,2.2) | move(1.25,2.7,{f(FL+1.1)}) | cut(box(0.6,0.4,0.4),at=[{nich}])", WOOD, "interior/books")
bookcols = [(0.7, 0.15, 0.15), (0.15, 0.4, 0.7), (0.2, 0.55, 0.25), (0.8, 0.65, 0.15), (0.5, 0.2, 0.55)]
bk = {i: [] for i in range(5)}
n = 0
for z in niche_z:
    for x in niche_x:
        for j in range(3):
            bk[(n + j) % 5].append((x - 0.18 + j * 0.18, 2.5, z - 0.01))
        n += 1
for i in range(5):
    pts = bk[i]
    first = pts[0]
    expr = f"box(0.12,0.28,0.34) | move({f(first[0])},{f(first[1])},{f(first[2])})"
    for p in pts[1:]:
        expr += f" | add(box(0.12,0.28,0.34),at=({f(p[0])},{f(p[1])},{f(p[2])}))"
    part(f"books{i}", expr, bookcols[i], "interior/books")
# paintings
blk("painting_frame", 1.5, 0.06, 1.0, 1.25, 2.97, FL + 2.9, DARK, "interior/decor")
blk("painting_sky", 1.3, 0.04, 0.8, 1.25, 2.94, FL + 2.9, (0.5, 0.75, 0.95), "interior/decor")
blk("painting_hill", 1.3, 0.04, 0.3, 1.25, 2.93, FL + 2.65, (0.3, 0.6, 0.25), "interior/decor")
glow("painting_sun", 0.25, 0.04, 0.25, 1.65, 2.92, FL + 3.1, (1.0, 0.9, 0.3), "interior/decor")
blk("painting2_frame", 1.0, 0.06, 1.0, -3, -2.97, FL + 2.6, DARK, "interior/decor")
blk("painting2_bg", 0.8, 0.04, 0.8, -3, -2.94, FL + 2.6, (0.85, 0.8, 0.6), "interior/decor")
blk("painting2_dot", 0.35, 0.03, 0.35, -3, -2.92, FL + 2.6, (0.7, 0.15, 0.2), "interior/decor")

# ---------------- kitchen (E wall) ----------------
blk("counter", 1, 3, 0.9, 3.5, 0, FL + 0.45, (0.55, 0.55, 0.57), "interior/kitchen")
blk("counter_top", 1.1, 3.1, 0.1, 3.45, 0, FL + 0.95, (0.25, 0.25, 0.28), "interior/kitchen")
for i, y in enumerate([-1, 0, 1]):
    blk(f"cabinet_door{i}", 0.04, 0.85, 0.7, 2.99, y, FL + 0.45, (0.4, 0.28, 0.15), "interior/kitchen")
    blk(f"cabinet_knob{i}", 0.06, 0.08, 0.08, 2.96, y + 0.3, FL + 0.55, (0.85, 0.7, 0.2), "interior/kitchen")
part("cauldron", f"pipe(0.4,0.3,0.5) | move(3.5,0.1,{f(FL+1.25)})", (0.15, 0.15, 0.17), "interior/kitchen")
part("cauldron_water", f"cyl(0.32,0.05,16) | move(3.5,0.1,{f(FL+1.4)})", None, "interior/kitchen",
     mat='mat("cauldron_water",color=(0.2,0.45,0.85),alpha=0.7,roughness=0.1)')
blk("cutting_board", 0.5, 0.35, 0.04, 3.4, -1.0, FL + 1.02, (0.7, 0.5, 0.25), "interior/kitchen")
part("pot", f"pipe(0.2,0.16,0.22) | move(3.4,1.0,{f(FL+1.11)})", (0.2, 0.2, 0.22), "interior/kitchen")
blk("loaf", 0.3, 0.2, 0.12, 3.4, -1.0, FL + 1.1, (0.8, 0.55, 0.2), "interior/kitchen")
part("furnace", f"box(1,1,1) | move(3.5,2.5,{f(FL+0.5)}) | cut(box(0.6,0.4,0.4),at=(3.5,2,{f(FL+0.4)})) | cut(box(0.4,0.4,0.2),at=(3.5,2,{f(FL+0.8)}))", (0.45, 0.45, 0.47), "interior/kitchen")
glow("furnace_fire", 0.5, 0.1, 0.3, 3.5, 2.15, FL + 0.4, (1.0, 0.45, 0.1), "interior/kitchen")
blk("crafting_body", 1, 1, 0.95, 3.5, -2.5, FL + 0.475, (0.5, 0.33, 0.15), "interior/crafting")
blk("crafting_top", 1, 1, 0.12, 3.5, -2.5, FL + 1.01, (0.72, 0.52, 0.28), "interior/crafting")
blk("crafting_grid0", 0.7, 0.04, 0.03, 3.5, -2.5, FL + 1.08, (0.25, 0.15, 0.08), "interior/crafting")
blk("crafting_grid1", 0.04, 0.7, 0.03, 3.5, -2.5, FL + 1.08, (0.25, 0.15, 0.08), "interior/crafting")
blk("crafting_saw", 0.35, 0.04, 0.1, 3.3, -2.8, FL + 1.1, (0.75, 0.75, 0.78), "interior/crafting")
# kitchen shelf above crafting table
blk("wall_shelf", 0.4, 1.4, 0.1, 3.8, -2.4, FL + 2.0, WOOD, "interior/crafting")
blk("jar0", 0.2, 0.2, 0.3, 3.8, -2.8, FL + 2.2, (0.8, 0.3, 0.2), "interior/crafting")
blk("jar1", 0.2, 0.2, 0.3, 3.8, -2.4, FL + 2.2, (0.3, 0.6, 0.3), "interior/crafting")
blk("jar2", 0.2, 0.2, 0.3, 3.8, -2.0, FL + 2.2, (0.9, 0.8, 0.2), "interior/crafting")

# flower pots on sills (inside)
for i, x in enumerate([-3.5, -2.5, 2.5, 3.5]):
    if x in (-3.5, 2.5):
        continue
    blk(f"pot{i}", 0.3, 0.3, 0.25, x, -2.78, 2.02, (0.65, 0.3, 0.15), "interior/decor")
    blk(f"pot{i}_stem", 0.05, 0.05, 0.3, x, -2.78, 2.3, (0.2, 0.6, 0.2), "interior/decor")
    blk(f"pot{i}_bloom", 0.2, 0.2, 0.18, x, -2.78, 2.5, [(0.9, 0.2, 0.3), (0.95, 0.85, 0.2)][i % 2], "interior/decor")

# ---------------- lighting ----------------
blk("beam_a", 8, 0.25, 0.25, 0, -1.5, ZT - 0.125, DARK, "interior/ceiling")
blk("beam_b", 8, 0.25, 0.25, 0, 1.5, ZT - 0.125, DARK, "interior/ceiling")
blk("beam_c", 0.25, 6, 0.25, -2, 0, ZT - 0.125, DARK, "interior/ceiling")
blk("beam_d", 0.25, 6, 0.25, 2, 0, ZT - 0.125, DARK, "interior/ceiling")
for i, (x, y) in enumerate([(0, -0.5), (-2.5, 1.5)]):
    blk(f"lamp{i}_chain", 0.06, 0.06, 0.75, x, y, ZT - 0.5, (0.2, 0.2, 0.22), "interior/lights")
    glow(f"lamp{i}_bulb", 0.5, 0.5, 0.5, x, y, ZT - 1.15, (1.0, 0.85, 0.4), "interior/lights")
tpos = [(-3.88, -1.0, 1), (-3.88, 0.0, 1), (3.88, 0.0, -1), (0.0, -2.88, 0)]
for i, (x, y, s) in enumerate([(-3.9, -0.9, 0), (3.9, -0.9, 0), (0.9, 2.88, 1), (-3.9, 0.7, 0)]):
    blk(f"torch{i}_stick", 0.12, 0.12, 0.55, x, y, 2.4, (0.45, 0.3, 0.15), "interior/lights")
    glow(f"torch{i}_flame", 0.2, 0.2, 0.2, x, y, 2.78, (1.0, 0.55, 0.1), "interior/lights")
for i, x in enumerate([-1.1, 1.1]):
    blk(f"porch_torch{i}_stick", 0.12, 0.12, 0.55, x, -4.12, 2.4, (0.45, 0.3, 0.15), "exterior/lights")
    glow(f"porch_torch{i}_flame", 0.2, 0.2, 0.2, x, -4.12, 2.78, (1.0, 0.55, 0.1), "exterior/lights")

# ---------------- exterior: path, garden, trees, pond ----------------
blk("path", 1.6, 9, 0.05, 0, -10.2, 0.025, (0.5, 0.5, 0.52), "exterior/path")
for i, (x, y) in enumerate([(-0.4, -6), (0.5, -8), (-0.5, -10), (0.4, -12), (-0.3, -14)]):
    blk(f"path_stone{i}", 0.6, 0.6, 0.06, x, y, 0.03, (0.38, 0.38, 0.4), "exterior/path")
for i, y in enumerate([-7.0, -11.5]):
    for j, x in enumerate([-1.5, 1.5]):
        blk(f"lamppost{i}{j}", 0.2, 0.2, 2.2, x, y, 1.1, DARK, "exterior/lights")
        glow(f"lampglow{i}{j}", 0.45, 0.45, 0.45, x, y, 2.4, (1.0, 0.85, 0.4), "exterior/lights")

# planters at the front
for i, x in enumerate([-3.2, 3.2]):
    blk(f"planter{i}", 2.6, 0.7, 0.4, x, -5.1, 0.2, (0.45, 0.28, 0.15), "exterior/garden")
    blk(f"planter{i}_soil", 2.4, 0.5, 0.05, x, -5.1, 0.42, (0.3, 0.2, 0.1), "exterior/garden")
    for k in range(3):
        c = [(0.9, 0.2, 0.3), (0.95, 0.85, 0.2), (0.6, 0.3, 0.85)][(k + i) % 3]
        blk(f"planter{i}_flower{k}", 0.25, 0.25, 0.3, x - 0.8 + k * 0.8, -5.1, 0.6, c, "exterior/garden")

# vegetable garden with fence
gx, gy = -9.0, -4.0
blk("farmland", 4, 3, 0.15, gx, gy, 0.075, (0.32, 0.2, 0.1), "exterior/garden")
for i in range(3):
    blk(f"wheat{i}", 3.6, 0.2, 0.7, gx, gy - 1.0 + i * 1.0, 0.5, (0.75, 0.7, 0.25) if i != 1 else (0.3, 0.6, 0.2), "exterior/garden")
blk("water_trough", 4, 0.4, 0.15, gx, gy + 1.95, 0.075, (0.2, 0.45, 0.85), "exterior/garden")
fx0, fx1, fy0, fy1 = gx - 2.5, gx + 2.5, gy - 2.0, gy + 2.5
posts = [(fx0, fy0), (fx1, fy0), (fx0, fy1), (fx1, fy1), (gx, fy0), (gx, fy1), (fx0, gy), (fx1, gy)]
for i, (x, y) in enumerate(posts):
    blk(f"fence_post{i}", 0.2, 0.2, 1.0, x, y, 0.5, LOG, "exterior/fence")
for i, z in enumerate([0.45, 0.8]):
    blk(f"fence_rail_s{i}", fx1 - fx0, 0.08, 0.1, gx, fy0, z, WOOD, "exterior/fence")
    blk(f"fence_rail_n{i}", fx1 - fx0, 0.08, 0.1, gx, fy1, z, WOOD, "exterior/fence")
    blk(f"fence_rail_w{i}", 0.08, fy1 - fy0, 0.1, fx0, gy + 0.25, z, WOOD, "exterior/fence")
    blk(f"fence_rail_e{i}", 0.08, fy1 - fy0, 0.1, fx1, gy + 0.25, z, WOOD, "exterior/fence")

# oak trees
def tree(n, x, y, h):
    g = f"exterior/tree{n}"
    blk(f"tree{n}_trunk", 1, 1, h, x, y, h / 2, LOG, g)
    blk(f"tree{n}_leaves_a", 5, 5, 2, x, y, h - 0.5, LEAF, g)
    blk(f"tree{n}_leaves_b", 3, 3, 1.5, x, y, h + 1.25, (0.22, 0.55, 0.2), g)
    blk(f"tree{n}_leaves_c", 1, 1, 1, x, y, h + 2.0, (0.25, 0.6, 0.22), g)
tree(0, -9, 6, 5)
tree(1, 9, 7, 6)
tree(2, 10, -9, 4.5)
tree(3, -11, -11, 5)
# apple on a tree
blk("apple0", 0.2, 0.2, 0.2, 7.6, 7, 5.0, (0.8, 0.1, 0.1), "exterior/tree1")
blk("apple1", 0.2, 0.2, 0.2, 10.4, 5.6, 4.7, (0.8, 0.1, 0.1), "exterior/tree1")

# pond with rim
part("pond_rim", "box(5,4,0.2) | move(8,-4,0.1) | cut(box(4,3,0.5),at=(8,-4,0.1))", COBBLE, "exterior/pond")
part("pond_water", "box(4,3,0.12) | move(8,-4,0.05)", None, "exterior/pond",
     mat='mat("pond_water",color=(0.15,0.4,0.85),alpha=0.65,roughness=0.05)')
blk("lilypad0", 0.5, 0.5, 0.02, 7.5, -3.6, 0.12, (0.2, 0.6, 0.25), "exterior/pond")
blk("lilypad1", 0.4, 0.4, 0.02, 8.6, -4.4, 0.12, (0.2, 0.6, 0.25), "exterior/pond")

# mailbox and sign
blk("sign_post", 0.12, 0.12, 1.3, 2.4, -8.0, 0.65, LOG, "exterior/props")
blk("sign_board", 0.9, 0.08, 0.5, 2.4, -8.0, 1.2, WOOD, "exterior/props")
blk("mailbox_post", 0.12, 0.12, 1.0, -2.4, -8.0, 0.5, LOG, "exterior/props")
blk("mailbox", 0.4, 0.55, 0.3, -2.4, -8.0, 1.15, (0.7, 0.15, 0.15), "exterior/props")
# firewood stack by the wall
for i in range(3):
    blk(f"firewood{i}", 1.6, 0.35, 0.35, -5.8, 1.5 + (0 if i < 2 else 0.17), 0.18 + (0.35 if i == 2 else 0), LOG, "exterior/props")
L[-3] = L[-3].replace("1.5", "1.2", 1) if False else L[-3]
blk("firewood_a", 0.35, 1.6, 0.35, -5.6, 0.0, 0.175, LOG, "exterior/props")
blk("firewood_b", 0.35, 1.6, 0.35, -5.6, 0.0, 0.525, (0.5, 0.35, 0.18), "exterior/props")

print("\n".join(L))
