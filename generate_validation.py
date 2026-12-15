
import os
import trimesh
import numpy as np


os.makedirs("validation_parts", exist_ok=True)

parts = [
    "shaft",
    "stepped_shaft",
    "ring",
    "flange",
    "flat_perforated_plate",
    "coupler",
    "tapered_bearing_cone"
]

for part_name in parts:

    source_path = f"test_parts/{part_name}.stl"

    original = trimesh.load(source_path, force="mesh")

    # نسخه اول: چرخش حول محور Z
    variant_1 = original.copy()

    rotation_1 = trimesh.transformations.rotation_matrix(
        np.radians(45),
        [0, 0, 1]
    )

    variant_1.apply_transform(rotation_1)

    # نسخه دوم: چرخش حول دو محور و انتقال
    variant_2 = original.copy()

    rotation_2 = trimesh.transformations.rotation_matrix(
        np.radians(60),
        [1, 0, 0]
    )

    rotation_3 = trimesh.transformations.rotation_matrix(
        np.radians(30),
        [0, 1, 0]
    )

    variant_2.apply_transform(rotation_2)
    variant_2.apply_transform(rotation_3)
    variant_2.apply_translation([25, -15, 40])

    # ذخیره سه نسخه
    original.export(
        f"validation_parts/{part_name}_v1.stl"
    )

    variant_1.export(
        f"validation_parts/{part_name}_v2.stl"
    )

    variant_2.export(
        f"validation_parts/{part_name}_v3.stl"
    )

    print("Generated variants for:", part_name)

print("\nAll 21 validation STL files generated!")
