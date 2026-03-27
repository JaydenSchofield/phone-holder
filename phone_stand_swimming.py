#!/usr/bin/env python3
"""
Swimming-Themed Phone Stand for Pixel 10 Pro
Prototype V2 - Artistic/Stylish Design

Features:
- Swimmer silhouette back supports (freestyle stroke)
- Triangle trusses for structure and style
- Etched swimming goggle icons
"""

import trimesh
import numpy as np

# Phone dimensions (mm)
PHONE_WIDTH = 72.0
PHONE_THICKNESS = 8.6

# Stand parameters
STAND_WIDTH = 80.0
BASE_DEPTH = 70.0
BASE_THICKNESS = 4.0
BACK_HEIGHT = 65.0
LIP_DEPTH = 15.0
LIP_HEIGHT = 12.0
ANGLE = 80.0  # Degrees from horizontal

# Swimmer parameters
SWIMMER_THICKNESS = 5.0


def create_box(bounds):
    """Create a box from bounds"""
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


def create_swimmer_silhouette(height, thickness, mirror=False):
    """
    Create a 3D swimmer silhouette doing freestyle stroke.
    The swimmer is oriented with head up, reaching upward.
    """
    # Simplified swimmer profile - 2D points defining outline
    # Normalized 0-1, will be scaled to height
    # Swimmer reaching forward/up with extended arm
    profile = np.array([
        # Extended arm and hand (reaching up/forward)
        [0.45, 1.0],    # Fingertips
        [0.50, 0.95],   # Hand
        [0.52, 0.88],   # Wrist
        [0.50, 0.80],   # Forearm
        [0.45, 0.72],   # Elbow
        [0.42, 0.65],   # Upper arm
        # Head with swim cap
        [0.40, 0.62],   # Shoulder/neck
        [0.35, 0.65],   # Back of neck
        [0.30, 0.68],   # Back of head
        [0.28, 0.72],   # Top of head
        [0.30, 0.74],   # Swim cap
        [0.35, 0.73],   # Front of cap
        [0.38, 0.68],   # Forehead (goggles)
        [0.40, 0.63],   # Face
        [0.42, 0.58],   # Chin
        # Torso
        [0.45, 0.55],   # Neck
        [0.50, 0.50],   # Chest
        [0.55, 0.45],   # Mid torso
        [0.58, 0.38],   # Waist
        [0.60, 0.32],   # Hip
        # Legs (kicking)
        [0.62, 0.28],   # Upper thigh
        [0.65, 0.22],   # Thigh
        [0.70, 0.15],   # Knee
        [0.75, 0.10],   # Shin
        [0.80, 0.06],   # Ankle
        [0.85, 0.03],   # Foot
        [0.88, 0.0],    # Toe tip
        # Back of legs
        [0.82, 0.02],   # Toe bottom
        [0.75, 0.05],   # Foot bottom
        [0.68, 0.10],   # Heel
        [0.62, 0.18],   # Back of shin
        [0.58, 0.25],   # Back of knee
        [0.55, 0.32],   # Back of thigh
        # Back of torso
        [0.52, 0.40],   # Lower back
        [0.48, 0.48],   # Mid back
        [0.45, 0.55],   # Upper back
        # Back arm (pulling through water)
        [0.50, 0.52],   # Shoulder
        [0.55, 0.48],   # Upper arm
        [0.58, 0.52],   # Elbow bent
        [0.55, 0.58],   # Forearm
        [0.50, 0.62],   # Wrist
        [0.48, 0.58],   # Back to shoulder area
        # Underside of extended arm
        [0.40, 0.60],   # Armpit
        [0.42, 0.68],   # Inner upper arm
        [0.45, 0.78],   # Inner forearm
        [0.48, 0.88],   # Inner wrist
        [0.42, 0.95],   # Inner hand
        [0.45, 1.0],    # Back to fingertips
    ])

    if mirror:
        profile[:, 0] = 1.0 - profile[:, 0]

    # Scale to desired height
    profile[:, 0] *= 18  # Width of swimmer
    profile[:, 1] *= height  # Height

    # Create front and back vertices
    n_points = len(profile)
    front_verts = np.column_stack([profile[:, 0], np.zeros(n_points), profile[:, 1]])
    back_verts = np.column_stack([profile[:, 0], np.full(n_points, thickness), profile[:, 1]])

    vertices = np.vstack([front_verts, back_verts])

    # Create side faces
    faces = []
    for i in range(n_points):
        next_i = (i + 1) % n_points
        faces.append([i, next_i, i + n_points])
        faces.append([next_i, next_i + n_points, i + n_points])

    # Triangulate front and back faces using ear clipping approximation
    # Simple fan triangulation from centroid
    centroid_front = np.mean(profile, axis=0)
    centroid_idx_front = len(vertices)
    vertices = np.vstack([vertices, [centroid_front[0], 0, centroid_front[1]]])

    centroid_idx_back = len(vertices)
    vertices = np.vstack([vertices, [centroid_front[0], thickness, centroid_front[1]]])

    for i in range(n_points):
        next_i = (i + 1) % n_points
        # Front face
        faces.append([i, centroid_idx_front, next_i])
        # Back face (reversed winding)
        faces.append([i + n_points, next_i + n_points, centroid_idx_back])

    faces = np.array(faces)
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces)

    return mesh


def create_angled_support_pillar(x_start, width, swimmer=True, mirror=False):
    """Create an angled back support pillar, optionally as swimmer silhouette."""
    angle_rad = np.radians(ANGLE)
    back_top_offset = BACK_HEIGHT / np.tan(angle_rad)

    if swimmer:
        mesh = create_swimmer_silhouette(BACK_HEIGHT, SWIMMER_THICKNESS, mirror=mirror)

        # Rotate to lean back at the correct angle
        rotation = trimesh.transformations.rotation_matrix(
            np.radians(90 - ANGLE), [1, 0, 0], point=[0, 0, 0]
        )
        mesh.apply_transform(rotation)

        # Position at the back of the base
        mesh.apply_translation([x_start, BASE_DEPTH - back_top_offset - 5, BASE_THICKNESS])
    else:
        # Simple rectangular pillar
        z_base = BASE_THICKNESS
        z_top = BASE_THICKNESS + BACK_HEIGHT
        y_back = BASE_DEPTH
        y_front = BASE_DEPTH - 4
        y_top_back = BASE_DEPTH - back_top_offset
        y_top_front = y_front - back_top_offset

        vertices = np.array([
            [x_start, y_front, z_base],
            [x_start + width, y_front, z_base],
            [x_start + width, y_back, z_base],
            [x_start, y_back, z_base],
            [x_start, y_top_front, z_top],
            [x_start + width, y_top_front, z_top],
            [x_start + width, y_top_back, z_top],
            [x_start, y_top_back, z_top],
        ])

        faces = np.array([
            [0, 2, 1], [0, 3, 2],
            [4, 5, 6], [4, 6, 7],
            [0, 1, 5], [0, 5, 4],
            [2, 3, 7], [2, 7, 6],
            [0, 4, 7], [0, 7, 3],
            [1, 2, 6], [1, 6, 5],
        ])

        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)

    return mesh


def create_triangle_truss(p1, p2, p3, beam_width=3.0):
    """Create a triangular truss from three points using cylindrical beams."""
    beams = []

    for start, end in [(p1, p2), (p2, p3), (p3, p1)]:
        start = np.array(start)
        end = np.array(end)
        direction = end - start
        length = np.linalg.norm(direction)

        if length < 0.001:
            continue

        # Create cylinder beam
        beam = trimesh.creation.cylinder(radius=beam_width/2, height=length, sections=8)

        # Rotate to align with direction
        direction_norm = direction / length
        z_axis = np.array([0, 0, 1])

        if abs(np.dot(direction_norm, z_axis)) < 0.99:
            axis = np.cross(z_axis, direction_norm)
            axis = axis / np.linalg.norm(axis)
            angle = np.arccos(np.clip(np.dot(z_axis, direction_norm), -1, 1))
            rotation = trimesh.transformations.rotation_matrix(angle, axis)
            beam.apply_transform(rotation)

        # Move to midpoint
        midpoint = (start + end) / 2
        beam.apply_translation(midpoint)
        beams.append(beam)

    if beams:
        return trimesh.util.concatenate(beams)
    return None


def create_goggle_etching(width=22, depth=1.5):
    """Create swimming goggle shape to be added/subtracted for etching effect."""
    meshes = []

    lens_width = 8
    lens_height = 5
    bridge_width = 6

    # Left lens (oval approximated as box)
    left_x = -bridge_width/2 - lens_width
    left_lens = create_box([
        [left_x, -lens_height/2, 0],
        [left_x + lens_width, lens_height/2, depth]
    ])
    meshes.append(left_lens)

    # Right lens
    right_x = bridge_width/2
    right_lens = create_box([
        [right_x, -lens_height/2, 0],
        [right_x + lens_width, lens_height/2, depth]
    ])
    meshes.append(right_lens)

    # Bridge
    bridge = create_box([
        [-bridge_width/2, -1.5, 0],
        [bridge_width/2, 1.5, depth]
    ])
    meshes.append(bridge)

    # Strap hints
    left_strap = create_box([
        [left_x - 4, -1, 0],
        [left_x, 1, depth]
    ])
    right_strap = create_box([
        [right_x + lens_width, -1, 0],
        [right_x + lens_width + 4, 1, depth]
    ])
    meshes.append(left_strap)
    meshes.append(right_strap)

    goggles = trimesh.util.concatenate(meshes)
    return goggles


def create_swimming_stand():
    """Create the swimming-themed phone stand."""
    meshes = []

    # === BASE FRAME ===
    frame_width = 12.0

    # Left rail
    meshes.append(create_box([
        [0, 0, 0],
        [frame_width, BASE_DEPTH, BASE_THICKNESS]
    ]))

    # Right rail
    meshes.append(create_box([
        [STAND_WIDTH - frame_width, 0, 0],
        [STAND_WIDTH, BASE_DEPTH, BASE_THICKNESS]
    ]))

    # Front beam
    meshes.append(create_box([
        [frame_width, 0, 0],
        [STAND_WIDTH - frame_width, frame_width, BASE_THICKNESS]
    ]))

    # Back beam
    meshes.append(create_box([
        [frame_width, BASE_DEPTH - frame_width, 0],
        [STAND_WIDTH - frame_width, BASE_DEPTH, BASE_THICKNESS]
    ]))

    # Diagonal braces in base (triangle theme)
    diag_thickness = 4.0
    # Left diagonal
    meshes.append(create_box([
        [frame_width, frame_width, 0],
        [frame_width + diag_thickness, BASE_DEPTH - frame_width, BASE_THICKNESS]
    ]))
    # Right diagonal
    meshes.append(create_box([
        [STAND_WIDTH - frame_width - diag_thickness, frame_width, 0],
        [STAND_WIDTH - frame_width, BASE_DEPTH - frame_width, BASE_THICKNESS]
    ]))

    # === FRONT LIP ===
    meshes.append(create_box([
        [0, 0, BASE_THICKNESS],
        [STAND_WIDTH, LIP_DEPTH, BASE_THICKNESS + LIP_HEIGHT]
    ]))

    # === TRIANGLE TRUSSES (connecting lip to back supports) ===
    angle_rad = np.radians(ANGLE)
    back_top_offset = BACK_HEIGHT / np.tan(angle_rad)

    # Left truss triangle
    left_truss = create_triangle_truss(
        [6, LIP_DEPTH, BASE_THICKNESS + LIP_HEIGHT],  # Top of lip
        [6, BASE_DEPTH - 5, BASE_THICKNESS + 5],       # Base near back
        [6, LIP_DEPTH + 15, BASE_THICKNESS + LIP_HEIGHT + 20],  # Upper point
        beam_width=3.5
    )
    if left_truss:
        meshes.append(left_truss)

    # Right truss triangle
    right_truss = create_triangle_truss(
        [STAND_WIDTH - 6, LIP_DEPTH, BASE_THICKNESS + LIP_HEIGHT],
        [STAND_WIDTH - 6, BASE_DEPTH - 5, BASE_THICKNESS + 5],
        [STAND_WIDTH - 6, LIP_DEPTH + 15, BASE_THICKNESS + LIP_HEIGHT + 20],
        beam_width=3.5
    )
    if right_truss:
        meshes.append(right_truss)

    # === SWIMMER SILHOUETTE BACK SUPPORTS ===
    # Left swimmer
    left_swimmer = create_angled_support_pillar(8, 15, swimmer=True, mirror=False)
    meshes.append(left_swimmer)

    # Right swimmer (mirrored)
    right_swimmer = create_angled_support_pillar(STAND_WIDTH - 26, 15, swimmer=True, mirror=True)
    meshes.append(right_swimmer)

    # === GOGGLE ICON (raised on front of lip) ===
    goggles = create_goggle_etching(width=22, depth=2)
    # Position on top center of front lip
    goggles.apply_translation([STAND_WIDTH/2, LIP_DEPTH/2, BASE_THICKNESS + LIP_HEIGHT])
    meshes.append(goggles)

    # === Combine all meshes ===
    combined = trimesh.util.concatenate(meshes)
    combined.merge_vertices()
    trimesh.repair.fill_holes(combined)
    combined.fix_normals()

    return combined


def main():
    print("Creating Swimming-Themed Phone Stand (V2)...")
    print("  Features:")
    print("    - Swimmer silhouette back supports (freestyle stroke)")
    print("    - Triangle trusses")
    print("    - Goggle icon on front lip")
    print()

    stand = create_swimming_stand()

    output_path = "/Users/jaydenschofield/Projects/phone holder/prototype_v2_swimming.stl"
    stand.export(output_path)

    print(f"STL file saved to: {output_path}")
    print(f"Mesh is watertight: {stand.is_watertight}")

    if not stand.is_watertight:
        print("  (Bambu Studio will auto-repair during slicing)")

    print(f"Approximate volume: {stand.volume:.0f} mm³")

    mass_grams = (stand.volume / 1000) * 1.24
    print(f"Estimated filament: ~{mass_grams:.1f}g (PLA)")

    bounds = stand.bounds
    print(f"\nBounding box:")
    print(f"  Width (X):  {bounds[1][0] - bounds[0][0]:.1f}mm")
    print(f"  Depth (Y):  {bounds[1][1] - bounds[0][1]:.1f}mm")
    print(f"  Height (Z): {bounds[1][2] - bounds[0][2]:.1f}mm")


if __name__ == "__main__":
    main()
