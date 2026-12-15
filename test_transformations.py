
import os
import numpy as np
import trimesh

from geometry import analyze_stl
from classifier import classify_part


TEST_FILES = [
    ("test_parts/shaft.stl", "Shaft"),
    ("test_parts/stepped_shaft.stl", "Stepped Shaft"),
    ("test_parts/ring.stl", "Ring"),
    ("test_parts/flange.stl", "Flange"),
    ("test_parts/flat_perforated_plate.stl", "Flat Perforated Plate"),
    ("test_parts/coupler.stl", "Coupler"),
    ("test_parts/tapered_bearing_cone.stl", "Tapered Bearing Cone")
]

OUTPUT_DIR = "transformation_test_parts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# چرخش حول سه محور
rotation_x = trimesh.transformations.rotation_matrix(
    np.radians(35), [1, 0, 0]
)

rotation_y = trimesh.transformations.rotation_matrix(
    np.radians(50), [0, 1, 0]
)

rotation_z = trimesh.transformations.rotation_matrix(
    np.radians(25), [0, 0, 1]
)

rotation = rotation_z @ rotation_y @ rotation_x

# انتقال در فضای سه‌بعدی
translation = np.eye(4)
translation[:3, 3] = [120, -75, 40]

# تبدیل ترکیبی
transformation = translation @ rotation

correct = 0
total = 0

print("\n================================")
print("ROTATION AND TRANSLATION TEST")
print("================================")

for file_path, expected_category in TEST_FILES:

    mesh = trimesh.load(file_path, force="mesh")

    mesh.apply_transform(transformation)

    transformed_name = os.path.basename(file_path)
    transformed_path = os.path.join(
        OUTPUT_DIR, transformed_name
    )

    mesh.export(transformed_path)

    features = analyze_stl(
        transformed_path,
        output_dir="results/transformation_test"
    )

    result = classify_part(features)

    predicted = result["category"]

    total += 1

    print("\n------------------------------")
    print("File:", transformed_name)
    print("Expected:", expected_category)
    print("Predicted:", predicted)
    print("Confidence:", result["confidence"])

    if predicted == expected_category:
        print("Result: PASS")
        correct += 1
    else:
        print("Result: FAIL")

print("\n================================")
print("TRANSFORMATION TEST SUMMARY")
print("================================")
print("Total:", total)
print("Correct:", correct)
print("Incorrect:", total - correct)
print("Accuracy: {:.2f}%".format(correct / total * 100))
