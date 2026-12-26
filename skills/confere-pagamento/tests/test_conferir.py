import datetime as dt, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import conferir as C

HOJE = dt.date(2026, 12, 26)

def tlv(i, v):
    return f"{i}{len(v):02d}{v}"

def pix(valor="10.00"):
    base = (tlv("00", "01") + tlv("26", tlv("00", "br.gov.bcb.pix") + tlv("01", "loja@exemplo.com"))
            + tlv("52", "0000") + tlv("53", "986") + tlv("54", valor) + tlv("58", "BR")
            + tlv("59", "LOJA EXEMPLO") + tlv("60", "LAGO DA PEDRA") + "6304")
    return base + C.crc16(base)

def linha(banco="001", fator="1700", centavos=12345):
    livre = "1234567890123456789012345"
    sem = banco + "9" + fator + f"{centavos:010d}" + livre
    g = 11 - C.resto11(sem); g = 1 if g in (0, 10, 11) else g
    campos = [banco + "9" + livre[:5], livre[5:15], livre[15:]]
    return "".join(c + C.mod10(c) for c in campos) + str(g) + fator + f"{centavos:010d}"

class Teste(unittest.TestCase):
    def test_crc_conhecido(self):
        self.assertEqual(C.crc16("123456789"), "29B1")

    def test_pix(self):
        r = C.conferir(pix())
        self.assertTrue(r["integro"])
        self.assertEqual((r["valor"], r["nome_no_codigo"], r["tipo_da_chave"]), ("10.00", "LOJA EXEMPLO", "e-mail"))

    def test_pix_alterado(self):
        r = C.conferir(pix().replace("10.00", "90.00"))
        self.assertFalse(r["integro"])

    def test_boleto(self):
        r = C.conferir(linha(), HOJE)
        self.assertTrue(r["integro"])
        self.assertEqual((r["banco"], r["valor"]), ("Banco do Brasil", "123.45"))
        self.assertEqual(r["vencimento"], (dt.date(2025, 2, 22) + dt.timedelta(700)).strftime("%d/%m/%Y"))

    def test_boleto_alterado(self):
        n = linha()
        self.assertFalse(C.conferir(n[:-1] + str((int(n[-1]) + 1) % 10), HOJE)["integro"])

    def test_conta_de_consumo(self):
        sem = "836" + "00000009990" + "0" * 29
        sem = sem[:43]
        barras = sem[:3] + C.mod10(sem) + sem[3:]
        n = "".join(barras[i:i + 11] + C.mod10(barras[i:i + 11]) for i in range(0, 44, 11))
        r = C.conferir(n)
        self.assertTrue(r["integro"])
        self.assertEqual(r["segmento"], "energia ou gás")

    def test_lixo(self):
        for ruim in ("", "abc", "000201", "1" * 30, pix()[:-10]):
            with self.assertRaises(C.Erro):
                C.conferir(ruim)

if __name__ == "__main__":
    unittest.main()
