#!/usr/bin/env python3
"""Generate a Mint-Z colour icon theme from folder colours.

Pass --front and --back to set the front-folder and back-folder colours
independently, matching Mint-Y variants such as Navy and Yaru. --paper and
--emblem set the interior sheet and engraved glyph, matching Mint-Y's four
colour roles. --color remains a shortcut that treats the given shade as the
darker back-folder colour and derives the front face from it.

Examples:
    ./make-icon-theme.py --color '#000000' --name 'Mint-Z-Black'
    ./make-icon-theme.py --front '#b8d8eb' --back '#004988' --paper '#f4f4f4' --emblem '#081f2d' --name 'Mint-Z-Navy'
"""

from __future__ import annotations

import argparse
import colorsys
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE_THEME = SCRIPT_DIR / "src" / "Mint-Z" / "Mint-Z"
if not (SOURCE_THEME / "places").is_dir():
    SOURCE_THEME = SCRIPT_DIR
INSTALL_ROOT = Path.home() / ".local/share/icons"

# Mint-Z 48px folder.png reference shades.
SRC_FRONT = (64, 166, 92)
SRC_BACK = (24, 128, 52)
SRC_PAPER = (228, 228, 228)
SRC_EMBLEM = (47, 62, 31)

# Mint-Z folders are more saturated than Mint-Y. Boost the supplied darker colour.
SAT_BOOST = 1.18

# Front/back relationship measured from Mint-Z green folders.
FRONT_SAT_RATIO = 0.92
FRONT_VAL_RATIO = 1.28

SKIP_FILES = {
    "user-trash.png",
    "user-trash-full.png",
    "network-workgroup.png",
}

PLACE_SIZES = [
    "16",
    "16@2x",
    "22",
    "22@2x",
    "24",
    "24@2x",
    "32",
    "32@2x",
    "48",
    "48@2x",
    "64",
    "64@2x",
    "96",
    "96@2x",
    "128",
    "128@2x",
]


def parse_hex(value: str) -> tuple[int, int, int]:
    text = value.strip()
    if text.startswith("#"):
        text = text[1:]
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", text):
        raise argparse.ArgumentTypeError(f"expected a hex colour like '#000000', got {value!r}")
    return tuple(int(text[i : i + 2], 16) for i in (0, 2, 4))


def rgb_to_hsv(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    r, g, b = (c / 255.0 for c in rgb)
    return colorsys.rgb_to_hsv(r, g, b)


def hsv_to_rgb(h: float, s: float, v: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return tuple(int(round(c * 255.0)) for c in (r, g, b))


def clamp_byte(value: float) -> int:
    return max(0, min(255, int(round(value))))


def boost_saturation(rgb: tuple[int, int, int], amount: float = SAT_BOOST) -> tuple[int, int, int]:
    h, s, v = rgb_to_hsv(rgb)
    if s < 0.04:
        return rgb
    return hsv_to_rgb(h, min(1.0, s * amount), v)


def derive_front(back: tuple[int, int, int]) -> tuple[int, int, int]:
    h, s, v = rgb_to_hsv(back)
    if s < 0.04:
        # Near-grey / black: lift value so the front face stays visible.
        return hsv_to_rgb(h, s, min(1.0, max(v + 0.18, 0.18)))
    # Keep already-vivid colours fully saturated; Mint-Y cyan is already at 100%.
    front_s = min(1.0, s if s >= 0.95 else s * FRONT_SAT_RATIO)
    return hsv_to_rgb(h, front_s, min(1.0, max(v * FRONT_VAL_RATIO, v + 0.04)))


def is_yellow_emblem(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    return (h >= 0.12) & (h <= 0.20) & (s >= 0.40) & (v >= 0.45)


def dilate_mask(mask: np.ndarray, radius: int = 1) -> np.ndarray:
    if radius <= 0 or not mask.any():
        return mask.copy()
    height, width = mask.shape
    out = mask.copy()
    ys, xs = np.where(mask)
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            yy = ys + dy
            xx = xs + dx
            valid = (yy >= 0) & (yy < height) & (xx >= 0) & (xx < width)
            out[yy[valid], xx[valid]] = True
    return out


def rgb_dist_and_mix(
    rgb: np.ndarray,
    src_a: tuple[int, int, int],
    src_b: tuple[int, int, int],
) -> tuple[np.ndarray, np.ndarray]:
    pixels = rgb.astype(np.float32)
    start = np.array(src_a, dtype=np.float32)
    end = np.array(src_b, dtype=np.float32)
    delta = end - start
    mix = np.clip(
        ((pixels - start) * delta).sum(axis=-1) / max(float(np.dot(delta, delta)), 1e-6),
        0.0,
        1.0,
    )
    projected = start + mix[..., None] * delta
    dist = np.linalg.norm(pixels - projected, axis=-1)
    return dist, mix


def folder_emblem_mask(
    rgb: np.ndarray,
    alpha: np.ndarray,
    grow: bool = True,
) -> tuple[np.ndarray, tuple[int, int, int] | None, np.ndarray | None]:
    """Return emblem pixels, including anti-aliased blends with the folder face."""
    h, s, v = rgb_array_to_hsv(rgb)
    opaque = alpha >= 96
    paper = opaque & (s < 0.14) & (v > 0.55)
    yellow = is_yellow_emblem(h, s, v)
    core = (
        opaque
        & ~paper
        & (v < 0.50)
        & (h >= 0.18)
        & (h <= 0.36)
        & (s >= 0.30)
        & ~yellow
    )
    if int(core.sum()) < 4:
        empty = np.zeros(alpha.shape, dtype=bool)
        return empty, None, None

    paint = (alpha >= 200) & (s >= 0.10) & (h >= 0.18) & (h <= 0.47) & ~yellow & ~paper & ~core
    src_front, _src_back = sample_face_colours_from_mask(rgb, paint)
    if src_front is None:
        src_front = SRC_FRONT
    dist, mix = rgb_dist_and_mix(rgb, SRC_EMBLEM, src_front)
    mask = core.copy()
    if grow:
        for _ in range(4):
            candidates = dilate_mask(mask, 1) & ~mask & opaque & ~paper & ~yellow
            added = candidates & (dist < 18.0) & (mix < 0.985)
            if not added.any():
                break
            mask |= added
    return mask, src_front, mix


def rgb_array_to_hsv(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    arr = rgb.astype(np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    maxc = np.max(arr, axis=-1)
    minc = np.min(arr, axis=-1)
    delta = maxc - minc
    v = maxc
    s = np.divide(delta, maxc, out=np.zeros_like(maxc), where=maxc > 1e-6)
    h = np.zeros_like(maxc)
    mask = delta > 1e-6
    rc = np.divide(maxc - r, delta, out=np.zeros_like(delta), where=mask)
    gc = np.divide(maxc - g, delta, out=np.zeros_like(delta), where=mask)
    bc = np.divide(maxc - b, delta, out=np.zeros_like(delta), where=mask)
    h = np.where(mask & (r == maxc), bc - gc, h)
    h = np.where(mask & (g == maxc), 2.0 + rc - bc, h)
    h = np.where(mask & (b == maxc), 4.0 + gc - rc, h)
    h = (h / 6.0) % 1.0
    return h, s, v


def hsv_array_to_rgb(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    h = np.mod(h, 1.0)
    s = np.clip(s, 0.0, 1.0)
    v = np.clip(v, 0.0, 1.0)
    i = np.floor(h * 6.0).astype(np.int32)
    f = h * 6.0 - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    i = i % 6
    rgb = np.zeros(h.shape + (3,), dtype=np.float32)
    choices = [
        (v, t, p),
        (q, v, p),
        (p, v, t),
        (p, q, v),
        (t, p, v),
        (v, p, q),
    ]
    for idx, (rr, gg, bb) in enumerate(choices):
        sel = i == idx
        rgb[..., 0] = np.where(sel, rr, rgb[..., 0])
        rgb[..., 1] = np.where(sel, gg, rgb[..., 1])
        rgb[..., 2] = np.where(sel, bb, rgb[..., 2])
    return np.clip(np.rint(rgb * 255.0), 0, 255).astype(np.uint8)


def recolor_image(
    image: Image.Image,
    src_front: tuple[int, int, int],
    src_back: tuple[int, int, int],
    dst_front: tuple[int, int, int],
    dst_back: tuple[int, int, int],
    dst_paper: tuple[int, int, int] = SRC_PAPER,
    dst_emblem: tuple[int, int, int] = SRC_EMBLEM,
    grow_emblem: bool = True,
) -> Image.Image:
    rgba = np.array(image.convert("RGBA"))
    rgb = rgba[..., :3]
    alpha = rgba[..., 3]
    h, s, v = rgb_array_to_hsv(rgb)
    opaque = alpha >= 8
    paper = opaque & (s < 0.14) & (v > 0.55)
    emblem, sampled_emblem_front, emblem_mix = folder_emblem_mask(rgb, alpha, grow=grow_emblem)
    paint = (
        opaque
        & (s >= 0.10)
        & (h >= 0.18)
        & (h <= 0.47)
        & ~is_yellow_emblem(h, s, v)
        & ~paper
        & ~emblem
    )

    sampled_front, sampled_back = sample_face_colours_from_mask(rgb, paint & (alpha >= 200))
    if sampled_front is not None:
        src_front, src_back = sampled_front, sampled_back
    elif sampled_emblem_front is not None:
        src_front = sampled_emblem_front

    fh, fs, fv = rgb_to_hsv(src_front)
    bh, bs, bv = rgb_to_hsv(src_back)
    dfh, dfs, dfv = rgb_to_hsv(dst_front)
    dbh, dbs, dbv = rgb_to_hsv(dst_back)

    if abs(fv - bv) < 0.04:
        new_h = np.full_like(v, dfh)
        new_s = np.zeros_like(s) if dfs < 0.04 else np.clip(s * (dfs / max(fs, 1e-6)), 0.0, 1.0)
        new_v = np.clip(v * (dfv / max(fv, 1e-6)), 0.0, 1.0)
        mapped = hsv_array_to_rgb(new_h, new_s, new_v)
    else:
        span = fv - bv
        t = np.clip((v - bv) / span, 0.0, 1.0)
        src_s = bs + (fs - bs) * t
        src_v = bv + (fv - bv) * t
        if dfs < 0.04 <= dbs:
            dst_h = np.full_like(t, dbh)
        elif dbs < 0.04 <= dfs:
            dst_h = np.full_like(t, dfh)
        else:
            dst_h = dbh + (dfh - dbh) * t
        dst_s = dbs + (dfs - dbs) * t
        dst_v = dbv + (dfv - dbv) * t

        # Keep the target hue. Olive emblems sit far from folder green, so adding a
        # hue delta wraps orange into purple.
        new_h = dst_h
        new_s = np.where(src_s > 0.04, s * (dst_s / np.maximum(src_s, 1e-6)), dst_s)
        new_v = np.where(src_v > 0.04, v * (dst_v / np.maximum(src_v, 1e-6)), dst_v)
        if dfs > 0.04 or dbs > 0.04:
            new_s = np.clip(new_s, 0.0, 1.0)
        else:
            new_s = np.zeros_like(new_s)
        mapped = hsv_array_to_rgb(new_h, new_s, new_v)

    out = rgba.copy()
    out[..., :3] = np.where(paint[..., None], mapped, rgb)

    if paper.any():
        src = np.maximum(np.array(SRC_PAPER, dtype=np.float32), 1.0)
        dst = np.array(dst_paper, dtype=np.float32)
        scale = rgb[paper].astype(np.float32) / src
        out[..., :3][paper] = np.clip(np.rint(dst * scale), 0, 255).astype(np.uint8)

    if emblem.any() and emblem_mix is not None:
        dest_e = np.array(dst_emblem, dtype=np.float32)
        dest_f = np.array(dst_front, dtype=np.float32)
        blended = np.rint(
            dest_e * (1.0 - emblem_mix[..., None]) + dest_f * emblem_mix[..., None]
        ).astype(np.uint8)
        out[..., :3][emblem] = blended[emblem]
        out[..., 3][emblem] = alpha[emblem]
    return Image.fromarray(out, "RGBA")


def sample_face_colours_from_mask(
    rgb: np.ndarray, mask: np.ndarray
) -> tuple[tuple[int, int, int] | None, tuple[int, int, int] | None]:
    if not mask.any():
        return None, None
    counts: dict[tuple[int, int, int], int] = {}
    for pixel in rgb[mask]:
        key = (int(pixel[0]), int(pixel[1]), int(pixel[2]))
        counts[key] = counts.get(key, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    front = ranked[0][0]
    back = ranked[1][0] if len(ranked) > 1 else front
    if rgb_to_hsv(front)[2] < rgb_to_hsv(back)[2]:
        front, back = back, front
    if len(ranked) < 2 or ranked[1][1] < max(8, ranked[0][1] * 0.04):
        back = front
    return front, back


def sample_face_colours(folder_png: Path) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    image = Image.open(folder_png).convert("RGBA")
    rgba = np.array(image)
    rgb = rgba[..., :3]
    alpha = rgba[..., 3]
    h, s, v = rgb_array_to_hsv(rgb)
    mask = (alpha >= 200) & (s >= 0.10) & (h >= 0.18) & (h <= 0.47) & ~is_yellow_emblem(h, s, v)
    front, back = sample_face_colours_from_mask(rgb, mask)
    if front is None or back is None:
        return SRC_FRONT, SRC_BACK
    return front, back


def mint_y_parent(name: str) -> str | None:
    if name == "Mint-Z":
        candidate = "Mint-Y"
    elif name.startswith("Mint-Z-"):
        candidate = "Mint-Y-" + name[len("Mint-Z-") :]
    else:
        return None
    for root in (Path("/usr/share/icons"), INSTALL_ROOT, Path.home() / ".icons"):
        if (root / candidate / "index.theme").is_file():
            return candidate
    return None


def find_icon_theme_dir(name: str) -> Path | None:
    for root in (Path("/usr/share/icons"), INSTALL_ROOT, Path.home() / ".icons"):
        candidate = root / name
        if (candidate / "index.theme").is_file() or (candidate / "places").is_dir():
            return candidate
    return None


def colours_close(
    left: tuple[int, int, int],
    right: tuple[int, int, int],
    tolerance: int = 2,
) -> bool:
    return all(abs(a - b) <= tolerance for a, b in zip(left, right))


def mint_y_folder_colours(places_dir: Path) -> tuple[tuple[int, int, int], tuple[int, int, int]] | None:
    folder = places_dir / "48" / "folder.png"
    if not folder.is_file():
        return None
    image = Image.open(folder).convert("RGBA")
    rgba = np.array(image)
    mask = rgba[..., 3] >= 200
    counts: dict[tuple[int, int, int], int] = {}
    for pixel in rgba[..., :3][mask]:
        key = (int(pixel[0]), int(pixel[1]), int(pixel[2]))
        counts[key] = counts.get(key, 0) + 1
    if len(counts) < 2:
        return None
    ranked = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    # The front face is the dominant folder colour. Yaru's maroon back is lighter
    # than the grey front, so value alone cannot identify the faces.
    return ranked[0][0], ranked[1][0]


def resolve_icon_path(path: Path) -> Path | None:
    if path.is_symlink():
        target = path.parent / Path(path.readlink()).name
        if target.is_file():
            return target
        resolved = path.resolve()
        return resolved if resolved.is_file() else None
    return path if path.is_file() else None


def transplant_mint_y_emblem(
    recoloured: Image.Image,
    source_image: Image.Image,
    mint_y_image: Image.Image,
) -> Image.Image:
    source = np.array(source_image.convert("RGBA"))
    dest = np.array(recoloured.convert("RGBA"))
    donor = np.array(mint_y_image.convert("RGBA"))
    if source.shape != dest.shape or donor.shape != dest.shape:
        return recoloured
    mask, _src_front, _mix = folder_emblem_mask(source[..., :3], source[..., 3], grow=True)
    if not mask.any():
        return recoloured
    dest[mask] = donor[mask]
    return Image.fromarray(dest, "RGBA")


def write_index_theme(dest: Path, name: str) -> None:
    inherits = ["Mint-Z"]
    parent = mint_y_parent(name)
    if parent:
        inherits.append(parent)
    inherits.extend(["Mint-Y", "Adwaita", "gnome", "hicolor"])
    # Keep unique order.
    seen = []
    for item in inherits:
        if item not in seen:
            seen.append(item)

    directories = []
    for size in PLACE_SIZES:
        directories.append(f"places/{size}")

    lines = [
        "[Icon Theme]",
        f"Name={name}",
        f"Inherits={','.join(seen)}",
        "Comment=Icon theme built for Linux Mint. Uses elements of Vibrancy and Moka.",
        "",
        "Directories=" + ",".join(directories),
        "",
    ]
    for size in PLACE_SIZES:
        scale = 1
        base = size
        if size.endswith("@2x"):
            scale = 2
            base = size[:-3]
        lines.extend(
            [
                f"[places/{size}]",
                f"Size={base}",
                *(["Scale=2"] if scale == 2 else []),
                "Context=Places",
                "Type=Fixed",
                "",
            ]
        )
    dest.write_text("\n".join(lines), encoding="utf-8")


def copy_places(src_places: Path, dst_places: Path) -> None:
    if dst_places.exists():
        shutil.rmtree(dst_places)
    shutil.copytree(src_places, dst_places, symlinks=True)


def recolor_places(
    places_dir: Path,
    src_front: tuple[int, int, int],
    src_back: tuple[int, int, int],
    dst_front: tuple[int, int, int],
    dst_back: tuple[int, int, int],
    dst_paper: tuple[int, int, int] = SRC_PAPER,
    dst_emblem: tuple[int, int, int] = SRC_EMBLEM,
    mint_y_places: Path | None = None,
) -> int:
    changed = 0
    for size in PLACE_SIZES:
        size_dir = places_dir / size
        if not size_dir.is_dir():
            continue
        for path in sorted(size_dir.iterdir()):
            if path.is_symlink() or not path.is_file():
                continue
            if path.suffix.lower() != ".png":
                continue
            if path.name in SKIP_FILES:
                continue
            image = Image.open(path)
            # Skip yellow bookmark/favourite folders; they are not green in Mint-Z.
            opaque = [px for px in image.convert("RGBA").getdata() if px[3] > 200]
            if opaque:
                yellow = 0
                green = 0
                for r, g, b, a in opaque:
                    h, s, v = rgb_to_hsv((r, g, b))
                    if 0.12 <= h <= 0.20 and s >= 0.40 and v >= 0.45:
                        yellow += 1
                    elif s >= 0.10 and 0.18 <= h <= 0.47:
                        green += 1
                if yellow > green:
                    continue
            desktop = path.name == "user-desktop.png"
            recoloured = recolor_image(
                image,
                src_front,
                src_back,
                dst_front,
                dst_back,
                dst_paper,
                dst_emblem,
                grow_emblem=not desktop,
            )
            if mint_y_places is not None and not desktop:
                mint_y_path = resolve_icon_path(mint_y_places / size / path.name)
                if mint_y_path is not None:
                    recoloured = transplant_mint_y_emblem(
                        recoloured, image, Image.open(mint_y_path)
                    )
            recoloured.save(path)
            changed += 1
    return changed


def update_icon_cache(theme_dir: Path) -> None:
    cache = theme_dir / "icon-theme.cache"
    if cache.exists():
        cache.unlink()
    tool = shutil.which("gtk-update-icon-cache")
    if tool:
        subprocess.run([tool, "-f", "-t", str(theme_dir)], check=False)


def build_theme(
    name: str,
    output: Path | None = None,
    color: tuple[int, int, int] | None = None,
    front: tuple[int, int, int] | None = None,
    back: tuple[int, int, int] | None = None,
    paper: tuple[int, int, int] | None = None,
    emblem: tuple[int, int, int] | None = None,
    boost: bool = True,
) -> Path:
    src_places = SOURCE_THEME / "places"
    if not src_places.is_dir():
        raise SystemExit(f"Mint-Z places directory not found: {src_places}")

    dest = output if output is not None else INSTALL_ROOT / name
    dest.mkdir(parents=True, exist_ok=True)

    src_front, src_back = sample_face_colours(src_places / "48" / "folder.png")
    if front is not None and back is not None:
        dst_front, dst_back = front, back
    elif color is not None:
        dst_back = boost_saturation(color) if boost else color
        dst_front = derive_front(dst_back)
    else:
        raise SystemExit("provide --front and --back, or --color")

    dst_paper = paper if paper is not None else SRC_PAPER
    dst_emblem = emblem if emblem is not None else SRC_EMBLEM

    copy_places(src_places, dest / "places")
    mint_y_places = None
    parent = mint_y_parent(name)
    if parent:
        theme_dir = find_icon_theme_dir(parent)
        if theme_dir is not None and (theme_dir / "places").is_dir():
            sampled = mint_y_folder_colours(theme_dir / "places")
            if sampled is not None:
                sampled_pair = {sampled[0], sampled[1]}
                dest_pair_match = (
                    any(colours_close(sampled[0], colour) for colour in (dst_front, dst_back))
                    and any(colours_close(sampled[1], colour) for colour in (dst_front, dst_back))
                )
                if dest_pair_match and len(sampled_pair) >= 1:
                    mint_y_places = theme_dir / "places"
    changed = recolor_places(
        dest / "places",
        src_front,
        src_back,
        dst_front,
        dst_back,
        dst_paper,
        dst_emblem,
        mint_y_places=mint_y_places,
    )
    write_index_theme(dest / "index.theme", name)
    update_icon_cache(dest)

    print(f"Wrote {dest}")
    print(f"  back  #{dst_back[0]:02x}{dst_back[1]:02x}{dst_back[2]:02x}")
    print(f"  front #{dst_front[0]:02x}{dst_front[1]:02x}{dst_front[2]:02x}")
    print(f"  paper #{dst_paper[0]:02x}{dst_paper[1]:02x}{dst_paper[2]:02x}")
    print(f"  emblem #{dst_emblem[0]:02x}{dst_emblem[1]:02x}{dst_emblem[2]:02x}")
    print(f"  recoloured {changed} place icons")
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Generate a Mint-Z colour icon theme. Use --front and --back for "
            "independent folder faces, or --color for the darker back-folder colour. "
            "--paper and --emblem set the interior sheet and engraved glyph."
        )
    )
    parser.add_argument("--color", type=parse_hex, help="Darker/back-folder colour as hex, e.g. '#000000'")
    parser.add_argument("--front", "--folder", dest="front", type=parse_hex, help="Front-folder colour as hex, e.g. '#b8d8eb'")
    parser.add_argument("--back", "--backfolder", dest="back", type=parse_hex, help="Back-folder colour as hex, e.g. '#004988'")
    parser.add_argument("--paper", type=parse_hex, help="Interior paper colour as hex, e.g. '#ff7446'")
    parser.add_argument("--emblem", type=parse_hex, help="Folder emblem colour as hex, e.g. '#4a4a4a'")
    parser.add_argument("--name", required=True, help="Theme name, e.g. 'Mint-Z-Black'")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional output directory. Defaults to ~/.local/share/icons/<name>",
    )
    parser.add_argument(
        "--no-boost",
        action="store_true",
        help="Keep --color as given instead of boosting saturation",
    )
    args = parser.parse_args(argv)
    if "/" in args.name or args.name in {".", ".."}:
        parser.error("--name must be a theme directory name, not a path")
    if (args.front is None) != (args.back is None):
        parser.error("--front and --back must be given together")
    if args.front is None and args.color is None:
        parser.error("provide --front and --back, or --color")
    if args.front is not None and args.color is not None:
        parser.error("use either --front/--back or --color, not both")
    build_theme(
        args.name,
        args.output,
        color=args.color,
        front=args.front,
        back=args.back,
        paper=args.paper,
        emblem=args.emblem,
        boost=not args.no_boost,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
