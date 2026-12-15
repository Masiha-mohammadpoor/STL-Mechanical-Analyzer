
from geometry import analyze_stl
from classifier import classify_part


files = [
    ("test_parts/shaft.stl", "Shaft"),
    ("test_parts/stepped_shaft.stl", "Stepped Shaft"),
    ("test_parts/ring.stl", "Ring"),
    ("test_parts/flange.stl", "Flange"),
    ("test_parts/flat_perforated_plate.stl", "Flat Perforated Plate"),
    ("test_parts/coupler.stl", "Coupler"),
    ("test_parts/tapered_bearing_cone.stl", "Tapered Bearing Cone"),

    ("unknown_parts/unknown_cube.stl", "Unknown"),
    ("unknown_parts/unknown_sphere.stl", "Unknown")
]

correct_count = 0
total_count = len(files)

for file_path, expected_category in files:

    print("\n==============================")
    print("File:", file_path)

    features = analyze_stl(file_path)
    result = classify_part(features)

    predicted_category = result["category"]

    print("Expected:", expected_category)
    print("Predicted:", predicted_category)
    print("Confidence:", result["confidence"])
    print("Reason:", result["reason"])

    if predicted_category == expected_category:
        print("Result: PASS")
        correct_count += 1
    else:
        print("Result: FAIL")

print("\n==============================")
print("FINAL TEST SUMMARY")
print("==============================")
print("Total:", total_count)
print("Correct:", correct_count)
print("Incorrect:", total_count - correct_count)

accuracy = correct_count / total_count * 100

print("Accuracy: {:.2f}%".format(accuracy))
