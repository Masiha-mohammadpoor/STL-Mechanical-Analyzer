
from geometry import analyze_stl
from classifier import classify_part
from stock import calculate_stock

test_files = [
    "test_parts/shaft.stl",
    "test_parts/stepped_shaft.stl",
    "test_parts/ring.stl",
    "test_parts/flange.stl",
    "test_parts/flat_perforated_plate.stl",
    "test_parts/coupler.stl",
    "test_parts/tapered_bearing_cone.stl"
]

for file_path in test_files:

    features = analyze_stl(file_path)

    classification = classify_part(features)

    stock = calculate_stock(features, classification)

    print("\n==============================")
    print("File:", file_path)
    print("Category:", classification["category"])

    print("\n--- Stock Information ---")
    print("Stock Type:", stock["stock_type"])
    print("Stock Volume:", round(stock["stock_volume_mm3"], 2), "mm3")
    print("Part Volume:", round(stock["part_volume_mm3"], 2), "mm3")

    print("\n--- Material Waste ---")
    print("Removed Volume:", round(stock["removed_volume_mm3"], 2), "mm3")
    print("Removed Percentage:", round(stock["removed_percentage"], 2), "%")
    print("Buy-to-Fly Ratio:", round(stock["buy_to_fly_ratio"], 2))

    print("\n--- Mass Calculation ---")
    print("Material:", stock["material"])
    print("Density:", stock["density_kg_m3"], "kg/m3")
    print("Part Mass:", round(stock["part_mass_kg"], 3), "kg")
    print("Stock Mass:", round(stock["stock_mass_kg"], 3), "kg")
    print("Removed Mass:", round(stock["removed_mass_kg"], 3), "kg")

print("\nAll stock calculations completed!")
