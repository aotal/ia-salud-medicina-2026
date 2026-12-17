"""Solución verificada Práctica 1 (1.º Grado en Medicina): Tensores, Anisotropía y Ventaneo."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    plt = None
import numpy as np
from scipy.ndimage import zoom

SEED = 42


def crear_fantoma_toracico_anisotropico(seed: int = SEED) -> tuple[np.ndarray, np.ndarray, tuple[float, float, float]]:
    rng = np.random.default_rng(seed)
    espaciado = (3.0, 0.75, 0.75)
    D, H, W = 32, 128, 128
    vol = np.full((D, H, W), -1000.0, dtype=np.float32)
    zz, yy, xx = np.ogrid[:D, :H, :W]
    torso = ((yy - 64) / 44.0) ** 2 + ((xx - 64) / 50.0) ** 2 <= 1.0
    pulmon_izq = ((yy - 64) / 30.0) ** 2 + ((xx - 44) / 18.0) ** 2 <= 1.0
    pulmon_der = ((yy - 64) / 30.0) ** 2 + ((xx - 84) / 18.0) ** 2 <= 1.0
    vol[:, torso[0]] = 40.0
    vol[:, pulmon_izq[0] | pulmon_der[0]] = -750.0

    dist_mm2 = ((zz - 16) * espaciado[0]) ** 2 + ((yy - 60) * espaciado[1]) ** 2 + ((xx - 44) * espaciado[2]) ** 2
    mascara_nodulo = (dist_mm2 <= 6.0 ** 2).astype(np.uint8)
    vol[mascara_nodulo == 1] = 25.0
    vol += rng.normal(0.0, 8.0, size=vol.shape).astype(np.float32)
    return vol, mascara_nodulo, espaciado


def aplicar_ventaneo_hu(volumen_hu: np.ndarray, wl: float, ww: float) -> np.ndarray:
    lim_inf = wl - ww / 2.0
    lim_sup = wl + ww / 2.0
    recortado = np.clip(volumen_hu, lim_inf, lim_sup)
    return (recortado - lim_inf) / ww


def reescalar_isotropico(volumen: np.ndarray, espaciado: tuple[float, float, float], es_mascara: bool) -> np.ndarray:
    factores = tuple(s / 1.0 for s in espaciado)
    return zoom(volumen, zoom=factores, order=0 if es_mascara else 1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cuda", action="store_true", help="Ejecuta filtro 3D opcional en GPU PyTorch")
    args = parser.parse_args()

    vol, mascara, espaciado = crear_fantoma_toracico_anisotropico()
    vol_iso = reescalar_isotropico(vol, espaciado, es_mascara=False)
    mask_ok = reescalar_isotropico(mascara, espaciado, es_mascara=True)
    mask_mal = zoom(mascara.astype(np.float32), zoom=tuple(s / 1.0 for s in espaciado), order=1)

    pulmon = aplicar_ventaneo_hu(vol_iso, wl=-600.0, ww=1500.0)
    cerebro = aplicar_ventaneo_hu(vol_iso, wl=40.0, ww=80.0)

    vol_orig_mm3 = float(np.sum(mascara) * np.prod(espaciado))
    vol_iso_mm3 = float(np.sum(mask_ok) * 1.0)
    err_rel = abs(vol_iso_mm3 - vol_orig_mm3) / vol_orig_mm3
    frac_invalidas = float(np.mean((mask_mal > 0) & (mask_mal < 1)))

    res = {
        "seed": SEED,
        "forma_original": list(vol.shape),
        "forma_isotropica": list(vol_iso.shape),
        "valores_unicos_mascara_order0": [int(v) for v in np.unique(mask_ok)],
        "fraccion_etiquetas_invalidas_order1": round(frac_invalidas, 6),
        "volumen_original_mm3": round(vol_orig_mm3, 2),
        "volumen_isotropico_mm3": round(vol_iso_mm3, 2),
        "error_relativo_volumen": round(err_rel, 6),
        "rango_ventana_pulmon": [round(float(pulmon.min()), 4), round(float(pulmon.max()), 4)],
        "rango_ventana_tejido": [round(float(cerebro.min()), 4), round(float(cerebro.max()), 4)],
    }

    if args.cuda:
        import torch
        import torch.nn.functional as F
        if torch.cuda.is_available():
            t = torch.from_numpy(pulmon).unsqueeze(0).unsqueeze(0).cuda()
            k = torch.ones((1, 1, 3, 3, 3), device="cuda") / 27.0
            out = F.conv3d(t, k, padding=1)
            res["cuda_conv3d_media"] = round(float(out.mean().item()), 6)
            res["cuda_device"] = torch.cuda.get_device_name(0)

    out_dir = Path(__file__).parent
    (out_dir / "solucion_referencia.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    if plt is not None:
        z_mid = vol_iso.shape[0] // 2
        fig, axes = plt.subplots(1, 3, figsize=(10, 3.3))
        axes[0].imshow(pulmon[z_mid], cmap="gray")
        axes[0].set_title("Ventana pulmonar\n(WL=-600, WW=1500)")
        axes[1].imshow(cerebro[z_mid], cmap="gray")
        axes[1].set_title("Ventana tejido blando\n(WL=40, WW=80)")
        axes[2].imshow(mask_ok[z_mid], cmap="Greens")
        axes[2].set_title("Máscara del nódulo\n(order=0, valores 0 o 1)")
        for ax in axes:
            ax.axis("off")
        fig.tight_layout()
        fig.savefig(out_dir / "resultado_verificado_cap01.png", dpi=150)
        plt.close(fig)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
