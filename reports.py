
import os
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT


# ---------------------------------
# ابزارهای کمکی
# ---------------------------------

def add_title(document, text):

    paragraph = document.add_heading(text, level=1)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_table(document, rows):

    table = document.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for row_data in rows:
        cells = table.add_row().cells
        cells[0].text = str(row_data[0])
        cells[1].text = str(row_data[1])

    return table


def add_image_if_exists(document, path, title):

    if path and os.path.exists(path):

        document.add_heading(title, level=2)
        document.add_picture(path, width=Inches(5.5))

    else:

        document.add_paragraph(
            f"Image not available: {os.path.basename(path) if path else 'N/A'}"
        )


def format_number(value, digits=3):

    if value is None:
        return "N/A"

    if isinstance(value, (int, float)):
        return f"{value:,.{digits}f}"

    return str(value)


# ---------------------------------
# بخش اعتبارسنجی طبقه‌بند
# ---------------------------------

def add_validation_section(document, validation_results):

    document.add_heading(
        "3. Classifier Validation Results",
        level=1
    )

    if not validation_results:

        document.add_paragraph(
            "Validation results are not available."
        )
        return

    total = validation_results.get("total_samples", 0)
    correct = validation_results.get("correct_predictions", 0)
    incorrect = validation_results.get("incorrect_predictions", 0)
    accuracy = validation_results.get("accuracy_percent", 0)

    add_table(document, [
        ["Total Validation Samples", total],
        ["Correct Predictions", correct],
        ["Incorrect Predictions", incorrect],
        ["Classification Accuracy", f"{accuracy}%"]
    ])

    document.add_heading(
        "Classification Report",
        level=2
    )

    report = validation_results.get(
        "classification_report",
        "Not available"
    )

    paragraph = document.add_paragraph()
    run = paragraph.add_run(report)
    run.font.name = "Courier New"
    run.font.size = Pt(8)

    confusion_path = validation_results.get("confusion_matrix")

    add_image_if_exists(
        document,
        confusion_path,
        "Confusion Matrix"
    )

    document.add_heading(
        "Validation Method and Limitations",
        level=2
    )

    document.add_paragraph(
        "The classifier was evaluated using 21 generated STL validation "
        "samples, consisting of three samples for each of the seven "
        "supported mechanical part categories."
    )

    document.add_paragraph(
        f"The system correctly classified {correct} out of {total} "
        f"samples, achieving an accuracy of {accuracy}% on this dataset."
    )

    document.add_paragraph(
        "These results demonstrate performance on the current validation "
        "dataset and do not guarantee identical accuracy on arbitrary "
        "real-world STL models. Unknown-category detection was evaluated "
        "separately and is not included in the 21-sample validation accuracy."
    )


# ---------------------------------
# گزارش اصلی پروژه
# ---------------------------------

def create_main_report(
    data,
    output_dir="results",
    validation_results=None
):

    os.makedirs(output_dir, exist_ok=True)

    images_dir = os.path.join(output_dir, "images")
    renders_dir = os.path.join(output_dir, "3d_images")

    document = Document()

    styles = document.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10)

    add_title(
        document,
        "Automatic Mechanical Part Analysis and Classification"
    )

    document.add_paragraph(
        "STL-Based Geometric Analysis, Classification and Stock Estimation"
    )

    # Project Information
    document.add_heading("1. Project Information", level=1)

    add_table(document, [
        ["Project", data.get("project_name", "STL Mechanical Part Analysis")],
        ["Material", data.get("material", "Steel")],
        ["Density (kg/m3)", data.get("density_kg_m3", "N/A")],
        ["Generated At", data.get("generated_at", "N/A")],
        ["Total Parts", data.get("total_parts", len(data.get("parts", [])))]
    ])

    # Analysis Results
    document.add_heading("2. Analysis Results", level=1)

    for index, part in enumerate(data.get("parts", []), start=1):

        geometry = part.get("geometry", {})
        classification = part.get("classification", {})
        conditions = part.get("conditions", {})
        stock = part.get("stock_analysis", {})

        name = part.get("file_name", f"Part {index}")
        category = classification.get("category", "Unknown")
        confidence = classification.get("confidence", 0)

        document.add_heading(
            f"2.{index} {name}",
            level=2
        )

        # Classification
        document.add_heading("Classification", level=3)

        add_table(document, [
            ["Category", category],
            ["Confidence", format_number(confidence)],
            ["Analysis Status", part.get("analysis_status", "N/A")]
        ])

        # Geometric Properties
        document.add_heading("Geometric Properties", level=3)

        dimensions = geometry.get("dimensions_mm", {})
        center = geometry.get("center_of_mass_mm")

        geometry_rows = [
            ["Mesh Closed", geometry.get("is_closed", "N/A")],
            ["X Dimension (mm)", format_number(dimensions.get("X"))],
            ["Y Dimension (mm)", format_number(dimensions.get("Y"))],
            ["Z Dimension (mm)", format_number(dimensions.get("Z"))],
            ["Surface Area (mm2)", format_number(geometry.get("surface_area_mm2"))],
            ["Volume (mm3)", format_number(geometry.get("volume_mm3"))],
            ["Main Axis", geometry.get("main_axis", "N/A")],
            ["Approximate Length (mm)", format_number(geometry.get("approx_length_mm"))],
            ["Approximate Diameter (mm)", format_number(geometry.get("approx_diameter_mm"))],
            ["Length / Diameter Ratio", format_number(geometry.get("length_diameter_ratio"))],
            ["Possible Axial Hole", geometry.get("possible_axial_hole", "N/A")]
        ]

        if center is not None:

            geometry_rows.extend([
                ["Center of Mass X (mm)", format_number(center[0])],
                ["Center of Mass Y (mm)", format_number(center[1])],
                ["Center of Mass Z (mm)", format_number(center[2])]
            ])

        add_table(document, geometry_rows)

        # Stock and Material Analysis
        document.add_heading(
            "Stock and Material Analysis",
            level=3
        )

        stock_rows = [
            ["Stock Type", stock.get("stock_type", "N/A")],
            ["Stock Dimensions (mm)", str(stock.get("stock_dimensions_mm", "N/A"))],
            ["Stock Volume (mm3)", format_number(stock.get("stock_volume_mm3"))],
            ["Part Volume (mm3)", format_number(stock.get("part_volume_mm3"))],
            ["Removed Volume (mm3)", format_number(stock.get("removed_volume_mm3"))],
            ["Removed Material (%)", format_number(stock.get("removed_percentage"))],
            ["Buy-to-Fly Ratio", format_number(stock.get("buy_to_fly_ratio"))],
            ["Material", stock.get("material", "N/A")],
            ["Density (kg/m3)", format_number(stock.get("density_kg_m3"))],
            ["Part Mass (kg)", format_number(stock.get("part_mass_kg"))],
            ["Stock Mass (kg)", format_number(stock.get("stock_mass_kg"))],
            ["Removed Mass (kg)", format_number(stock.get("removed_mass_kg"))]
        ]

        add_table(document, stock_rows)

        # Conditions
        document.add_heading("Analysis Conditions", level=3)

        if conditions:

            condition_rows = []

            for condition_name, condition_data in conditions.items():

                if isinstance(condition_data, dict):

                    value = condition_data.get(
                        "status",
                        condition_data.get("value", str(condition_data))
                    )

                    condition_rows.append([
                        condition_name,
                        value
                    ])

                else:

                    condition_rows.append([
                        condition_name,
                        str(condition_data)
                    ])

            add_table(document, condition_rows)

        else:

            document.add_paragraph("No condition data available.")

        # Warnings
        document.add_heading("Warnings", level=3)

        warnings = part.get("warnings", [])

        if warnings:

            for warning in warnings:

                document.add_paragraph(
                    str(warning),
                    style="List Bullet"
                )

        else:

            document.add_paragraph("No warnings.")

        # Visualizations
        document.add_heading("Visual Results", level=3)

        base_name = os.path.splitext(name)[0]

        add_image_if_exists(
            document,
            os.path.join(
                images_dir,
                base_name + "_radial_profile.png"
            ),
            "Radial Profile"
        )

        add_image_if_exists(
            document,
            os.path.join(
                images_dir,
                base_name + "_stock_comparison.png"
            ),
            "Stock Volume Comparison"
        )

        add_image_if_exists(
            document,
            os.path.join(
                renders_dir,
                base_name + "_3d.png"
            ),
            "3D Model Render"
        )

    # Validation Results
    add_validation_section(
        document,
        validation_results
    )

    # Conclusion
    document.add_heading("4. Conclusion", level=1)

    document.add_paragraph(
        "The system analyzes STL files, extracts geometric properties, "
        "classifies mechanical parts into predefined categories, and "
        "estimates raw stock requirements and material removal."
    )

    document.add_paragraph(
        "The classification method is based on geometric features and "
        "rule-based decision logic. Results should be reviewed when "
        "warnings or low-confidence predictions are reported."
    )

    output_path = os.path.join(
        output_dir,
        "01_Report.docx"
    )

    document.save(output_path)

    print("Main report created:", output_path)


# ---------------------------------
# گزارش مراحل محاسبات
# ---------------------------------

def create_calculation_report(data, output_dir="results"):

    os.makedirs(output_dir, exist_ok=True)

    document = Document()

    document.styles["Normal"].font.name = "Arial"
    document.styles["Normal"].font.size = Pt(10)

    add_title(
        document,
        "Geometric and Stock Calculation Steps"
    )

    document.add_paragraph(
        "This document presents the formulas and numerical "
        "calculations used in the analysis."
    )

    document.add_heading("1. Calculation Formulas", level=1)

    formulas = [
        "Cylinder Volume = pi x (D / 2)^2 x L",
        "Block Volume = X x Y x Z",
        "Removed Volume = Stock Volume - Part Volume",
        "Removed Percentage = (Removed Volume / Stock Volume) x 100",
        "Buy-to-Fly Ratio = Stock Volume / Part Volume",
        "Mass (kg) = Volume (mm3) x Density (kg/m3) / 1,000,000,000"
    ]

    for formula in formulas:

        document.add_paragraph(
            formula,
            style="List Bullet"
        )

    document.add_heading("2. Part Calculations", level=1)

    for index, part in enumerate(data.get("parts", []), start=1):

        name = part.get("file_name", f"Part {index}")
        stock = part.get("stock_analysis", {})
        classification = part.get("classification", {})

        document.add_heading(
            f"2.{index} {name}",
            level=2
        )

        document.add_paragraph(
            f"Classification: {classification.get('category', 'Unknown')}"
        )

        stock_volume = stock.get("stock_volume_mm3")
        part_volume = stock.get("part_volume_mm3")
        removed_volume = stock.get("removed_volume_mm3")
        removed_percentage = stock.get("removed_percentage")
        buy_to_fly = stock.get("buy_to_fly_ratio")

        document.add_heading("Volume Calculation", level=3)

        document.add_paragraph(
            f"Stock Volume = {format_number(stock_volume)} mm3"
        )

        document.add_paragraph(
            f"Part Volume = {format_number(part_volume)} mm3"
        )

        document.add_paragraph(
            f"Removed Volume = {format_number(stock_volume)} "
            f"- {format_number(part_volume)} "
            f"= {format_number(removed_volume)} mm3"
        )

        document.add_heading(
            "Material Removal Percentage",
            level=3
        )

        document.add_paragraph(
            f"Removed Percentage = "
            f"({format_number(removed_volume)} / "
            f"{format_number(stock_volume)}) x 100 "
            f"= {format_number(removed_percentage)} %"
        )

        document.add_heading("Buy-to-Fly Ratio", level=3)

        document.add_paragraph(
            f"Buy-to-Fly = {format_number(stock_volume)} / "
            f"{format_number(part_volume)} "
            f"= {format_number(buy_to_fly)}"
        )

        document.add_heading("Mass Calculation", level=3)

        density = stock.get("density_kg_m3")

        document.add_paragraph(
            f"Density = {format_number(density)} kg/m3"
        )

        document.add_paragraph(
            f"Part Mass = {format_number(part_volume)} x "
            f"{format_number(density)} / 1,000,000,000 "
            f"= {format_number(stock.get('part_mass_kg'))} kg"
        )

        document.add_paragraph(
            f"Stock Mass = {format_number(stock_volume)} x "
            f"{format_number(density)} / 1,000,000,000 "
            f"= {format_number(stock.get('stock_mass_kg'))} kg"
        )

        document.add_paragraph(
            f"Removed Mass = {format_number(removed_volume)} x "
            f"{format_number(density)} / 1,000,000,000 "
            f"= {format_number(stock.get('removed_mass_kg'))} kg"
        )

    output_path = os.path.join(
        output_dir,
        "03_Calculation_Steps.docx"
    )

    document.save(output_path)

    print("Calculation report created:", output_path)


# ---------------------------------
# اجرای مستقل فایل
# ---------------------------------

def main():

    import json

    json_path = os.path.join(
        "results",
        "features.json"
    )

    output_dir = "results"

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    create_main_report(data, output_dir)
    create_calculation_report(data, output_dir)


if __name__ == "__main__":

    main()
