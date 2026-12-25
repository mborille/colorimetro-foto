"""Testes: vetores de Sharma (CIEDE2000) e recuperacao de cor em foto sintetica."""
import io
import struct

import numpy as np
from PIL import Image
import colorimetro_foto as cf

SHARMA = [
    ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
    ((50.0, 3.1571, -77.2803), (50.0, 0.0, -82.7485), 2.8615),
    ((50.0, 2.8361, -74.0200), (50.0, 0.0, -82.7485), 3.4412),
    ((50.0, 0.0, 0.0), (50.0, -1.0, 2.0), 2.3669),
    ((50.0, 2.5, 0.0), (50.0, 0.0, -2.5), 4.3065),
    ((50.0, 2.5, 0.0), (73.0, 25.0, -18.0), 27.1492),
    ((50.0, 2.5, 0.0), (61.0, -5.0, 29.0), 22.8977),
    ((50.0, 2.5, 0.0), (56.0, -27.0, -3.0), 31.9030),
    ((50.0, 2.5, 0.0), (58.0, 24.0, 15.0), 19.4535),
    ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
    ((2.0776, 0.0795, -1.1350), (0.9033, -0.0636, -0.5514), 0.9082),
]

def test_sharma():
    for l1, l2, esperado in SHARMA:
        assert abs(cf.delta_e00(l1, l2) - esperado) < 1e-3, (l1, l2)
        assert abs(cf.delta_e00(l2, l1) - esperado) < 1e-3

def test_roundtrip_lab_srgb():
    for rgb in [(200, 190, 170), (255, 255, 255), (30, 60, 90)]:
        lab = cf.linear_rgb_to_lab(cf.srgb_to_linear(np.array(rgb)))
        assert tuple(cf.lab_to_srgb8(lab)) == rgb

def _foto(lab_dente, ganhos, expo):
    lin_dente = np.array(cf.lab_to_srgb8(lab_dente), float)
    lin_dente = cf.srgb_to_linear(lin_dente)
    cartao = np.array([0.18, 0.18, 0.18])
    img = np.zeros((200, 400, 3), np.uint8)
    for (x0, lin) in [(0, cartao), (200, lin_dente)]:
        c = cf.linear_to_srgb(lin * np.array(ganhos) * expo)
        img[:, x0:x0 + 200] = c.astype(np.uint8)
    return Image.fromarray(img)

def test_recuperacao_sob_luz_colorida():
    # alvo = Lab do dente ja quantizado em 8 bits (a foto neutra deve devolver ~0)
    rgb = cf.lab_to_srgb8((74.0, 2.0, 18.0))
    alvo = tuple(cf.linear_rgb_to_lab(cf.srgb_to_linear(np.array(rgb))))
    casos = [((1, 1, 1), 1.0, 0.25), ((0.8, 1.0, 1.25), 1.0, 0.6),
             ((1.2, 1.0, 0.7), 1.3, 0.6), ((0.8, 1.0, 1.25), 0.7, 1.3)]
    # tolerancias maiores quando a luz escura quantiza canais em poucos niveis
    for ganhos, expo, tol in casos:
        m = cf.measure(_foto((74.0, 2.0, 18.0), ganhos, expo), (20, 20, 160, 160), (220, 20, 160, 160), alvo)
        assert m.delta_e00 < tol, (ganhos, expo, m.delta_e00)
        assert not m.warnings

def test_aviso_cartao_estourado():
    img = Image.new("RGB", (100, 100), (255, 255, 255))
    m = cf.measure(img, (0, 0, 50, 50), (50, 50, 50, 50))
    assert any("estourados" in w for w in m.warnings)

def _perfil_display_p3() -> bytes:
    """Perfil ICC minimo do Display P3 (primarias adaptadas a D50, curva do sRGB)."""
    s15 = lambda v: struct.pack(">i", int(round(v * 65536)))
    xyz = lambda x, y, z: b"XYZ " + bytes(4) + s15(x) + s15(y) + s15(z)
    curva = b"para" + bytes(4) + struct.pack(">HH", 3, 0) + b"".join(
        s15(v) for v in (2.4, 1 / 1.055, 0.055 / 1.055, 1 / 12.92, 0.04045)
    )
    txt = "Display P3".encode("utf-16-be")
    mluc = b"mluc" + bytes(4) + struct.pack(">II", 1, 12) + b"enUS" + struct.pack(">II", len(txt), 28) + txt
    tags = [
        (b"desc", mluc), (b"cprt", mluc), (b"wtpt", xyz(0.9642, 1.0, 0.8249)),
        (b"rXYZ", xyz(0.51512, 0.2412, -0.00105)), (b"gXYZ", xyz(0.29198, 0.69225, 0.04189)),
        (b"bXYZ", xyz(0.1571, 0.06657, 0.78407)),
        (b"rTRC", curva), (b"gTRC", curva), (b"bTRC", curva),
    ]
    pos, tabela, dados = 128 + 4 + 12 * len(tags), b"", b""
    for nome, conteudo in tags:
        conteudo += bytes(-len(conteudo) % 4)
        tabela += nome + struct.pack(">II", pos + len(dados), len(conteudo))
        dados += conteudo
    corpo = struct.pack(">I", len(tags)) + tabela + dados
    cab = struct.pack(">I", 128 + len(corpo)) + bytes(4) + struct.pack(">I", 0x04000000) + b"mntrRGB XYZ "
    cab += struct.pack(">6H", 2026, 1, 1, 0, 0, 0) + b"acsp" + bytes(28) + s15(0.9642) + s15(1.0) + s15(0.8249)
    return cab + bytes(128 - len(cab)) + corpo


# linear sRGB -> linear Display P3 (as duas em D65)
_SRGB_P3 = np.array([[0.8224621, 0.1775380, 0.0], [0.0331942, 0.9668058, 0.0], [0.0170826, 0.0723974, 0.9105199]])


def _foto_p3(lab_dente):
    dente = cf.srgb_to_linear(np.array(cf.lab_to_srgb8(lab_dente), float))
    img = np.zeros((200, 400, 3), np.uint8)
    for x0, lin in [(0, np.array([0.18, 0.18, 0.18])), (200, dente)]:
        img[:, x0:x0 + 200] = cf.linear_to_srgb(_SRGB_P3 @ lin).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, "PNG", icc_profile=_perfil_display_p3())
    buf.seek(0)
    return Image.open(buf)


def test_foto_em_display_p3():
    alvo = tuple(cf.linear_rgb_to_lab(cf.srgb_to_linear(np.array(cf.lab_to_srgb8((74.0, 2.0, 18.0))))))
    foto, cx, dx = _foto_p3((74.0, 2.0, 18.0)), (20, 20, 160, 160), (220, 20, 160, 160)
    assert cf.measure(foto, cx, dx, alvo).delta_e00 < 0.4
    # ignorar o perfil (como na versao 0.1.0) da um erro grande
    sem = Image.fromarray(np.asarray(foto.convert("RGB")))
    assert cf.measure(sem, cx, dx, alvo).delta_e00 > 1.2


def test_orientacao_exif(tmp_path=None):
    import os, tempfile
    pasta = str(tmp_path) if tmp_path else tempfile.mkdtemp()
    base = Image.fromarray(np.dstack([np.tile(np.arange(60, dtype=np.uint8) * 4, (40, 1))] * 3))
    ex = Image.Exif(); ex[0x0112] = 6  # celular na vertical
    cam = os.path.join(pasta, "girada.png")
    base.save(cam, exif=ex)
    assert cf.load_photo(cam).size == (40, 60)


if __name__ == "__main__":
    for nome, f in list(globals().items()):
        if nome.startswith("test_"):
            f(); print("ok", nome)
