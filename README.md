# STL Mechanical Analyzer

A Python-based engineering tool for analyzing, classifying, and evaluating 3D mechanical parts from STL files.

The project extracts geometric properties from STL models, identifies mechanical part categories, estimates raw material requirements, and automatically generates technical reports, visualizations, and presentations.

## Features

- **STL Geometry Analysis**
  - Mesh validation and closed-surface detection
  - 3D dimensions (X, Y, Z)
  - Surface area and volume calculation
  - Center of mass estimation
  - PCA-based principal axis analysis
  - Approximate length and diameter extraction
  - Radial profile analysis
  - Possible axial hole detection

- **Mechanical Part Classification**

  Supports seven mechanical part categories:

  1. Shaft
  2. Stepped Shaft
  3. Ring
  4. Flange
  5. Flat Perforated Plate
  6. Coupler
  7. Tapered Bearing Cone

  The classifier also includes an `Unknown` category for geometries that do not sufficiently match the supported classes.

- **Raw Material and Manufacturing Analysis**
  - Raw stock type and dimensions estimation
  - Raw stock volume calculation
  - Material removal volume and percentage
  - Buy-to-Fly ratio
  - Material mass estimation

- **Automatic Visualization**
  - 3D model rendering
  - Radial profile charts
  - Raw stock and finished-part comparisons
  - Classification validation confusion matrix

- **Automatic Documentation**
  - Technical Word report
  - Calculation steps report
  - PowerPoint presentation
  - Validation results in CSV and JSON formats

## Project Structure

```text
STL-Mechanical-Analyzer/
│
├── main.py
├── geometry.py
├── classifier.py
├── stock.py
├── visualizations.py
├── reports.py
├── presentation.py
│
├── validate_classifier.py
├── test_classifier.py
├── test_transformations.py
├── test_stock.py
├── test_unknown.py
├── test.py
│
├── generate_parts.py
├── generate_unknown.py
├── generate_validation.py
│
├── test_parts/
├── validation_parts/
├── unknown_parts/
├── transformation_test_parts/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Masiha-mohammadpoor/STL-Mechanical-Analyzer.git
cd STL-Mechanical-Analyzer
```

### 2. Create a virtual environment

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Usage

Run the complete analysis pipeline:

```bash
python main.py
```

The program automatically:

1. Loads the sample STL mechanical parts.
2. Analyzes their geometric properties.
3. Classifies each part.
4. Estimates raw material and manufacturing metrics.
5. Generates visualizations.
6. Runs classifier validation.
7. Creates Word reports and a PowerPoint presentation.

All generated files are saved in a timestamped directory inside `results/`.

Example:

```text
results/
└── Run_YYYYMMDD_HHMMSS/
    ├── features.json
    ├── validation_results.csv
    ├── confusion_matrix.png
    ├── 01_Report.docx
    ├── 02_Presentation.pptx
    ├── 03_Calculation_Steps.docx
    ├── images/
    ├── 3d_images/
    └── validation_3d_images/
```

## Validation and Testing

The project includes several validation scripts.

### Classification tests

```bash
python test_classifier.py
```

Tests seven supported mechanical part categories and two unknown geometries.

**Result:** 9 out of 9 test cases passed.

### Dataset validation

```bash
python validate_classifier.py
```

Evaluates the classifier using 21 generated STL samples, with three samples for each of the seven supported categories.

**Result:** 21 out of 21 correct predictions (100% accuracy) on this validation dataset.

### Rotation and translation tests

```bash
python test_transformations.py
```

Evaluates classification robustness after applying selected 3D rotations and translations.

**Result:** 7 out of 7 test cases passed.

These results describe the tested datasets and transformations. They do not guarantee the same accuracy for every real-world STL model.

## Units and Assumptions

- Geometric dimensions: millimeters (mm)
- Surface area: square millimeters (mm²)
- Volume: cubic millimeters (mm³)
- Material density: kilograms per cubic meter (kg/m³)
- Estimated mass: kilograms (kg)

The current stock estimation uses simplified geometric stock models and a configurable machining allowance. The default material density is 7850 kg/m³.

The calculated stock dimensions and material usage are estimates, not a complete CAM machining simulation.

## Sample Input and Output

**Input:** STL files located in `test_parts/`.

Examples:

- `shaft.stl`
- `stepped_shaft.stl`
- `ring.stl`
- `flange.stl`
- `flat_perforated_plate.stl`
- `coupler.stl`
- `tapered_bearing_cone.stl`

**Output:** For each part, the program generates geometric measurements, a predicted category, classification confidence, stock estimates, visualizations, and report data.

## AI Usage Statement

Artificial intelligence tools, including ChatGPT, were used as development assistants during this project.

Their assistance included:

- Supporting the design and organization of project modules.
- Assisting with Python code drafting and implementation.
- Explaining geometric analysis and classification approaches.
- Helping identify and resolve programming errors.
- Assisting with documentation and technical explanations.

The project developer reviewed the generated suggestions, integrated the code, executed the program, and performed the reported tests and validation procedures.

AI assistance was used as a development aid; responsibility for understanding, reviewing, testing, and explaining the project remains with the developer.

## Author

**Masiha Mohammadpoor**

GitHub: [@Masiha-mohammadpoor](https://github.com/Masiha-mohammadpoor)

## License

No license has been specified yet.
