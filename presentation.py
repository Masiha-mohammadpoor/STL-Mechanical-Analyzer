
import os
import json
import matplotlib.pyplot as plt

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor


# --------------------------------
# Settings
# --------------------------------

RED = RGBColor(130, 24, 26)
DARK = RGBColor(40, 40, 40)
GRAY = RGBColor(100, 100, 100)


# --------------------------------
# Helper Functions
# --------------------------------

def add_title(slide, title, subtitle=None):

    box = slide.shapes.add_textbox(
        Inches(0.6), Inches(0.3),
        Inches(12), Inches(0.8)
    )

    paragraph = box.text_frame.paragraphs[0]
    paragraph.text = title
    paragraph.font.size = Pt(28)
    paragraph.font.bold = True
    paragraph.font.color.rgb = RED

    if subtitle:

        box = slide.shapes.add_textbox(
            Inches(0.65), Inches(1.1),
            Inches(12), Inches(0.4)
        )

        paragraph = box.text_frame.paragraphs[0]
        paragraph.text = subtitle
        paragraph.font.size = Pt(13)
        paragraph.font.color.rgb = GRAY


def add_text(slide, text, x, y, w, h, size=18, bold=False):

    box = slide.shapes.add_textbox(
        Inches(x), Inches(y),
        Inches(w), Inches(h)
    )

    frame = box.text_frame
    frame.word_wrap = True

    paragraph = frame.paragraphs[0]
    paragraph.text = str(text)
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = DARK


def add_table(slide, headers, rows, x, y, w, h):

    table = slide.shapes.add_table(
        len(rows) + 1,
        len(headers),
        Inches(x), Inches(y),
        Inches(w), Inches(h)
    ).table

    for col, header in enumerate(headers):

        cell = table.cell(0, col)
        cell.text = str(header)

        for paragraph in cell.text_frame.paragraphs:

            paragraph.font.bold = True
            paragraph.font.size = Pt(12)
            paragraph.font.color.rgb = RED

    for row_index, row in enumerate(rows, start=1):

        for col_index, value in enumerate(row):

            cell = table.cell(row_index, col_index)
            cell.text = str(value)

            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(11)


def add_picture(slide, path, x, y, w=None, h=None):

    if not path or not os.path.exists(path):
        return False

    if w and h:

        slide.shapes.add_picture(
            path,
            Inches(x), Inches(y),
            width=Inches(w),
            height=Inches(h)
        )

    elif w:

        slide.shapes.add_picture(
            path,
            Inches(x), Inches(y),
            width=Inches(w)
        )

    else:

        slide.shapes.add_picture(
            path,
            Inches(x), Inches(y),
            height=Inches(h)
        )

    return True


# --------------------------------
# Create Summary Charts
# --------------------------------

def create_summary_charts(data, image_dir):

    os.makedirs(image_dir, exist_ok=True)

    parts = data.get("parts", [])

    names = [
        part["file_name"].replace(".stl", "").replace("_", " ")
        for part in parts
    ]

    part_volumes = [
        part["stock_analysis"]["part_volume_mm3"]
        for part in parts
    ]

    stock_volumes = [
        part["stock_analysis"]["stock_volume_mm3"]
        for part in parts
    ]

    waste_percentages = [
        part["stock_analysis"]["removed_percentage"]
        for part in parts
    ]

    # Stock Volume Comparison

    plt.figure(figsize=(10, 5))

    x = range(len(names))

    plt.bar(
        [i - 0.2 for i in x],
        part_volumes,
        width=0.4,
        label="Final Part"
    )

    plt.bar(
        [i + 0.2 for i in x],
        stock_volumes,
        width=0.4,
        label="Raw Stock"
    )

    plt.xticks(list(x), names, rotation=25, ha="right")
    plt.ylabel("Volume (mm3)")
    plt.title("Stock Volume vs Final Part Volume")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        os.path.join(image_dir, "presentation_stock.png"),
        dpi=160
    )

    plt.close()

    # Material Waste Percentage

    plt.figure(figsize=(10, 5))

    plt.bar(names, waste_percentages)

    plt.xticks(rotation=25, ha="right")
    plt.ylabel("Removed Material (%)")
    plt.title("Material Waste Percentage")
    plt.tight_layout()

    plt.savefig(
        os.path.join(image_dir, "presentation_waste.png"),
        dpi=160
    )

    plt.close()


# --------------------------------
# Validation Slide
# --------------------------------

def add_validation_slide(prs, validation_results):

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(
        slide,
        "8. Classifier Validation Results",
        "Evaluation on the generated validation dataset"
    )

    if not validation_results:

        add_text(
            slide,
            "Validation results are not available.",
            1, 2, 11, 1,
            size=22
        )

        return

    total = validation_results.get("total_samples", 0)
    correct = validation_results.get("correct_predictions", 0)
    incorrect = validation_results.get("incorrect_predictions", 0)
    accuracy = validation_results.get("accuracy_percent", 0)

    add_table(
        slide,
        ["Metric", "Result"],
        [
            ["Total Samples", total],
            ["Correct Predictions", correct],
            ["Incorrect Predictions", incorrect],
            ["Accuracy", f"{accuracy}%"]
        ],
        0.8, 1.7, 5.3, 2.8
    )

    confusion_path = validation_results.get("confusion_matrix")

    if not add_picture(
        slide,
        confusion_path,
        6.3, 1.45, 6.2, 4.7
    ):

        add_text(
            slide,
            "Confusion Matrix image not available.",
            6.5, 2.5, 5.5, 1,
            size=16
        )

    add_text(
        slide,
        "Validation dataset: 21 generated STL samples "
        "(3 samples per supported category).",
        0.9, 5.0, 5.5, 0.8,
        size=13
    )

    add_text(
        slide,
        "The reported accuracy applies to this dataset only. "
        "It does not guarantee equivalent performance on arbitrary "
        "real-world STL files. Unknown-category detection was tested "
        "separately.",
        0.9, 6.0, 11.8, 0.9,
        size=12
    )


# --------------------------------
# Main Presentation
# --------------------------------

def create_presentation(
    data,
    output_dir="results",
    validation_results=None
):

    os.makedirs(output_dir, exist_ok=True)

    image_dir = os.path.join(output_dir, "images")

    output_path = os.path.join(
        output_dir,
        "02_Presentation.pptx"
    )

    prs = Presentation()

    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    create_summary_charts(data, image_dir)

    # Slide 1: Title

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_text(
        slide,
        "STL MECHANICAL PART ANALYSIS",
        1, 2, 11, 1,
        size=32,
        bold=True
    )

    add_text(
        slide,
        "Geometric Analysis, Classification and Stock Estimation",
        1, 3, 11, 0.7,
        size=19
    )

    add_text(
        slide,
        "University Project | Manufacturing Engineering",
        1, 4.2, 11, 0.5,
        size=15
    )

    # Slide 2: Project Overview

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "1. Project Overview")

    add_text(
        slide,
        "The purpose of this project is to analyze mechanical "
        "parts from STL files, extract geometric properties, "
        "classify their shapes and estimate raw material usage.",
        0.9, 1.8, 11.5, 1.3,
        size=21
    )

    add_text(
        slide,
        "Main objectives:",
        0.9, 3.3, 5, 0.5,
        size=20,
        bold=True
    )

    add_text(
        slide,
        "- STL geometry analysis\n"
        "- Automatic classification into seven categories\n"
        "- Stock volume and material waste calculation\n"
        "- Mass estimation using steel density\n"
        "- Automatic report and visualization generation",
        1.1, 4, 11, 2.2,
        size=17
    )

    # Slide 3: Workflow

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "2. System Workflow")

    workflow = [
        "STL Input",
        "Geometry Extraction",
        "Feature Analysis",
        "Rule-Based Classification",
        "Stock Calculation",
        "Reports and Visualizations"
    ]

    for i, item in enumerate(workflow):

        y = 1.5 + i * 0.82

        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(3.2), Inches(y),
            Inches(6.8), Inches(0.55)
        )

        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(245, 236, 228)
        shape.line.color.rgb = RED

        paragraph = shape.text_frame.paragraphs[0]
        paragraph.text = item
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.size = Pt(16)
        paragraph.font.bold = True
        paragraph.font.color.rgb = DARK

    # Slide 4: Categories

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "3. Mechanical Part Categories")

    categories = [
        ["1", "Shaft"],
        ["2", "Stepped Shaft"],
        ["3", "Ring"],
        ["4", "Flange"],
        ["5", "Flat Perforated Plate"],
        ["6", "Coupler"],
        ["7", "Tapered Bearing Cone"]
    ]

    add_table(
        slide,
        ["No.", "Part Category"],
        categories,
        2, 1.6, 9, 4.8
    )

    # Slide 5: Classification Results

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "4. Classification Results")

    rows = []

    for part in data["parts"]:

        classification = part["classification"]

        rows.append([
            part["file_name"],
            classification["category"],
            str(round(classification["confidence"], 2))
        ])

    add_table(
        slide,
        ["STL File", "Predicted Category", "Confidence"],
        rows,
        0.6, 1.5, 12, 4.8
    )

    # Slide 6: Stock Comparison

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "5. Stock Volume Comparison")

    add_picture(
        slide,
        os.path.join(image_dir, "presentation_stock.png"),
        0.8, 1.5, 11.7
    )

    # Slide 7: Material Waste

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "6. Material Waste Analysis")

    add_picture(
        slide,
        os.path.join(image_dir, "presentation_waste.png"),
        0.8, 1.5, 11.7
    )

    # Slide 8: Mass Results

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "7. Mass Estimation")

    mass_rows = []

    for part in data["parts"]:

        stock = part["stock_analysis"]

        mass_rows.append([
            part["file_name"],
            f'{stock["part_mass_kg"]:.3f}',
            f'{stock["stock_mass_kg"]:.3f}',
            f'{stock["removed_mass_kg"]:.3f}'
        ])

    add_table(
        slide,
        ["Part", "Part (kg)", "Stock (kg)", "Removed (kg)"],
        mass_rows,
        0.5, 1.5, 12.3, 4.8
    )

    add_text(
        slide,
        "Assumed material: Steel | Density: 7850 kg/m3",
        1, 6.4, 11, 0.4,
        size=14
    )

    # Slide 9: Validation Results

    add_validation_slide(
        prs,
        validation_results
    )

    # Slide 10: Conclusion

    slide = prs.slides.add_slide(prs.slide_layouts[6])

    add_title(slide, "9. Conclusion and Limitations")

    add_text(
        slide,
        "Project achievements:",
        0.8, 1.5, 5, 0.5,
        size=20,
        bold=True
    )

    add_text(
        slide,
        "- Seven mechanical part categories implemented\n"
        "- Geometric properties extracted from STL files\n"
        "- 21 validation samples evaluated\n"
        "- Rotation and translation robustness tested\n"
        "- Stock volume, waste and mass calculations completed\n"
        "- Word reports and graphical outputs generated",
        1, 2.1, 11, 2.4,
        size=17
    )

    add_text(
        slide,
        "Limitations:",
        0.8, 4.7, 5, 0.5,
        size=20,
        bold=True
    )

    add_text(
        slide,
        "- Classification thresholds are heuristic\n"
        "- More real-world STL samples are needed\n"
        "- Stock shapes are simplified assumptions\n"
        "- Material density is assumed to be constant",
        1, 5.3, 11, 1.5,
        size=16
    )

    # Save Presentation

    prs.save(output_path)

    print("Presentation created successfully!")
    print("Slides:", len(prs.slides))
    print("Saved to:", output_path)

    return output_path


# --------------------------------
# Run Independently
# --------------------------------

def main():

    json_path = os.path.join(
        "results",
        "features.json"
    )

    output_dir = "results"

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    create_presentation(data, output_dir)


if __name__ == "__main__":

    main()
