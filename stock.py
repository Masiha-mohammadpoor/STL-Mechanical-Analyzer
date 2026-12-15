
import math


def calculate_stock(features, classification, allowance=2.0,
                    density_kg_m3=7850):

    category = classification["category"]
    part_volume = features["volume_mm3"]

    if part_volume is None or part_volume <= 0:
        raise ValueError("Invalid part volume")

    dimensions = features["dimensions_mm"]

    # محاسبه حجم ماده اولیه
    if category == "Flat Perforated Plate":

        stock_x = dimensions["X"] + 2 * allowance
        stock_y = dimensions["Y"] + 2 * allowance
        stock_z = dimensions["Z"] + 2 * allowance

        stock_volume = stock_x * stock_y * stock_z

        stock_dimensions = {
            "X": stock_x,
            "Y": stock_y,
            "Z": stock_z
        }

        stock_type = "Rectangular Block"

    else:

        diameter = features["approx_diameter_mm"]
        length = features["approx_length_mm"]

        stock_diameter = diameter + 2 * allowance
        stock_length = length + 2 * allowance

        radius = stock_diameter / 2

        stock_volume = math.pi * radius**2 * stock_length

        stock_dimensions = {
            "diameter": stock_diameter,
            "length": stock_length
        }

        stock_type = "Solid Cylinder"

    # محاسبات پرت
    removed_volume = stock_volume - part_volume

    removed_percentage = (
        removed_volume / stock_volume
    ) * 100

    buy_to_fly = stock_volume / part_volume

    # محاسبه جرم با چگالی فولاد
    part_mass_kg = (
        part_volume * density_kg_m3 / 1_000_000_000
    )

    stock_mass_kg = (
        stock_volume * density_kg_m3 / 1_000_000_000
    )

    removed_mass_kg = (
        removed_volume * density_kg_m3 / 1_000_000_000
    )

    return {
        "stock_type": stock_type,
        "stock_dimensions_mm": stock_dimensions,
        "stock_volume_mm3": stock_volume,
        "part_volume_mm3": part_volume,
        "removed_volume_mm3": removed_volume,
        "removed_percentage": removed_percentage,
        "buy_to_fly_ratio": buy_to_fly,
        "material": "Steel",
        "density_kg_m3": density_kg_m3,
        "part_mass_kg": part_mass_kg,
        "stock_mass_kg": stock_mass_kg,
        "removed_mass_kg": removed_mass_kg
    }
