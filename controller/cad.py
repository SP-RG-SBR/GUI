from pathlib import Path

import numpy as np
import pyvista as pv
from PySide6.QtGui import QIcon, QImage, QPixmap


def load_cad_model(path: str) -> pv.DataObject:
    mesh = pv.read(path)
    mesh.clean(inplace=True)
    mesh.triangulate(inplace=True)
    return mesh


def scale_mesh(mesh: pv.DataSet, sx=1.0, sy=1.0, sz=1.0):
    center = mesh.center
    mesh.points -= center
    mesh.points *= np.array([sx, sy, sz])
    mesh.points += center
    return mesh


def translate_mesh(mesh: pv.DataSet, tx=0.0, ty=0.0, tz=0.0):
    mesh.points += np.array([tx, ty, tz])
    return mesh


def rotate_mesh(mesh: pv.DataSet, angle_degrees=0.0, axis="x"):
    center = mesh.center
    points = mesh.points - center

    theta = np.radians(angle_degrees)

    if axis.lower() == "x":
        rot_matrix = np.array(
            [
                [1, 0, 0],
                [0, np.cos(theta), -np.sin(theta)],
                [0, np.sin(theta), np.cos(theta)],
            ]
        )
    elif axis.lower() == "y":
        rot_matrix = np.array(
            [
                [np.cos(theta), 0, np.sin(theta)],
                [0, 1, 0],
                [-np.sin(theta), 0, np.cos(theta)],
            ]
        )
    elif axis.lower() == "z":
        rot_matrix = np.array(
            [
                [np.cos(theta), -np.sin(theta), 0],
                [np.sin(theta), np.cos(theta), 0],
                [0, 0, 1],
            ]
        )
    else:
        raise ValueError("Axis must be 'x', 'y', or 'z'")

    mesh.points[:] = points @ rot_matrix.T + center


_preview_cache: dict[Path, QIcon] = {}


def mesh_file_to_icon(file_path: Path) -> QIcon:
    if file_path in _preview_cache:
        return _preview_cache[file_path]

    fallback = QIcon(Path("assets/warning.svg").as_posix())

    try:
        mesh = pv.read(file_path)

        plotter = pv.Plotter(off_screen=True, window_size=(512, 512))
        plotter.add_mesh(mesh, color="lightgray", smooth_shading=True)
        plotter.camera_position = "iso"
        plotter.set_background([1.0, 1.0, 1.0])
        image = plotter.screenshot(return_img=True)
        plotter.close()

        if image is None:
            return fallback

        image = np.ascontiguousarray(np.flipud(image))

        if image.shape[2] == 3:
            alpha = np.ones((image.shape[0], image.shape[1], 1), dtype=np.uint8) * 255
            image = np.concatenate([image, alpha], axis=2)

        white_mask = np.all(image[:, :, :3] >= 250, axis=2)
        image[white_mask, 3] = 0

        h, w, _ = image.shape
        qimage = QImage(image.data, w, h, QImage.Format.Format_RGBA8888)
        pixmap = QPixmap.fromImage(qimage)
        icon = QIcon(pixmap)

        _preview_cache[file_path] = icon
        return icon

    except Exception as e:
        print(f"Failed to generate icon for {file_path}: {e}")
        return fallback
