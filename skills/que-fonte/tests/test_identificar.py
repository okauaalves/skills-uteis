import sys, tempfile, unittest
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import identificar as I

def recorte(fonte, fundo="white", cor="black"):
    img = Image.new("RGB", (700, 100), fundo)
    f = ImageFont.truetype(str(I.FONTES / fonte), 48)
    ImageDraw.Draw(img).text((20, 15), "Grande Oferta", font=f, fill=cor)
    return img

class Teste(unittest.TestCase):
    def test_acha_a_fonte(self):
        for arq, nome in (("lobster-latin-400-normal.woff2", "Lobster"), ("oswald-latin-700-normal.woff2", "Oswald")):
            _, r = I.identificar(recorte(arq), "Grande Oferta")
            self.assertEqual(r[0][0], nome)

    def test_fundo_escuro(self):
        _, r = I.identificar(recorte("pacifico-latin-400-normal.woff2", "#14514B", "white"), "Grande Oferta")
        self.assertEqual(r[0][0], "Pacifico")

    def test_imagem_vazia(self):
        with self.assertRaises(ValueError):
            I.tinta(Image.new("RGB", (50, 50), "white"))

    def test_nao_sobrescreve(self):
        with tempfile.TemporaryDirectory() as d:
            p, s = Path(d) / "a.png", Path(d) / "c.png"
            recorte("lobster-latin-400-normal.woff2").save(p)
            self.assertEqual(I.main([str(p), "Grande Oferta", "--saida", str(s)]), 0)
            self.assertEqual(I.main([str(p), "Grande Oferta", "--saida", str(s)]), 1)

if __name__ == "__main__":
    unittest.main()
