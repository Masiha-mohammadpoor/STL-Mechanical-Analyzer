
import os
import csv
import matplotlib.pyplot as plt

from geometry import analyze_stl
from classifier import classify_part

from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score,
    ConfusionMatrixDisplay
)


PARTS = {
    "shaft": "Shaft",
    "stepped_shaft": "Stepped Shaft",
    "ring": "Ring",
    "flange": "Flange",
    "flat_perforated_plate": "Flat Perforated Plate",
    "coupler": "Coupler",
    "tapered_bearing_cone": "Tapered Bearing Cone"
}

LABELS = list(PARTS.values())
ALL_LABELS = LABELS + ["Unknown"]


def run_validation(output_dir="results"):

    true_labels = []
    predicted_labels = []
    results = []

    os.makedirs(output_dir, exist_ok=True)

    validation_render_dir = os.path.join(
        output_dir,
        "validation_3d_images"
    )

    os.makedirs(validation_render_dir, exist_ok=True)

    print("\n================================")
    print("CLASSIFIER VALIDATION")
    print("================================")

    for part_name, true_category in PARTS.items():

        for version in range(1, 4):

            file_path = os.path.join(
                "validation_parts",
                f"{part_name}_v{version}.stl"
            )

            if not os.path.exists(file_path):
                print("\nFile not found:", file_path)
                continue

            try:
                features = analyze_stl(
                    file_path,
                    output_dir=validation_render_dir
                )

                prediction = classify_part(features)

                predicted_category = prediction["category"]
                confidence = prediction["confidence"]

                true_labels.append(true_category)
                predicted_labels.append(predicted_category)

                correct = true_category == predicted_category

                results.append([
                    file_path,
                    true_category,
                    predicted_category,
                    confidence,
                    correct
                ])

                print("\n------------------------------")
                print("File:", file_path)
                print("Actual:", true_category)
                print("Predicted:", predicted_category)
                print("Confidence:", confidence)
                print("Result:", "PASS" if correct else "FAIL")

            except Exception as error:
                print("\nERROR:", file_path)
                print("Reason:", error)

    if not true_labels:
        print("\nNo samples were successfully analyzed!")
        return None

    accuracy = accuracy_score(
        true_labels,
        predicted_labels
    )

    correct_count = sum(
        a == b
        for a, b in zip(true_labels, predicted_labels)
    )

    report = classification_report(
        true_labels,
        predicted_labels,
        labels=ALL_LABELS,
        zero_division=0
    )

    print("\n================================")
    print("VALIDATION SUMMARY")
    print("================================")

    print("Successfully analyzed:", len(true_labels))
    print("Correct predictions:", correct_count)
    print("Incorrect predictions:", len(true_labels) - correct_count)
    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nCLASSIFICATION REPORT")
    print(report)

    matrix = confusion_matrix(
        true_labels,
        predicted_labels,
        labels=ALL_LABELS
    )

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=ALL_LABELS
    )

    fig, ax = plt.subplots(figsize=(12, 10))

    display.plot(
        ax=ax,
        cmap="Blues",
        xticks_rotation=45,
        values_format="d"
    )

    plt.title("STL Classifier Confusion Matrix")
    plt.tight_layout()

    confusion_path = os.path.join(
        output_dir,
        "confusion_matrix.png"
    )

    plt.savefig(
        confusion_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    csv_path = os.path.join(
        output_dir,
        "validation_results.csv"
    )

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "File",
            "Actual Category",
            "Predicted Category",
            "Confidence",
            "Correct"
        ])

        writer.writerows(results)

    print("\n================================")
    print("VALIDATION FILES SAVED")
    print("================================")

    print("Confusion Matrix:", confusion_path)
    print("Detailed Results:", csv_path)

    print("\nValidation completed successfully!")

    return {
        "total_samples": len(true_labels),
        "correct_predictions": correct_count,
        "incorrect_predictions": len(true_labels) - correct_count,
        "accuracy": accuracy,
        "accuracy_percent": round(accuracy * 100, 2),
        "classification_report": report,
        "confusion_matrix": confusion_path,
        "validation_csv": csv_path
    }


def main():
    run_validation(output_dir="results")


if __name__ == "__main__":
    main()
