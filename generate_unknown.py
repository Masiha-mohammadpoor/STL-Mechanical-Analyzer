
import trimesh
import os

OUTPUT_DIR = "unknown_parts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 1. Solid Sphere
sphere = trimesh.creation.icosphere(
    subdivisions=3,
    radius=20
)

sphere.export(
    os.path.join(OUTPUT_DIR, "unknown_sphere.stl")
)

# 2. Solid Cube
cube = trimesh.creation.box(
    extents=[40, 40, 40]
)

cube.export(
    os.path.join(OUTPUT_DIR, "unknown_cube.stl")
)

print("Unknown test parts generated successfully!")
print(f"Output directory: {OUTPUT_DIR}")
print("1. unknown_sphere.stl")
print("2. unknown_cube.stl")
