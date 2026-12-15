
import pyvista as pv
import numpy as np
import trimesh
import os


def analyze_stl(file_path, output_dir="results"):

    if not os.path.exists(file_path):
        raise FileNotFoundError("STL file not found!")

    mesh = pv.read(file_path).clean()

    if mesh.n_points == 0:
        raise ValueError("STL file contains no valid points.")

    is_closed = mesh.n_open_edges == 0
    bounds = mesh.bounds

    dimensions = {
        "X": float(bounds[1] - bounds[0]),
        "Y": float(bounds[3] - bounds[2]),
        "Z": float(bounds[5] - bounds[4])
    }

    surface_area = float(mesh.area)

    tri_mesh = trimesh.load(file_path, force="mesh")

    volume = None
    center_of_mass = None

    if tri_mesh.is_watertight:
        volume = float(abs(tri_mesh.volume))
        center_of_mass = tri_mesh.center_mass.tolist()

    # PCA
    points = np.asarray(mesh.points)
    center = points.mean(axis=0)
    centered = points - center

    covariance = np.cov(centered.T)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)

    # Select the main axis
    if eigenvalues[1] > 0 and eigenvalues[0] / eigenvalues[1] < 0.50:
        axis_index = 0
    else:
        axis_index = 2

    main_axis = eigenvectors[:, axis_index]
    main_axis /= np.linalg.norm(main_axis)

    projections = centered @ main_axis

    projection_min = float(projections.min())
    projection_max = float(projections.max())

    length = projection_max - projection_min

    radial_vectors = (
        centered - np.outer(projections, main_axis)
    )

    radial_distances = np.linalg.norm(
        radial_vectors, axis=1
    )

    diameter = float(
        2 * np.percentile(radial_distances, 95)
    )

    ratio = length / diameter if diameter > 0 else None

    # Cross-section analysis
    number_of_sections = 20

    section_positions = np.linspace(
        projection_min + length * 0.05,
        projection_max - length * 0.05,
        number_of_sections
    )

    radial_profile = []

    for position in section_positions:

        slice_origin = center + main_axis * position

        section = mesh.slice(
            normal=main_axis,
            origin=slice_origin
        )

        if section.n_points == 0:
            radial_profile.append(None)
            continue

        connected = section.connectivity()

        if "RegionId" in connected.cell_data:
            region_ids = np.unique(
                connected.cell_data["RegionId"]
            )
            component_count = len(region_ids)
        else:
            component_count = 0

        section_points = np.asarray(section.points)
        relative_points = section_points - slice_origin

        section_radii = np.linalg.norm(
            relative_points -
            np.outer(
                relative_points @ main_axis,
                main_axis
            ),
            axis=1
        )

        radial_profile.append({
            "position_mm": float(position),
            "min_radius_mm": float(section_radii.min()),
            "max_radius_mm": float(section_radii.max()),
            "contour_count": int(component_count)
        })

    # Detect axial hole
    valid_profile = [
        item for item in radial_profile
        if item is not None
    ]

    central_profile = [
        item for item in valid_profile
        if projection_min + length * 0.25
        <= item["position_mm"]
        <= projection_min + length * 0.75
    ]

    possible_axial_hole = False

    if central_profile:
        hole_sections = sum(
            item["contour_count"] >= 2
            for item in central_profile
        )

        possible_axial_hole = (
            hole_sections / len(central_profile) >= 0.5
        )

    # Save individual 3D render
    images_dir = os.path.join(output_dir, "3d_images")
    os.makedirs(images_dir, exist_ok=True)

    file_name = os.path.splitext(
        os.path.basename(file_path)
    )[0]

    render_path = os.path.join(
        images_dir,
        file_name + "_3d.png"
    )

    plotter = pv.Plotter(off_screen=True)

    plotter.add_mesh(
        mesh,
        color="lightblue",
        show_edges=True
    )

    plotter.add_axes()

    plotter.screenshot(render_path)

    plotter.close()

    return {
        "is_closed": bool(is_closed),
        "dimensions_mm": dimensions,
        "surface_area_mm2": surface_area,
        "volume_mm3": volume,
        "center_of_mass_mm": center_of_mass,
        "main_axis": main_axis.tolist(),
        "approx_length_mm": float(length),
        "approx_diameter_mm": diameter,
        "length_diameter_ratio": ratio,
        "possible_axial_hole": bool(possible_axial_hole),
        "radial_profile_mm": radial_profile
    }


if __name__ == "__main__":

    file_path = input("Enter STL file path: ")

    try:
        result = analyze_stl(file_path)

        print("\n========== ANALYSIS RESULTS ==========")

        for key, value in result.items():
            print(f"{key}: {value}")

        file_name = os.path.splitext(
            os.path.basename(file_path)
        )[0]

        print(
            f"\n3D render saved in "
            f"results/images/{file_name}_3d.png"
        )

    except Exception as e:
        print("Error:", e)
