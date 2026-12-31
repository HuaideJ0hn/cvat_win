"""Local CVAT exporter. One original-resolution binary PNG per Mask object."""
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image


def _name(value):
    # Numeric prefixes added by the caller also handle reserved Windows filenames.
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value)[:48].strip(" .") or "unnamed"


def _decode(points, width, height):
    """CVAT RLE is row-major, starts with background, and uses inclusive bounds."""
    if len(points) < 5:
        raise ValueError("Missing mask data")
    x0, y0, x1, y1 = map(int, points[-4:])
    if (list(points[-4:]) != [x0, y0, x1, y1]
            or not (0 <= x0 <= x1 < width and 0 <= y0 <= y1 < height)):
        raise ValueError("Invalid mask bounds")
    w, h = x1 - x0 + 1, y1 - y0 + 1
    runs = np.asarray(points[:-4], dtype=np.float64)
    if (runs.ndim != 1 or not np.isfinite(runs).all() or (runs < 0).any()
            or (runs != np.floor(runs)).any() or runs.sum() != w * h):
        raise ValueError("Invalid mask RLE")
    runs = runs.astype(np.intp)
    colors = np.zeros(len(runs), dtype=np.uint8)
    colors[1::2] = 255
    out = np.zeros((height, width), dtype=np.uint8)
    out[y0:y1 + 1, x0:x1 + 1] = np.repeat(colors, runs).reshape(h, w)
    return out, int(runs[1::2].sum())


def write_masks(instance_data, root):
    # Keep paths short and unique even with repeated labels and identical basenames.
    with (root / "manifest.jsonl").open("w", encoding="utf-8") as manifest:
        for index, frame in enumerate(instance_data.group_by_frame(include_empty=True), 1):
            stem = Path(frame.name.replace("\\", "/")).stem
            folder = root / "masks" / f"{index:06d}_{_name(stem)}"
            row = dict(image=frame.name, frame=frame.frame, width=frame.width,
                       height=frame.height, task_id=frame.task_id, subset=frame.subset,
                       masks=[], non_mask_shapes=0)
            for shape in frame.labeled_shapes:
                if shape.type != "mask":
                    row["non_mask_shapes"] += 1
                    continue
                label = str(shape.label)
                target = folder / f"{len(row['masks']) + 1:04d}_{_name(label)}.png"
                folder.mkdir(parents=True, exist_ok=True)
                try:
                    pixels, count = _decode(shape.points, frame.width, frame.height)
                except ValueError as exc:
                    raise ValueError(f"Frame {frame.frame}, mask {label}: {exc}") from exc
                Image.fromarray(pixels).save(target, format="PNG", compress_level=3)
                del pixels
                row["masks"].append(dict(label=label, file=target.relative_to(root).as_posix(),
                                         pixels=count, z_order=shape.z_order, group=shape.group,
                                         id=getattr(shape, "id", None)))
            manifest.write(json.dumps(row, ensure_ascii=False) + "\n")


def export_png(dst_file, temp_dir, instance_data, save_images=False):
    from cvat.apps.dataset_manager.bindings import ProjectData, get_defaulted_subset
    from cvat.apps.dataset_manager.util import make_zip_archive
    from .cvat import dump_media_files

    root = Path(temp_dir)
    write_masks(instance_data, root)
    if save_images:
        images = root / "images"
        if isinstance(instance_data, ProjectData):
            for task in instance_data.all_task_data:
                subset = get_defaulted_subset(task.db_instance.subset, instance_data.subsets)
                folder = images / subset
                folder.mkdir(parents=True, exist_ok=True)
                dump_media_files(task, str(folder), instance_data)
        else:
            dump_media_files(instance_data, str(images))
    make_zip_archive(temp_dir, dst_file)
