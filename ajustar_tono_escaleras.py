#!/usr/bin/env python3
"""
Herramienta editable para ajustar el tono de gris (Catálogo Comex ColorLife 2.0)
sobre las 3 vistas de las escaleras sin perder iluminación, sombras ni textura.

Uso rápido:
  # Listar tonos del catálogo Comex disponibles:
  python3 ajustar_tono_escaleras.py --listar

  # Ajustar a otro tono del catálogo Comex (ej. platino, espatula, alambre, alpacci, cemento):
  python3 ajustar_tono_escaleras.py --tono platino

  # Ajustar a cualquier código HEX personalizado o brillo (+10 más claro, -10 más oscuro):
  python3 ajustar_tono_escaleras.py --tono almeja --brillo 8
  python3 ajustar_tono_escaleras.py --hex "#C0BFC1" --nombre-salida "personalizado"
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CATALOG_PATH = BASE_DIR / "catalogo_comex_grises.json"
ORIG_DIR = BASE_DIR / "imagenes" / "originales"
EDIT_DIR = BASE_DIR / "imagenes" / "editadas"
MASK_DIR = BASE_DIR / "imagenes" / "mascaras"

VIEWS = [
    ("vista1", "vista1_original.jpg", "vista1_gris_claro_almeja_315-02.jpg"),
    ("vista2", "vista2_original.jpg", "vista2_gris_claro_almeja_315-02.jpg"),
    ("vista3", "vista3_original.jpg", "vista3_gris_claro_almeja_315-02.jpg"),
]

# Color base de referencia en las imágenes base editadas (Almeja 315-02: #BBC3C7)
BASE_REF_RGB = (187, 195, 199)


def load_catalog():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_hex(hex_str: str):
    h = hex_str.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Código HEX inválido: {hex_str}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def read_image_rgb(path: Path, width: int, height: int) -> bytearray:
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path),
        "-vf",
        f"scale={width}:{height}",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, check=True)
    return bytearray(res.stdout)


def get_dimensions(path: Path):
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height",
        "-of",
        "csv=p=0",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    w, h = map(int, res.stdout.strip().split(","))
    return w, h


def write_image_rgb(buf: bytearray, width: int, height: int, out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-i",
        "-",
        "-q:v",
        "2",
        str(out_path),
    ]
    subprocess.run(cmd, input=bytes(buf), check=True)


def compute_or_load_mask(view_id: str, orig_path: Path, base_gray_path: Path, width: int, height: int) -> bytearray:
    """
    Genera o carga una máscara suave (0..255) de los escalones comparando la foto
    original (amarillo/ocre) con la base en gris claro (Almeja 315-02).
    """
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    mask_path = MASK_DIR / f"{view_id}_mascara_escalones.png"
    if mask_path.exists():
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(mask_path),
            "-vf",
            f"scale={width}:{height}",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gray",
            "-",
        ]
        res = subprocess.run(cmd, capture_output=True, check=True)
        return bytearray(res.stdout)

    orig_rgb = read_image_rgb(orig_path, width, height)
    gray_rgb = read_image_rgb(base_gray_path, width, height)
    mask = bytearray(width * height)

    for i in range(width * height):
        idx = i * 3
        r1, g1, b1 = orig_rgb[idx], orig_rgb[idx + 1], orig_rgb[idx + 2]
        r2, g2, b2 = gray_rgb[idx], gray_rgb[idx + 1], gray_rgb[idx + 2]
        # Diferencia de calidez entre el escalón ocre original y el escalón gris neutro
        warmth_orig = (r1 - b1) + 0.5 * (g1 - b1)
        warmth_gray = (r2 - b2) + 0.5 * (g2 - b2)
        diff = warmth_orig - warmth_gray
        if diff <= 14:
            val = 0
        elif diff >= 45:
            val = 255
        else:
            val = int((diff - 14) * 255 / (45 - 14))
        mask[i] = val

    # Guardar máscara en PNG mediante ffmpeg para inspección o edición manual
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "gray",
        "-s",
        f"{width}x{height}",
        "-i",
        "-",
        str(mask_path),
    ]
    subprocess.run(cmd, input=bytes(mask), check=True)
    return mask


def clamp(v: float) -> int:
    return max(0, min(255, int(round(v))))


def apply_tone(
    base_gray_rgb: bytearray,
    mask: bytearray,
    target_rgb: tuple[int, int, int],
    brightness_offset: float = 0.0,
) -> bytearray:
    """
    Ajusta el tono de los escalones preservando las sombras y luces reales de cada peldaño.
    Toma como referencia la imagen base en Almeja 315-02 (#BBC3C7) y aplica la relación
    proporcional hacia el nuevo tono del catálogo Comex.
    """
    out = bytearray(base_gray_rgb)
    ref_r, ref_g, ref_b = BASE_REF_RGB
    tgt_r, tgt_g, tgt_b = target_rgb

    scale_r = tgt_r / ref_r
    scale_g = tgt_g / ref_g
    scale_b = tgt_b / ref_b

    n = len(mask)
    for i in range(n):
        alpha = mask[i] / 255.0
        if alpha <= 0.0:
            continue
        idx = i * 3
        r, g, b = base_gray_rgb[idx], base_gray_rgb[idx + 1], base_gray_rgb[idx + 2]
        # Mantener luminancia local y aplicar tinte y claridad del tono objetivo
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        nr = lum * scale_r + brightness_offset
        ng = lum * scale_g + brightness_offset
        nb = lum * scale_b + brightness_offset

        out[idx] = clamp(r * (1.0 - alpha) + nr * alpha)
        out[idx + 1] = clamp(g * (1.0 - alpha) + ng * alpha)
        out[idx + 2] = clamp(b * (1.0 - alpha) + nb * alpha)

    return out


def main():
    parser = argparse.ArgumentParser(
        description="Ajusta el tono de gris Comex en las 3 vistas de la escalera."
    )
    parser.add_argument(
        "--listar",
        action="store_true",
        help="Muestra todos los tonos de gris Comex preconfigurados.",
    )
    parser.add_argument(
        "--tono",
        type=str,
        default="almeja",
        help="Clave del tono en catalogo_comex_grises.json (ej: platino, limosh, almeja, espatula, sombras, alpacci, alambre, clavo, cemento).",
    )
    parser.add_argument(
        "--hex",
        type=str,
        default=None,
        help="Código HEX personalizado (ej: '#C0BFC1') si deseas probar otro color fuera de la lista.",
    )
    parser.add_argument(
        "--brillo",
        type=float,
        default=0.0,
        help="Ajuste fino de luminosidad (-30 a +30). Positivo aclara, negativo oscurece.",
    )
    parser.add_argument(
        "--nombre-salida",
        type=str,
        default=None,
        help="Sufijo para los archivos generados.",
    )

    args = parser.parse_args()
    catalog = load_catalog()
    tonos = catalog["tonos"]

    if args.listar:
        print("Tonos de gris claro/medio en catálogo Comex ColorLife 2.0:")
        print("-" * 78)
        for key, info in tonos.items():
            print(
                f"  {key:10s} | {info['nombre']:18s} | Código: {info['codigo_comex']:7s} | HEX: {info['hex']} | {info['nivel']}"
            )
        return

    if args.hex:
        target_rgb = parse_hex(args.hex)
        slug = args.nombre_salida or args.hex.lstrip("#").lower()
        label = f"Personalizado ({args.hex.upper()})"
    else:
        key = args.tono.lower().strip()
        if key not in tonos:
            print(
                f"Error: El tono '{key}' no está en catalogo_comex_grises.json. Usa --listar para ver opciones.",
                file=sys.stderr,
            )
            sys.exit(1)
        info = tonos[key]
        target_rgb = tuple(info["rgb"])
        codigo_slug = info["codigo_comex"].lower()
        slug = args.nombre_salida or f"{key}_{codigo_slug}"
        label = f"Comex {info['nombre']} {info['codigo_comex']} ({info['hex']})"

    print(f"Aplicando tono: {label} | Ajuste brillo: {args.brillo:+.1f}")
    for view_id, orig_name, base_gray_name in VIEWS:
        orig_path = ORIG_DIR / orig_name
        base_gray_path = EDIT_DIR / base_gray_name
        w, h = get_dimensions(base_gray_path)
        mask = compute_or_load_mask(view_id, orig_path, base_gray_path, w, h)
        base_gray_rgb = read_image_rgb(base_gray_path, w, h)
        out_rgb = apply_tone(base_gray_rgb, mask, target_rgb, args.brillo)
        out_path = EDIT_DIR / f"{view_id}_{slug}.jpg"
        write_image_rgb(out_rgb, w, h, out_path)
        print(f"  -> Guardado: {out_path.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
