#!/usr/bin/env python3
"""Mostra os dados escondidos numa foto e salva uma cópia sem eles. Não usa rede.

uso: limpar.py foto.jpg [mais fotos...] [--so-ver]
A original nunca é alterada; a cópia vira foto-limpa.jpg ao lado dela.
"""
import argparse, json, sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("erro: instale o Pillow (pip install pillow)")

FORMATOS = {"JPEG", "PNG", "WEBP"}


def achar(img):
    """Lista em português o que a foto revela além da imagem."""
    exif = img.getexif()
    achados = []
    if exif.get_ifd(0x8825):
        achados.append("localização GPS de onde foi tirada")
    if exif.get(0x010F) or exif.get(0x0110):
        achados.append(f"aparelho: {str(exif.get(0x010F, '')).strip()} {str(exif.get(0x0110, '')).strip()}".strip())
    sub = exif.get_ifd(0x8769)
    if exif.get(0x0132) or sub.get(0x9003):
        achados.append("data e hora")
    if exif.get(0x013B) or exif.get(0x8298) or sub.get(0xA430):
        achados.append("nome do autor ou dono")
    if sub.get(0xA431) or sub.get(0xA435):
        achados.append("número de série do aparelho ou da lente")
    if exif.get(0x0131):
        achados.append("programa usado na edição")
    if any(k in img.info for k in ("xmp", "XML:com.adobe.xmp", "photoshop")):
        achados.append("histórico de edição (XMP/Photoshop)")
    if "comment" in img.info or getattr(img, "text", None):
        achados.append("comentários ou textos embutidos")
    if exif and not achados:
        achados.append("outros dados da câmera")
    return achados


def limpar(caminho, so_ver=False):
    caminho = Path(caminho)
    with Image.open(caminho) as img:
        formato = img.format
        if formato not in FORMATOS:
            raise ValueError(f"formato {formato} não suportado; use JPG, PNG ou WEBP")
        if getattr(img, "is_animated", False):
            raise ValueError("imagem animada não é suportada")
        r = {"arquivo": caminho.name, "encontrado": achar(img)}
        if so_ver:
            return r
        saida = caminho.with_name(f"{caminho.stem}-limpa{caminho.suffix}")
        if saida.exists():
            raise ValueError(f"{saida.name} já existe")
        girada = img.getexif().get(0x0112, 1) != 1
        nova = ImageOps.exif_transpose(img) if girada else img
        nova.load()
        perfil = img.info.get("icc_profile")
        transparencia = nova.info.get("transparency")
        nova.info = {} if transparencia is None else {"transparency": transparencia}
        nova.getexif().clear()
        opcoes = {"icc_profile": perfil}
        if formato == "JPEG":
            opcoes.update(quality=95 if girada else "keep", comment=b"")
        elif formato == "WEBP":
            opcoes.update(quality=95)
        nova.save(saida, formato, **opcoes)
    with Image.open(saida) as conferida:
        sobrou = achar(conferida)
    if sobrou:
        saida.unlink()
        raise ValueError(f"não consegui remover: {', '.join(sobrou)}")
    return {**r, "copia": saida.name}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fotos", nargs="+")
    ap.add_argument("--so-ver", action="store_true", help="só mostra, sem criar cópia")
    x = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    saida, falhou = [], False
    for f in x.fotos:
        try:
            saida.append(limpar(f, x.so_ver))
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as e:
            saida.append({"arquivo": Path(f).name, "erro": str(e)})
            falhou = True
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return 1 if falhou else 0


if __name__ == "__main__":
    sys.exit(main())
