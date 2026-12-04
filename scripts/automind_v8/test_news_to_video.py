import copy, datetime as dt, json, tempfile, unittest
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
