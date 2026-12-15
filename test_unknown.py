
from geometry import analyze_stl
from classifier import classify_part

files = [
    "unknown_parts/unknown_sphere.stl",
    "unknown_parts/unknown_cube.stl"
]

for file_path in files:
    print("\n" + "=" * 50)
    print("File:", file_path)

    try:
        features = analyze_stl(file_path)
        result = classify_part(features)

        print("Category:", result["category"])
        print("Confidence:", result["confidence"])
        print("Reason:", result["reason"])

        print("\nGeometry:")
        print("Dimensions:", features["dimensions_mm"])
        print("Length/Diameter Ratio:",
              features["length_diameter_ratio"])
        print("Possible Axial Hole:",
              features["possible_axial_hole"])

    except Exception as error:
        print("ERROR:", error)

    print("=" * 50)
