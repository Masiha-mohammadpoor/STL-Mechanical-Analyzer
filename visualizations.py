
import os
import json
import matplotlib.pyplot as plt


def create_visualizations(
    json_path="results/features.json",
    output_dir="results"
):

    images_dir = os.path.join(output_dir, "images")
    os.makedirs(images_dir, exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    for part in data["parts"]:

        name = part["file_name"].replace(".stl", "")
        geometry = part["geometry"]
        stock = part["stock_analysis"]

        # 1. Radial Profile
        profile = geometry["radial_profile_mm"]

        positions = []
        radii = []

        for section in profile:

            if section is not None:
                positions.append(section["position_mm"])
                radii.append(section["max_radius_mm"])

        plt.figure(figsize=(8, 5))

        plt.plot(
            positions,
            radii,
            marker="o",
            linewidth=2
        )

        plt.title(f"Radial Profile - {name}")
        plt.xlabel("Position (mm)")
        plt.ylabel("Outer Radius (mm)")
        plt.grid(True)

        plt.tight_layout()

        plt.savefig(
            os.path.join(
                images_dir,
                name + "_radial_profile.png"
            ),
            dpi=150
        )

        plt.close()

        # 2. Stock Comparison
        part_volume = stock["part_volume_mm3"]
        stock_volume = stock["stock_volume_mm3"]

        plt.figure(figsize=(7, 5))

        plt.bar(
            ["Final Part", "Raw Stock"],
            [part_volume, stock_volume]
        )

        plt.title(f"Stock Comparison - {name}")
        plt.ylabel("Volume (mm3)")
        plt.grid(axis="y", alpha=0.3)

        plt.tight_layout()

        plt.savefig(
            os.path.join(
                images_dir,
                name + "_stock_comparison.png"
            ),
            dpi=150
        )

        plt.close()

        print("Charts created for:", name)

    print("\nAll visualizations generated successfully!")


if __name__ == "__main__":

    create_visualizations()
