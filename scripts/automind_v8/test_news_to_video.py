import datetime as dt, json, subprocess, sys, tempfile, unittest
from pathlib import Path
from news_to_video import read_brief

class Validation(unittest.TestCase):
    def setUp(self):
        self.base=json.loads(Path(__file__).with_name("example-mars.json").read_text())
        self.now=dt.datetime.fromisoformat("2026-12-04T15:00:00+00:00")

    def check(self, data, now=None):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"brief.json"
            p.write_text(json.dumps(data))
            return read_brief(p, now or self.now)

    def test_valid(self):
        self.assertEqual(self.check(self.base)["subject"],"MARTE")

    def test_paused_topic_is_blocked_in_text_and_sources(self):
        variants = (
            {"title": "Dos novedades de GTA VI"},
            {"id": "noticia-gtavi"},
            {"title": "Detalles de GTA6PC"},
            {"subject": "Grand Theft Auto"},
            {"sources": ["https://www.rockstargames.com/%56%49"]},
        )
        for changes in variants:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "GTA"):
                self.check({**self.base, **changes})

    def test_paused_topic_is_blocked_in_scene_text(self):
        self.base["scenes"][0]["voice"] = "Detalles de G.T.A. 6."
        with self.assertRaisesRegex(ValueError, "GTA"):
            self.check(self.base)

    def test_other_editorial_brand_blocked(self):
        with self.assertRaisesRegex(ValueError, "única marca"):
            self.check({**self.base, "brand": "VICE RADAR"})

    def test_davefx_blocked_before_voice_render(self):
        script = Path(__file__).with_name("news_to_video.py")
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(script), "unused.json", "--model", "es_ES-davefx-medium.onnx",
                 "--out", str(Path(directory) / "out")], capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("DaveFX", result.stderr)
            self.assertFalse((Path(directory) / "out").exists())

    def test_unrelated_strings_do_not_match_paused_topic(self):
        self.base["title"] = "Tecnología móvil y herramientas de seguimiento"
        self.base["sources"] = ["https://example.com/vi/tecnologia"]
        self.assertEqual(self.check(self.base)["subject"], "MARTE")

    def test_expired(self):
        with self.assertRaisesRegex(ValueError,"caducado"):
            self.check(self.base, dt.datetime.fromisoformat(self.base["expires_at"]))

    def test_no_sources(self):
        self.base["sources"]=[]
        with self.assertRaisesRegex(ValueError,"fuente"):
            self.check(self.base)

    def test_bad_id(self):
        self.base["id"]="../noticia"
        with self.assertRaisesRegex(ValueError,"ID"):
            self.check(self.base)

    def test_bad_caption(self):
        self.base["scenes"][0]["caption"]="a "*30
        with self.assertRaisesRegex(ValueError,"subtítulo"):
            self.check(self.base)

    def test_unverified_time(self):
        self.base["verified_at"]="2026-12-04T16:00:00Z"
        with self.assertRaisesRegex(ValueError,"incoherentes"):
            self.check(self.base)

if __name__=="__main__":
    unittest.main()
