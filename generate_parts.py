
import trimesh
import numpy as np
import os

os.makedirs("test_parts", exist_ok=True)


# 1. Simple Shaft
shaft = trimesh.creation.cylinder(
    radius=10,
    height=80,
    sections=64
)
shaft.export("test_parts/shaft.stl")


# 2. Stepped Shaft
profile = np.array([
    [0, 0],
    [10, 0],
    [10, 30],
    [6, 30],
    [6, 60],
    [10, 60],
    [10, 80],
    [0, 80],
    [0, 0]
])

stepped_shaft = trimesh.creation.revolve(
    profile, sections=64
)

rotation = trimesh.transformations.rotation_matrix(
    np.pi / 2, [1, 0, 0]
)
stepped_shaft.apply_transform(rotation)
stepped_shaft.export("test_parts/stepped_shaft.stl")


# 3. Ring
ring = trimesh.creation.annulus(
    r_min=5,
    r_max=15,
    height=10,
    sections=64
)
ring.export("test_parts/ring.stl")


# 4. Flange
flange_profile = np.array([
    [5, 0],
    [20, 0],
    [20, 6],
    [10, 6],
    [10, 16],
    [5, 16],
    [5, 0]
])

flange = trimesh.creation.revolve(
    flange_profile, sections=64
)
flange.export("test_parts/flange.stl")


# 5. Flat Perforated Plate
plate = trimesh.creation.box(
    extents=[60, 60, 5]
)

holes = []

for x, y in [
    (-15, -15),
    (-15, 15),
    (15, -15),
    (15, 15)
]:
    hole = trimesh.creation.cylinder(
        radius=5,
        height=10,
        sections=48
    )
    hole.apply_translation([x, y, 0])
    holes.append(hole)

plate = trimesh.boolean.difference(
    [plate] + holes,
    engine="manifold"
)

plate.export("test_parts/flat_perforated_plate.stl")


# 6. Coupler
coupler_profile = np.array([
    [6, 0],
    [12, 0],
    [12, 40],
    [6, 40],
    [6, 0]
])

coupler = trimesh.creation.revolve(
    coupler_profile, sections=64
)
coupler.export("test_parts/coupler.stl")


# 7. Tapered Bearing Cone
cone_profile = np.array([
    [8, 0],
    [18, 0],
    [12, 25],
    [7, 25],
    [8, 0]
])

bearing_cone = trimesh.creation.revolve(
    cone_profile, sections=64
)
bearing_cone.export("test_parts/tapered_bearing_cone.stl")


print("All 7 STL test parts generated successfully!")
