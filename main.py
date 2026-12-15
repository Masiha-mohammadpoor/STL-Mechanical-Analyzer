
import os
import json
import argparse
from datetime import datetime

from geometry import analyze_stl
from classifier import classify_part
from stock import calculate_stock

from visualizations import create_visualizations
from reports import (
    create_main_report,
    create_calculation_report
)
from presentation import create_presentation
from validate_classifier import run_validation


# =================================
# Demo STL Files
# =================================

TEST_FILES = [
    "test_parts/shaft.stl",
    "test_parts/stepped_shaft.stl",
    "test_parts/ring.stl",
    "test_parts/flange.stl",
    "test_parts/flat_perforated_plate.stl",
    "test_parts/coupler.stl",
    "test_parts/tapered_bearing_cone.stl"
]


# =================================
# Evaluate Analysis Conditions
# =================================

def evaluate_conditions(features, classification):

    conditions = {}
    warnings = []

    mesh_closed = features["is_closed"]

    conditions["mesh_closed"] = {
        "value": mesh_closed,
        "status": "passed" if mesh_closed else "failed"
    }

    if not mesh_closed:
        warnings.append(
            "Mesh is not closed. Geometry may be incomplete."
        )

    volume = features["volume_mm3"]

    volume_valid = (
        volume is not None and volume > 0
    )

    conditions["volume_valid"] = {
        "value": volume_valid,
        "status": "passed" if volume_valid else "failed"
    }

    if not volume_valid:
        warnings.append(
            "Volume is invalid or unavailable."
        )

    axial_hole = features["possible_axial_hole"]

    conditions["axial_hole_detected"] = {
        "value": axial_hole,
        "status": "detected" if axial_hole else "not_detected"
    }

    category = classification["category"]
    recognized = category != "Unknown"

    conditions["classification_recognized"] = {
        "value": recognized,
        "status": "passed" if recognized else "failed"
    }

    if not recognized:
        warnings.append(
            "Part does not match the seven supported categories."
        )

    confidence = classification["confidence"]
    confidence_acceptable = confidence >= 0.70

    conditions["confidence_acceptable"] = {
        "value": confidence_acceptable,
        "status": "passed" if confidence_acceptable else "failed"
    }

    if not confidence_acceptable:
        warnings.append(
            "Classification confidence is low."
        )

    critical_conditions = (
        mesh_closed
        and volume_valid
        and recognized
        and confidence_acceptable
    )

    status = (
        "Completed with warnings"
        if critical_conditions and warnings
        else "Completed"
        if critical_conditions
        else "Needs review"
    )

    return {
        "status": status,
        "conditions": conditions,
        "warnings": warnings
    }


# =================================
# Analyze One STL File
# =================================

def analyze_part(file_path, output_dir):

    print("\nAnalyzing:", file_path)

    features = analyze_stl(
        file_path,
        output_dir=output_dir
    )

    classification = classify_part(features)

    evaluation = evaluate_conditions(
        features,
        classification
    )

    stock = calculate_stock(
        features,
        classification
    )

    result = {
        "file_name": os.path.basename(file_path),
        "geometry": features,
        "classification": classification,
        "conditions": evaluation["conditions"],
        "warnings": evaluation["warnings"],
        "analysis_status": evaluation["status"],
        "stock_analysis": stock
    }

    return result


# =================================
# Select Input Files
# =================================

def select_input_files():

    print("\n================================")
    print("STL MECHANICAL PART ANALYSIS")
    print("================================")

    print("\nSelect an option:")
    print("1. Analyze your own STL file")
    print("2. Run project demo with test files")

    choice = input("\nEnter your choice (1 or 2): ").strip()

    if choice == "1":

        print("\nEnter the path of your STL file.")
        print("Example: test_parts/shaft.stl")
        print("You can also drag and drop the file here.")

        file_path = input("\nSTL file path: ").strip()

        # Remove quotation marks added by drag and drop
        file_path = file_path.strip('"').strip("'")

        if not file_path:
            raise ValueError("No file path was entered.")

        return [file_path], False

    elif choice == "2":

        return TEST_FILES, True

    else:

        raise ValueError("Invalid choice. Please select 1 or 2.")


# =================================
# Create Output Directory
# =================================

def create_run_directory():

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    run_dir = os.path.join(
        "results",
        f"Run_{timestamp}"
    )

    os.makedirs(
        os.path.join(run_dir, "images"),
        exist_ok=True
    )

    os.makedirs(
        os.path.join(run_dir, "3d_images"),
        exist_ok=True
    )

    return run_dir


# =================================
# Main Project
# =================================

def main(file_paths=None, run_demo=False):

    if file_paths is None:
        file_paths, run_demo = select_input_files()

    if not file_paths:
        print("\nNo STL files selected.")
        return

    # Validate input files

    valid_files = []

    for file_path in file_paths:

        if not os.path.isfile(file_path):

            print("\nFile not found:", file_path)
            continue

        if not file_path.lower().endswith(".stl"):

            print("\nInvalid file format:", file_path)
            print("Only STL files are supported.")
            continue

        valid_files.append(file_path)

    if not valid_files:

        print("\nNo valid STL files were provided.")
        return

    run_dir = create_run_directory()

    print("\nOutput directory:", os.path.abspath(run_dir))

    # ---------------------------------
    # Analyze STL Files
    # ---------------------------------

    results = []

    for file_path in valid_files:

        try:

            result = analyze_part(
                file_path,
                run_dir
            )

            results.append(result)

            print("\n--------------------------------")
            print("File:", result["file_name"])
            print(
                "Category:",
                result["classification"]["category"]
            )
            print(
                "Confidence:",
                result["classification"]["confidence"]
            )
            print(
                "Status:",
                result["analysis_status"]
            )
            print(
                "Warnings:",
                len(result["warnings"])
            )

            part_mass = result["stock_analysis"].get(
                "part_mass_kg"
            )

            if part_mass is not None:

                print(
                    "Part Mass:",
                    round(part_mass, 3),
                    "kg"
                )

        except Exception as error:

            print("\nError analyzing:", file_path)
            print("Reason:", error)

    if not results:

        print("\nNo STL files were successfully analyzed.")
        return

    # ---------------------------------
    # Prepare JSON Output
    # ---------------------------------

    output = {
        "project": "STL Mechanical Part Analysis",
        "project_name": "STL Mechanical Part Analysis",
        "material": "Steel",
        "density_kg_m3": 7850,
        "generated_at": datetime.now().isoformat(),
        "total_parts": len(results),
        "parts": results
    }

    json_path = os.path.join(
        run_dir,
        "features.json"
    )

    with open(
        json_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nJSON created successfully!")

    # ---------------------------------
    # Validation
    # ---------------------------------

    validation_results = None

    if run_demo:

        print("\nStarting classifier validation...")

        validation_results = run_validation(
            output_dir=run_dir
        )

        if validation_results is not None:

            print(
                "\nValidation Accuracy:",
                validation_results["accuracy_percent"],
                "%"
            )

        else:

            print(
                "\nWARNING: Classifier validation "
                "produced no results."
            )

    else:

        print(
            "\nClassifier validation skipped."
        )
        print(
            "Validation is only performed in demo mode."
        )

    # ---------------------------------
    # Generate Visualizations
    # ---------------------------------

    print("\nGenerating visualizations...")

    create_visualizations(
        json_path=json_path,
        output_dir=run_dir
    )

    # ---------------------------------
    # Generate Word Reports
    # ---------------------------------

    print("\nGenerating Word reports...")

    create_main_report(
        output,
        output_dir=run_dir,
        validation_results=validation_results
    )

    create_calculation_report(
        output,
        output_dir=run_dir
    )

    # ---------------------------------
    # Generate PowerPoint
    # ---------------------------------

    print("\nGenerating PowerPoint...")

    create_presentation(
        output,
        output_dir=run_dir,
        validation_results=validation_results
    )

    # ---------------------------------
    # Final Summary
    # ---------------------------------

    print("\n================================")
    print("PROJECT COMPLETED SUCCESSFULLY!")
    print("================================")

    print("Analyzed parts:", len(results))

    if validation_results is not None:

        print(
            "Validation Accuracy:",
            validation_results["accuracy_percent"],
            "%"
        )

        print(
            "Validation Samples:",
            validation_results["total_samples"]
        )

    print("\nGenerated files:")
    print("1. features.json")
    print("2. 01_Report.docx")
    print("3. 02_Presentation.pptx")
    print("4. 03_Calculation_Steps.docx")
    print("5. images/")
    print("6. 3d_images/")

    if run_demo:

        print("7. validation_results.csv")
        print("8. confusion_matrix.png")
        print("9. validation_3d_images/")

    print("\nAll outputs saved in:")
    print(os.path.abspath(run_dir))

    print("\n================================")


# =================================
# Command Line Entry Point
# =================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="STL Mechanical Part Analysis"
    )

    parser.add_argument(
        "files",
        nargs="*",
        help="Path to one or more STL files"
    )

    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the project using the built-in test files"
    )

    args = parser.parse_args()

    try:

        if args.demo and args.files:

            parser.error(
                "Do not provide STL files together with --demo."
            )

        if args.demo:

            main(
                file_paths=TEST_FILES,
                run_demo=True
            )

        elif args.files:

            main(
                file_paths=args.files,
                run_demo=False
            )

        else:

            main()

    except KeyboardInterrupt:

        print("\n\nOperation cancelled by user.")

    except Exception as error:

        print("\nPROJECT ERROR:")
        print(error)
