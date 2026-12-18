"""Práctica 1 (1.º Grado en Medicina): Tensores 3D, Anisotropía y Ventaneo Hounsfield.

Sin experiencia previa requerida: completa únicamente los 3 bloques `# TODO`.
Ejecución en terminal:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import zoom

SEED = 42


def crear_fantoma_toracico_anisotropico(seed: int = SEED) -> tuple[np.ndarray, np.ndarray, tuple[float, float, float]]:
    """Crea un volumen sintético 3D (D, H, W) en Unidades Hounsfield (cero PHI)."""
    rng = np.random.default_rng(seed)
    espaciado = (3.0, 0.75, 0.75)  # mm: (grosor de corte Z, alto Y, ancho X)
    D, H, W = 32, 128, 128

    vol = np.full((D, H, W), -1000.0, dtype=np.float32)  # Aire = -1000 HU
    zz, yy, xx = np.ogrid[:D, :H, :W]

    # Caja torácica simplificada (tejido blando ~ +40 HU) y pulmones (~ -750 HU)
    torso = ((yy - 64) / 44.0) ** 2 + ((xx - 64) / 50.0) ** 2 <= 1.0
    pulmon_izq = ((yy - 64) / 30.0) ** 2 + ((xx - 44) / 18.0) ** 2 <= 1.0
    pulmon_der = ((yy - 64) / 30.0) ** 2 + ((xx - 84) / 18.0) ** 2 <= 1.0
    vol[:, torso[0]] = 40.0
    vol[:, pulmon_izq[0] | pulmon_der[0]] = -750.0

    # Nódulo esférico de radio 6 mm en coordenadas físicas
    dist_mm2 = ((zz - 16) * espaciado[0]) ** 2 + ((yy - 60) * espaciado[1]) ** 2 + ((xx - 44) * espaciado[2]) ** 2
    mascara_nodulo = (dist_mm2 <= 6.0 ** 2).astype(np.uint8)
    vol[mascara_nodulo == 1] = 25.0
    vol += rng.normal(0.0, 8.0, size=vol.shape).astype(np.float32)
    return vol, mascara_nodulo, espaciado


def aplicar_ventaneo_hu(volumen_hu: np.ndarray, wl: float, ww: float) -> np.ndarray:
    """Normaliza Unidades Hounsfield a rango [0, 1] usando nivel (WL) y ancho (WW)."""
    lim_inf = wl - ww / 2.0
    lim_sup = wl + ww / 2.0

    # TODO 1: Recorta `volumen_hu` entre `lim_inf` y `lim_sup` usando `np.clip(...)`
    # y normaliza al rango [0, 1] restando `lim_inf` y dividiendo entre `ww`.
    # Pista: recortado = np.clip(volumen_hu, lim_inf, lim_sup)
    #        return (recortado - lim_inf) / ww
    raise NotImplementedError("Completa el TODO 1: aplica np.clip y normaliza a [0, 1].")


def reescalar_isotropico(volumen: np.ndarray, espaciado: tuple[float, float, float], es_mascara: bool) -> np.ndarray:
    """Convierte el volumen a vóxeles cúbicos de 1.0 x 1.0 x 1.0 mm."""
    factores = tuple(s / 1.0 for s in espaciado)

    # TODO 2: Usa `zoom(volumen, zoom=factores, order=...)`.
    # Si `es_mascara` es True, elige `order=0` (vecino más cercano para no inventar etiquetas);
    # si es False, elige `order=1` (interpolación suave para intensidades continuas).
    raise NotImplementedError("Completa el TODO 2: llama a zoom(...) con order=0 si es máscara o order=1 si es imagen.")


def main() -> None:
    vol, mascara, espaciado = crear_fantoma_toracico_anisotropico()
    print(f"Forma original del tensor 3D (D, H, W): {vol.shape} | espaciado={espaciado} mm")

    vol_iso = reescalar_isotropico(vol, espaciado, es_mascara=False)
    mask_ok = reescalar_isotropico(mascara, espaciado, es_mascara=True)
    # TODO 3: Compara qué pasa si aplicas por error `order=1` a una máscara convertida a decimal:
    # sustituye None por `zoom(mascara.astype(np.float32), zoom=tuple(s / 1.0 for s in espaciado), order=1)`
    mask_mal = None

    pulmon = aplicar_ventaneo_hu(vol_iso, wl=-600.0, ww=1500.0)
    cerebro = aplicar_ventaneo_hu(vol_iso, wl=40.0, ww=80.0)

    print(f"Forma isotrópica (1 mm): {vol_iso.shape}")
    print(f"Valores únicos en máscara correcta (order=0): {np.unique(mask_ok).tolist()}")
    if mask_mal is not None:
        etiquetas_invalidas = float(np.mean((mask_mal > 0) & (mask_mal < 1)))
        print(f"Fracción de vóxeles con etiquetas intermedias inventadas (order=1): {etiquetas_invalidas:.4f}")

    # Guardar figura visual intuitiva del corte central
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
    fig.savefig(Path(__file__).with_name("resultado_alumno_cap01.png"), dpi=150)
    plt.close(fig)
    print("Gráfica guardada en resultado_alumno_cap01.png")


if __name__ == "__main__":
    main()
