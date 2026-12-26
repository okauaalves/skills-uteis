#!/usr/bin/env python3
"""Compara o recorte de um texto com fontes gratuitas e mostra as mais parecidas. Não usa rede.

uso: identificar.py recorte.png "Texto exato do recorte" [--saida comparacao.png]
"""
import argparse, json, sys
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps
except ImportError:
    sys.exit("erro: instale o Pillow (pip install pillow)")

FONTES = Path(__file__).resolve().parent.parent / "fontes"
ALTURA = 64


def nome(arquivo):
    base, _, peso, _ = arquivo.stem.rsplit("-", 3)
    return base.replace("-", " ").title().replace("Dm ", "DM ").replace("Pt ", "PT "), int(peso)


def tinta(img):
    """Devolve só o texto, em branco sobre preto, recortado rente."""
    g = ImageOps.autocontrast(img.convert("L"))
    l, a = g.size
    borda = [g.getpixel((x, y)) for x in range(l) for y in (0, a - 1)]
    borda += [g.getpixel((x, y)) for y in range(a) for x in (0, l - 1)]
    if sorted(borda)[len(borda) // 2] > 127:  # texto escuro em fundo claro
        g = ImageOps.invert(g)
    g = g.point(lambda v: 0 if v < 60 else 255 if v > 195 else int((v - 60) * 255 / 135))
    caixa = g.point(lambda v: 255 if v > 90 else 0).getbbox()
    if not caixa:
        raise ValueError("não encontrei texto na imagem")
    return g.crop(caixa)


def renderizar(fonte, texto, espaco=0.0):
    """Desenha o texto; espaco é o afastamento extra entre letras, em pixels."""
    f = ImageFont.truetype(str(fonte), 160)
    x0, y0, x1, y1 = f.getbbox(texto)
    extra = int(abs(espaco) * len(texto))
    img = Image.new("L", (x1 - x0 + extra + 80, y1 - y0 + 80), 0)
    d = ImageDraw.Draw(img)
    if not espaco:
        d.text((40 - x0, 40 - y0), texto, font=f, fill=255)
    else:
        for i, letra in enumerate(texto):
            d.text((40 - x0 + f.getlength(texto[:i]) + i * espaco, 40 - y0), letra, font=f, fill=255)
    return tinta_clara(img)


def ajustar(fonte, texto, alvo):
    """Descobre o espaçamento que faz a largura bater com a do print (prints com letter-spacing)."""
    base = renderizar(fonte, texto)
    if len(texto) < 2:
        return base, 0.0
    falta = alvo.width / alvo.height * base.height - base.width
    espaco = max(-5.0, min(40.0, falta / (len(texto) - 1)))
    return (renderizar(fonte, texto, espaco), espaco) if abs(espaco) > 2 else (base, 0.0)


def tinta_clara(img):
    caixa = img.point(lambda v: 255 if v > 90 else 0).getbbox()
    return img.crop(caixa)


def parecenca(alvo, outro):
    """0 a 1: sobreposição do desenho, com penalidade para largura diferente."""
    pa, po = alvo.width / alvo.height, outro.width / outro.height
    largura = max(1, round(ALTURA * pa))
    a = alvo.resize((largura, ALTURA), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
    b = outro.resize((largura, ALTURA), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
    menor = sum(ImageChops.darker(a, b).histogram()[v] * v for v in range(256))
    maior = sum(ImageChops.lighter(a, b).histogram()[v] * v for v in range(256))
    proporcao = min(pa, po) / max(pa, po)
    return (menor / maior if maior else 0) * proporcao ** 1.5


def identificar(img, texto, quantas=5):
    alvo = tinta(img)
    melhores = {}
    for arq in sorted(FONTES.glob("*.woff2")):
        familia, peso = nome(arq)
        nota, espaco = parecenca(alvo, renderizar(arq, texto)), 0.0
        desenho, ajuste = ajustar(arq, texto, alvo)
        if ajuste:
            # o espaçamento ajustado vale um pouco menos que o natural da fonte
            ajustada = parecenca(alvo, desenho) * (1 - abs(ajuste) / 800)
            if ajustada > nota:
                nota, espaco = ajustada, ajuste
        if nota > melhores.get(familia, (0,))[0]:
            melhores[familia] = (nota, peso, arq, espaco)
    ordem = sorted(melhores.items(), key=lambda kv: -kv[1][0])[:quantas]
    return alvo, [(f, n, p, a, e) for f, (n, p, a, e) in ordem]


def quadro(alvo, achadas, texto, saida):
    """Imagem lado a lado: o recorte em cima e as candidatas embaixo."""
    rotulo = ImageFont.truetype(str(FONTES / "inter-latin-400-normal.woff2"), 18)
    linhas = [("Seu print", ImageOps.invert(alvo))]
    for i, (f, n, p, a, e) in enumerate(achadas, 1):
        linhas.append((f"{i}. {f} {p}  (semelhança {n:.0%})", ImageOps.invert(renderizar(a, texto, e))))
    linhas = [(r, im.resize((max(1, round(im.width * ALTURA / im.height)), ALTURA), Image.LANCZOS)) for r, im in linhas]
    largura = max(420, max(im.width for _, im in linhas) + 48)
    tela = Image.new("L", (largura, len(linhas) * 118 + 12), 255)
    d = ImageDraw.Draw(tela)
    for i, (r, im) in enumerate(linhas):
        d.text((24, 12 + i * 118), r, font=rotulo, fill=80)
        tela.paste(im, (24, 42 + i * 118))
        d.line((24, 120 + i * 118, largura - 24, 120 + i * 118), fill=215)
    tela.save(saida)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("imagem")
    ap.add_argument("texto")
    ap.add_argument("--saida", default="comparacao.png")
    x = ap.parse_args(argv)
    try:
        if not x.texto.strip() or len(x.texto) > 60:
            raise ValueError("informe o texto do recorte, com até 60 caracteres e em uma linha")
        if Path(x.saida).exists():
            raise ValueError(f"{x.saida} já existe; escolha outro nome")
        with Image.open(x.imagem) as img:
            img = ImageOps.exif_transpose(img)
            if img.width * img.height > 4_000_000:
                raise ValueError("imagem grande demais: recorte só o texto")
            alvo, achadas = identificar(img, x.texto.strip())
        quadro(alvo, achadas, x.texto.strip(), x.saida)
    except (OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    resultado = "provável" if achadas[0][1] >= 0.75 else "apenas parecidas: a fonte pode não estar na lista"
    print(json.dumps({"resultado": resultado, "comparacao": x.saida, "altura_do_texto_px": alvo.height,
                      "candidatas": [{"fonte": f, "peso": p, "semelhanca": round(n, 3)} for f, n, p, _, _ in achadas]},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
