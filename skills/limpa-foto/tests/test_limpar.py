import sys, tempfile, unittest
from pathlib import Path
from PIL import Image, PngImagePlugin
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import limpar as L

def foto(pasta, nome="f.jpg", orientacao=1):
    img = Image.new("RGB", (40, 20), "red")
    e = Image.Exif()
    e[0x010F], e[0x0110], e[0x0112], e[0x0132] = "Marca", "Modelo", orientacao, "2026:01:01 10:00:00"
    e[0x8825] = {1: "S", 2: (4.0, 0.0, 0.0)}
    p = Path(pasta) / nome
    img.save(p, exif=e, comment=b"segredo")
    return p

class Teste(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.addCleanup(self.d.cleanup)

    def test_remove_e_preserva_original(self):
        p = foto(self.d.name)
        antes = p.read_bytes()
        r = L.limpar(p)
        self.assertIn("localização GPS de onde foi tirada", r["encontrado"])
        copia = p.with_name("f-limpa.jpg")
        self.assertEqual(p.read_bytes(), antes)
        for marca in (b"Marca", b"segredo", b"2026:01:01"):
            self.assertNotIn(marca, copia.read_bytes())

    def test_respeita_rotacao(self):
        L.limpar(foto(self.d.name, orientacao=6))
        with Image.open(Path(self.d.name) / "f-limpa.jpg") as i:
            self.assertEqual(i.size, (20, 40))

    def test_texto_em_png(self):
        info = PngImagePlugin.PngInfo(); info.add_text("Author", "Fulano")
        p = Path(self.d.name) / "a.png"
        Image.new("RGBA", (5, 5)).save(p, pnginfo=info)
        L.limpar(p)
        self.assertNotIn(b"Fulano", (Path(self.d.name) / "a-limpa.png").read_bytes())

    def test_so_ver_e_nao_sobrescreve(self):
        p = foto(self.d.name)
        L.limpar(p, so_ver=True)
        self.assertEqual(len(list(Path(self.d.name).iterdir())), 1)
        L.limpar(p)
        with self.assertRaises(ValueError):
            L.limpar(p)

if __name__ == "__main__":
    unittest.main()
