#!/usr/bin/env python3
"""
Phone Stand Generator for Pixel 10 Pro
Dimensions: 152.8mm x 72mm x 8.6mm

Design goals:
- Near vertical angle (~80 degrees from horizontal)
- Minimal filament usage
- Stable base
- Compatible with Bambu Lab printer
- Rounded corners for smoother look
"""

import trimesh
import numpy as np

# Phone dimensions (mm)
PHONE_WIDTH = 72.0
PHONE_THICKNESS = 8.6

# Stand parameters
STAND_WIDTH = 80.0  # Slightly wider than phone
BASE_DEPTH = 70.0   # Depth for stability
BASE_THICKNESS = 4.0  # Thick enough to be sturdy
BACK_HEIGHT = 70.0  # Back support height
BACK_THICKNESS = 4.0  # Wall thickness
LIP_DEPTH = 15.0    # Holds phone + case
LIP_HEIGHT = 12.0   # Front lip height
ANGLE = 80.0        # Degrees from horizontal (80 = nearly vertical)

# Frame parameters for minimal filament
FRAME_WIDTH = 12.0
PILLAR_WIDTH = 15.0

# Corner rounding
CORNER_RADIUS = 2.0  # Radius for rounded corners


def create_rounded_box(bounds, radius=CORNER_RADIUS):
    """
    Create a box with rounded edges using convex hull of spheres at corners.
    bounds: [[min_x, min_y, min_z], [max_x, max_y, max_z]]
    radius: corner rounding radius
    """
    min_pt = np.array(bounds[0])
    max_pt = np.array(bounds[1])

    # Dimensions
    dims = max_pt - min_pt

    # If any dimension is too small for rounding, use regular box
    if np.any(dims < radius * 2.5):
        return create_box(bounds)

    # Inset corners by radius
    corners = []
    for x in [min_pt[0] + radius, max_pt[0] - radius]:
        for y in [min_pt[1] + radius, max_pt[1] - radius]:
            for z in [min_pt[2] + radius, max_pt[2] - radius]:
                corners.append([x, y, z])

    # Create spheres at each corner
    spheres = []
    for corner in corners:
        sphere = trimesh.creation.icosphere(subdivisions=2, radius=radius)
        sphere.apply_translation(corner)
        spheres.append(sphere)

    # Combine and take convex hull
    combined = trimesh.util.concatenate(spheres)
    hull = combined.convex_hull

    return hull


def create_box(bounds):
    """Create a regular box from bounds [[min_x, min_y, min_z], [max_x, max_y, max_z]]"""
    return trimesh.creation.box(
        extents=[
            bounds[1][0] - bounds[0][0],
            bounds[1][1] - bounds[0][1],
            bounds[1][2] - bounds[0][2]
        ],
        transform=trimesh.transformations.translation_matrix([
            (bounds[0][0] + bounds[1][0]) / 2,
            (bounds[0][1] + bounds[1][1]) / 2,
            (bounds[0][2] + bounds[1][2]) / 2
        ])
    )


def create_rounded_angled_pillar(x_start, x_end, radius=CORNER_RADIUS):
    """Create an angled back support pillar with rounded edges"""
    angle_rad = np.radians(ANGLE)
    back_top_offset = BACK_HEIGHT / np.tan(angle_rad)

    z_base = BASE_THICKNESS
    z_top = BASE_THICKNESS + BACK_HEIGHT
    y_back = BASE_DEPTH
    y_front = BASE_DEPTH - BACK_THICKNESS
    y_top_back = BASE_DEPTH - back_top_offset
    y_top_front = BASE_DEPTH - BACK_THICKNESS - back_top_offset

    # Create spheres at each corner of the pillar
    corners = [
        [x_start + radius, y_front + radius, z_base + radius],
        [x_end - radius, y_front + radius, z_base + radius],
        [x_end - radius, y_back - radius, z_base + radius],
        [x_start + radius, y_back - radius, z_base + radius],
        [x_start + radius, y_top_front + radius, z_top - radius],
        [x_end - radius, y_top_front + radius, z_top - radius],
        [x_end - radius, y_top_back - radius, z_top - radius],
        [x_start + radius, y_top_back - radius, z_top - radius],
    ]

    spheres = []
    for corner in corners:
        sphere = trimesh.creation.icosphere(subdivisions=2, radius=radius)
        sphere.apply_translation(corner)
        spheres.append(sphere)

    combined = trimesh.util.concatenate(spheres)
    hull = combined.convex_hull

    return hull


def create_weld_gusset(x_start, x_end, side='left'):
    """
    Create a weld/gusset reinforcement at the base of a pillar.
    This creates a triangular support that connects the pillar to the base.
    """
    angle_rad = np.radians(ANGLE)

    # Gusset dimensions
    gusset_height = 15.0  # Height of the reinforcement
    gusset_depth = 12.0   # How far it extends along the base

    # The pillar leans back, so the gusset follows that angle
    gusset_top_offset = gusset_height / np.tan(angle_rad)

    z_base = BASE_THICKNESS
    z_top = BASE_THICKNESS + gusset_height
    y_back = BASE_DEPTH
    y_front = BASE_DEPTH - gusset_depth
    y_top_back = BASE_DEPTH - gusset_top_offset
    y_top_front = y_front - gusset_top_offset

    # Create a wedge-shaped gusset
    vertices = np.array([
        # Bottom face (on base)
        [x_start, y_front, z_base],
        [x_end, y_front, z_base],
        [x_end, y_back, z_base],
        [x_start, y_back, z_base],
        # Top edge (thin, follows pillar angle)
        [x_start, y_top_front, z_top],
        [x_end, y_top_front, z_top],
        [x_end, y_top_back, z_top],
        [x_start, y_top_back, z_top],
    ])

    faces = np.array([
        [0, 2, 1], [0, 3, 2],  # bottom
        [4, 5, 6], [4, 6, 7],  # top
        [0, 1, 5], [0, 5, 4],  # front
        [2, 3, 7], [2, 7, 6],  # back
        [0, 4, 7], [0, 7, 3],  # left side
        [1, 2, 6], [1, 6, 5],  # right side
    ])

    gusset = trimesh.Trimesh(vertices=vertices, faces=faces)
    return gusset


def create_fillet_cylinder(x_pos, y_pos, z_base, radius=4.0, height=10.0):
    """Create a cylindrical fillet for extra reinforcement at corners."""
    cylinder = trimesh.creation.cylinder(radius=radius, height=height, sections=16)
    # Rotate to align with Z axis
    cylinder.apply_translation([x_pos, y_pos, z_base + height/2])
    return cylinder


def create_minimal_stand():
    """Create a minimal phone stand with frame base and rounded corners"""
    meshes = []

    # Left rail of base (rounded)
    meshes.append(create_rounded_box([
        [0, 0, 0],
        [FRAME_WIDTH, BASE_DEPTH, BASE_THICKNESS]
    ]))

    # Right rail of base (rounded)
    meshes.append(create_rounded_box([
        [STAND_WIDTH - FRAME_WIDTH, 0, 0],
        [STAND_WIDTH, BASE_DEPTH, BASE_THICKNESS]
    ]))

    # Front cross beam (rounded)
    meshes.append(create_rounded_box([
        [FRAME_WIDTH, 0, 0],
        [STAND_WIDTH - FRAME_WIDTH, FRAME_WIDTH, BASE_THICKNESS]
    ]))

    # Back cross beam (rounded)
    meshes.append(create_rounded_box([
        [FRAME_WIDTH, BASE_DEPTH - FRAME_WIDTH, 0],
        [STAND_WIDTH - FRAME_WIDTH, BASE_DEPTH, BASE_THICKNESS]
    ]))

    # Front lip (rounded)
    meshes.append(create_rounded_box([
        [0, 0, BASE_THICKNESS],
        [STAND_WIDTH, LIP_DEPTH, BASE_THICKNESS + LIP_HEIGHT]
    ]))

    # Left angled back pillar (rounded)
    meshes.append(create_rounded_angled_pillar(0, PILLAR_WIDTH))

    # Right angled back pillar (rounded)
    meshes.append(create_rounded_angled_pillar(STAND_WIDTH - PILLAR_WIDTH, STAND_WIDTH))

    # === WELD REINFORCEMENTS ===
    # These create strong connections between pillars and base

    # Left pillar weld gusset
    meshes.append(create_weld_gusset(0, PILLAR_WIDTH, side='left'))

    # Right pillar weld gusset
    meshes.append(create_weld_gusset(STAND_WIDTH - PILLAR_WIDTH, STAND_WIDTH, side='right'))

    # Additional corner reinforcement cylinders at pillar bases
    # Left pillar corners
    meshes.append(create_fillet_cylinder(PILLAR_WIDTH/2, BASE_DEPTH - 6, BASE_THICKNESS, radius=5.0, height=12.0))

    # Right pillar corners
    meshes.append(create_fillet_cylinder(STAND_WIDTH - PILLAR_WIDTH/2, BASE_DEPTH - 6, BASE_THICKNESS, radius=5.0, height=12.0))

    # Combine all meshes
    combined = trimesh.util.concatenate(meshes)

    # Merge close vertices
    combined.merge_vertices()

    # Fill holes if possible
    trimesh.repair.fill_holes(combined)

    # Fix normals
    combined.fix_normals()

    return combined


def main():
    print("Creating phone stand for Pixel 10 Pro (Rounded Corners)...")
    print(f"  Phone dimensions: {PHONE_WIDTH}mm x {PHONE_THICKNESS}mm")
    print(f"  Stand width: {STAND_WIDTH}mm")
    print(f"  Base depth: {BASE_DEPTH}mm")
    print(f"  Angle from horizontal: {ANGLE}° (10° from vertical)")
    print(f"  Lip depth: {LIP_DEPTH}mm (for phone + case)")
    print(f"  Corner radius: {CORNER_RADIUS}mm")
    print()

    stand = create_minimal_stand()

    # Save the STL file
    output_path = "/Users/jaydenschofield/Projects/phone holder/prototype_v1_minimal.stl"
    stand.export(output_path)

    print(f"STL file saved to: {output_path}")
    print(f"Mesh is watertight: {stand.is_watertight}")

    if not stand.is_watertight:
        print("  (Note: Bambu Studio will auto-repair this during slicing)")

    print(f"Approximate volume: {stand.volume:.0f} mm³")

    # PLA density ~1.24 g/cm³
    mass_grams = (stand.volume / 1000) * 1.24
    print(f"Estimated filament: ~{mass_grams:.1f}g (PLA)")

    # Bounding box info
    bounds = stand.bounds
    print(f"\nBounding box:")
    print(f"  Width (X):  {bounds[1][0] - bounds[0][0]:.1f}mm")
    print(f"  Depth (Y):  {bounds[1][1] - bounds[0][1]:.1f}mm")
    print(f"  Height (Z): {bounds[1][2] - bounds[0][2]:.1f}mm")


if __name__ == "__main__":
    main()
