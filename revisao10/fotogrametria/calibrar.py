"""Refaz a fotogrametria esparsa em pasta isolada. Não sobrescreve as poses publicadas."""

import argparse
import json
import tempfile
from pathlib import Path

import numpy as np
import pycolmap as pc
from numpy.linalg import norm
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from vistas import LOCAL, MARCAS, controles, preparar, verificar


def mapear(base):
    imagens = base / "imagens"
    preparar(imagens)
    db = base / "base.db"
    saida = base / "modelo"
    saida.mkdir()
    leitor = pc.ImageReaderOptions(camera_model="SIMPLE_RADIAL", default_focal_length_factor=0.88)
    extracao = pc.FeatureExtractionOptions(max_image_size=2250, num_threads=5)
    extracao.sift.peak_threshold = 0.0043
    extracao.sift.max_num_features = 4300
    pc.extract_features(
        db,
        imagens,
        camera_mode=pc.CameraMode.PER_FOLDER,
        reader_options=leitor,
        extraction_options=extracao,
        device=pc.Device.cpu,
    )
    mat = pc.FeatureMatchingOptions(num_threads=6)
    mat.sift.max_ratio = 0.81
    pc.match_exhaustive(db, matching_options=mat, device=pc.Device.cpu)
    op = pc.IncrementalPipelineOptions(random_seed=134, num_threads=6, min_model_size=5)
    op.mapper.init_min_num_inliers = 60
    op.mapper.init_min_tri_angle = 11
    op.mapper.abs_pose_min_num_inliers = 20
    lotes = pc.incremental_mapping(db, imagens, saida, op)
    if not lotes:
        raise ValueError("Não foi possível determinar as câmeras.")
    return max(lotes.values(), key=lambda r: r.num_reg_images())


def raio(cam, uv):
    o, r, c = cam
    v = r.T @ np.r_[c.cam_from_img(uv), 1]
    return o, v / norm(v)


def triangular(raios):
    """Aproxima o ponto comum aos raios minimizando as distâncias transversais."""
    o, v = map(np.array, zip(*raios))
    m = np.eye(3)[None] - v[:, :, None] * v[:, None, :]
    b = (m @ o[:, :, None]).reshape(-1)
    a = m.reshape(-1, 3)
    x = np.linalg.lstsq(a, b, rcond=None)[0]
    if len(raios) > 3:
        mediana = np.median(norm((a @ x - b).reshape(-1, 3), axis=1))
        x = least_squares(lambda q: a @ q - b, x, loss="soft_l1", f_scale=max(1e-5, mediana * 0.45)).x
    return x


def alinhar(cams):
    obs = [(k, i, uv) for k, i, uv in controles() if k in cams]
    ids = sorted({i for k, i, uv in obs})
    if len(ids) < 3:
        raise ValueError("Faltam furos de referência para situar a placa.")
    p0 = np.array([triangular([raio(cams[k], uv) for k, i, uv in obs if i == j]) for j in ids])
    a = p0 - p0.mean(axis=0)
    b = MARCAS[ids] - MARCAS[ids].mean(axis=0)
    u, w, vt = np.linalg.svd(b.T @ a)
    r = u @ vt
    if np.linalg.det(r) > 0:
        # A prancha tem X à direita, Y para baixo e Z para fora.
        r[-1] *= -1
    s = w.sum() / np.sum(a * a)
    t = MARCAS[ids].mean(axis=0) - s * (r @ p0.mean(axis=0))
    centros, vetores = map(np.array, zip(*(raio(cams[k], uv) for k, i, uv in obs)))
    alvos = MARCAS[[i for k, i, uv in obs]]

    def aplicar(x):
        return s * np.exp(x[0]), Rotation.from_rotvec(x[1:4]).as_matrix() @ r, t + x[4:]

    def desvios(x):
        escala, giro, tr = aplicar(x)
        o = escala * centros @ giro.T + tr
        v = vetores @ giro.T
        return (o - v * (o[:, 2] / v[:, 2])[:, None] - alvos)[:, :2].ravel()

    fit = least_squares(desvios, np.zeros(7), loss="soft_l1", f_scale=0.15)
    if not fit.success:
        raise ValueError(fit.message)
    esc, rot, desl = aplicar(fit.x)
    return {
        k: (esc * rot @ centro + desl, r0 @ rot.T, cam.params, cam.width, cam.height)
        for k, (centro, r0, cam) in cams.items()
    }


def reconstituir(rec):
    print(rec.summary())
    livres = {
        im.name: (im.projection_center(), im.cam_from_world().matrix()[:, :3], rec.cameras[im.camera_id])
        for im in rec.images.values()
        if im.has_pose
    }
    final = {}
    # A placa muda de lugar em relação à mesa. Cada clipe recebe uma similaridade própria.
    for tag in ("v53", "v54", "v56"):
        final.update(alinhar({k: v for k, v in livres.items() if k.startswith(tag)}))
    # As fotos compartilham a solução das tomadas 53 e 56. A 01 não passa no registro métrico.
    conjunto = alinhar({k: v for k, v in livres.items() if not k.startswith(("v54", "f01", "f10"))})
    final.update({k: v for k, v in conjunto.items() if k.startswith("f")})
    return final


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--modelo", type=Path, help="Usar uma reconstrução COLMAP existente.")
    args = ap.parse_args()
    LOCAL.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="mapa-", dir=LOCAL))
    print("Pasta do novo registro", tmp, flush=True)
    rec = pc.Reconstruction(args.modelo) if args.modelo else mapear(tmp)
    novas = reconstituir(rec)
    verificar(novas)
    out = tmp / "poses.json"
    out.write_text(
        json.dumps(
            {k: [o.tolist(), r.tolist(), p.tolist(), w, h] for k, (o, r, p, w, h) in sorted(novas.items())}
        )
        + "\n"
    )
    print(len(novas), "vistas em", out)
