#!/usr/bin/env python3
"""Lê um Pix copia e cola ou a linha digitável de um boleto e mostra o que está escrito no código.

Não usa rede, não paga nada e não garante que a cobrança é verdadeira.
uso: conferir.py "codigo"   (ou pela entrada padrão)
"""
import datetime as dt
import json
import re
import sys

BANCOS = {"001": "Banco do Brasil", "033": "Santander", "041": "Banrisul", "077": "Inter", "104": "Caixa",
          "208": "BTG Pactual", "212": "Banco Original", "237": "Bradesco", "260": "Nubank", "290": "PagSeguro",
          "323": "Mercado Pago", "336": "C6", "341": "Itaú", "380": "PicPay", "422": "Safra", "748": "Sicredi",
          "756": "Sicoob"}
SEGMENTOS = {"1": "prefeitura", "2": "saneamento", "3": "energia ou gás", "4": "telecomunicações",
             "5": "órgão do governo", "6": "carnê de empresa", "7": "multa de trânsito", "9": "banco"}
AVISO = ("O código estar bem formado não prova que a cobrança é verdadeira. Antes de confirmar, "
         "compare o nome de quem recebe, mostrado pelo app do seu banco, com quem você quer pagar.")


class Erro(ValueError):
    pass


def crc16(texto):
    crc = 0xFFFF
    for byte in texto.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return f"{crc:04X}"


def campos(texto):
    """Lê a estrutura id(2) tamanho(2) valor usada no Pix."""
    i, saida = 0, {}
    while i < len(texto):
        cab = texto[i:i + 4]
        if not re.fullmatch(r"\d{4}", cab):
            raise Erro("o código Pix está quebrado ou incompleto")
        fim = i + 4 + int(cab[2:])
        if fim > len(texto) or cab[:2] in saida:
            raise Erro("o código Pix está quebrado ou incompleto")
        saida[cab[:2]] = texto[i + 4:fim]
        i = fim
    return saida


def tipo_chave(chave):
    if re.fullmatch(r"[^@\s]+@[^@\s]+", chave):
        return "e-mail"
    if re.fullmatch(r"\+\d{10,14}", chave):
        return "telefone"
    if re.fullmatch(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", chave):
        return "chave aleatória"
    return {11: "CPF", 14: "CNPJ"}.get(len(chave) if chave.isdigit() else 0, "não reconhecida")


def pix(codigo):
    c = campos(codigo)
    if c.get("00") != "01" or codigo[-8:-4] != "6304":
        raise Erro("não é um Pix copia e cola completo")
    contas = [campos(c[k]) for k in map(str, range(26, 52)) if k in c]
    conta = next((x for x in contas if x.get("00", "").lower() == "br.gov.bcb.pix"), None)
    if conta is None:
        raise Erro("o código não tem dados de Pix")
    integro = crc16(codigo[:-4]) == codigo[-4:].upper()
    r = {"tipo": "pix", "integro": integro, "nome_no_codigo": c.get("59"), "cidade": c.get("60"),
         "valor": f"{float(c['54']):.2f}" if re.fullmatch(r"\d+(\.\d{1,2})?", c.get("54", "")) else None}
    alertas = []
    if not integro:
        alertas.append("O dígito de verificação não confere: o código foi alterado ou copiado pela metade. Não pague.")
    if "25" in conta:
        r["cobranca_dinamica"] = conta["25"]
        alertas.append("Cobrança dinâmica: o valor e o recebedor reais vêm do banco de quem cobra. Vale o que o app mostrar.")
    if "01" in conta:
        r["chave"], r["tipo_da_chave"] = conta["01"], tipo_chave(conta["01"])
    if r["valor"] is None:
        alertas.append("O código não fixa o valor.")
    return {**r, "alertas": alertas}


def mod10(n):
    soma = 0
    for i, d in enumerate(reversed(n)):
        p = int(d) * (2 if i % 2 == 0 else 1)
        soma += p // 10 + p % 10
    return str((10 - soma % 10) % 10)


def resto11(n):
    return sum(int(d) * (2 + i % 8) for i, d in enumerate(reversed(n))) % 11


def vencimento(fator, hoje):
    """O fator voltou a 1000 em 22/02/2025; escolhe a data mais próxima de hoje."""
    if fator < 1000:
        return None
    opcoes = [dt.date(1997, 10, 7) + dt.timedelta(fator), dt.date(2025, 2, 22) + dt.timedelta(fator - 1000)]
    return min(opcoes, key=lambda d: abs((d - hoje).days))


def boleto(n, hoje):
    partes = [(n[0:9], n[9]), (n[10:20], n[20]), (n[21:31], n[31])]
    erros = [f"campo {i}" for i, (c, dv) in enumerate(partes, 1) if mod10(c) != dv]
    barras = n[0:4] + n[32] + n[33:47] + n[4:9] + n[10:20] + n[21:31]
    geral = 11 - resto11(barras[:4] + barras[5:])
    if str(1 if geral in (0, 10, 11) else geral) != barras[4]:
        erros.append("dígito geral")
    venc, valor = vencimento(int(n[33:37]), hoje), int(n[37:47]) / 100
    r = {"tipo": "boleto", "integro": not erros, "banco_codigo": n[:3], "banco": BANCOS.get(n[:3], "não está na lista"),
         "vencimento": venc.strftime("%d/%m/%Y") if venc else None, "valor": f"{valor:.2f}" if valor else None,
         "alertas": []}
    if erros:
        r["alertas"].append(f"Não confere: {', '.join(erros)}. Há número errado ou o boleto foi alterado. Não pague.")
    if venc and venc < hoje:
        r["alertas"].append("Este boleto está vencido; o valor final pode ter juros e multa.")
    return r


def arrecadacao(n):
    """Contas de consumo e tributos: 48 dígitos, começando com 8."""
    if n[2] not in "6789":
        raise Erro("identificador de valor desconhecido")
    def dv(x):
        if n[2] in "67":
            return mod10(x)
        r = resto11(x)
        return "0" if r in (0, 1) else str(11 - r)
    blocos = [(n[i:i + 11], n[i + 11]) for i in range(0, 48, 12)]
    barras = "".join(b for b, _ in blocos)
    integro = all(dv(b) == d for b, d in blocos) and dv(barras[:3] + barras[4:]) == barras[3]
    valor = int(barras[4:15]) / 100 if n[2] in "68" else 0
    return {"tipo": "conta ou tributo", "integro": integro, "segmento": SEGMENTOS.get(n[1], "outro"),
            "valor": f"{valor:.2f}" if valor else None,
            "alertas": [] if integro else ["Os dígitos não conferem. Há número errado ou a conta foi alterada. Não pague."]}


def conferir(texto, hoje=None):
    texto = texto.strip()
    if len(texto) > 1000:
        raise Erro("texto grande demais: cole só o código")
    if texto.startswith("000201"):
        r = pix(texto.replace("\r", "").replace("\n", ""))
    else:
        n = re.sub(r"[\s.\-]", "", texto)
        if re.fullmatch(r"\d{47}", n):
            r = boleto(n, hoje or dt.date.today())
        elif re.fullmatch(r"8\d{47}", n):
            r = arrecadacao(n)
        else:
            raise Erro("não reconheci: cole o Pix copia e cola, os 47 dígitos do boleto ou os 48 da conta")
    return {**r, "aviso": AVISO}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        r = conferir(" ".join(argv) if argv else sys.stdin.read())
    except Erro as e:
        print(json.dumps({"erro": str(e)}, ensure_ascii=False))
        return 2
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r["integro"] else 1


if __name__ == "__main__":
    sys.exit(main())
