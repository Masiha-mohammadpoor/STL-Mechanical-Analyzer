
import numpy as np


def classify_part(features):

    profile = [
        item for item in features["radial_profile_mm"]
        if item is not None
    ]

    if len(profile) < 5:
        return {
            "category": "Unknown",
            "confidence": 0.0,
            "reason": "Insufficient cross-section data"
        }

    contour_counts = [
        item["contour_count"] for item in profile
    ]

    median_contours = np.median(contour_counts)

    if median_contours >= 3:
        return {
            "category": "Flat Perforated Plate",
            "confidence": 0.95,
            "reason": "Three or more contours detected"
        }

    has_hole = features["possible_axial_hole"]

    radii = np.array([
        item["max_radius_mm"] for item in profile
    ])

    average_radius = np.mean(radii)

    if average_radius <= 0:
        return {
            "category": "Unknown",
            "confidence": 0.0,
            "reason": "Invalid radial measurements"
        }

    radius_range = np.ptp(radii)
    normalized_range = radius_range / average_radius

    length_ratio = features["length_diameter_ratio"]

    differences = np.abs(np.diff(radii))

    max_difference = (
        np.max(differences)
        if len(differences) else 0
    )

    # Hollow parts
    if has_hole:

        if max_difference > average_radius * 0.25:
            return {
                "category": "Flange",
                "confidence": 0.93,
                "reason": "Sudden radial step detected"
            }

        if normalized_range < 0.08 and length_ratio < 0.50:
            return {
                "category": "Ring",
                "confidence": 0.93,
                "reason": "Short hollow part with constant outer radius"
            }

        if normalized_range > 0.10:

            x = np.arange(len(radii))

            coefficients = np.polyfit(x, radii, 1)
            predicted = np.polyval(coefficients, x)

            ss_res = np.sum((radii - predicted) ** 2)
            ss_tot = np.sum((radii - average_radius) ** 2)

            trend_score = (
                1 - ss_res / ss_tot
                if ss_tot > 0 else 0
            )

            if trend_score > 0.90:
                return {
                    "category": "Tapered Bearing Cone",
                    "confidence": 0.92,
                    "reason": "Continuous radial taper detected"
                }

        return {
            "category": "Coupler",
            "confidence": 0.92,
            "reason": "Long hollow cylindrical geometry"
        }

    # Unknown solid shapes
    if length_ratio < 1.5:
        return {
            "category": "Unknown",
            "confidence": 0.85,
            "reason": "Solid geometry does not have sufficient axial elongation"
        }

    # Solid parts
    if normalized_range > 0.15:
        return {
            "category": "Stepped Shaft",
            "confidence": 0.90,
            "reason": "Significant radius changes along the axis"
        }

    return {
        "category": "Shaft",
        "confidence": 0.90,
        "reason": "Nearly constant radius along the main axis"
    }
