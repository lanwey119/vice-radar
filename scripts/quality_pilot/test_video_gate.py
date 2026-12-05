"""Integration tests exercise the actual CLI and synthetic FFmpeg video, no network."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from video_gate import CHECKS, HUMAN_CHECK

SCRIPT = Path(__file__).with_name("video_gate.py")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg missing")
class GateCLI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        for name, color, size, duration, audio in (
            ("sample", "red", "90x160", 10, True),
            ("final", "red", "90x160", 26, True),
            ("dark", "black", "90x160", 10, True),
            ("wide", "red", "160x90", 10, True),
            ("silent", "red", "90x160", 10, False),
            ("mute", "red", "90x160", 10, True),
        ):
            cmd = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s={size}:r=10"]
            if audio:
                cmd += ["-f", "lavfi", "-i", ("anullsrc=r=24000:cl=mono" if name == "mute" else "sine=frequency=300:sample_rate=24000")]
            cmd += ["-t", str(duration), "-c:v", "libx264", "-pix_fmt", "yuv420p"]
            if audio:
                cmd += ["-c:a", "aac"]
            subprocess.run(cmd + [str(cls.root / f"{name}.mp4")], check=True)

    def cli(self, name, mode="review", extra=()):
        p = subprocess.run([sys.executable, str(SCRIPT), str(self.root / f"{name}.mp4"), "--series",
                            "horror", "--mode", mode, *extra], text=True, capture_output=True)
        return p.returncode, json.loads(p.stdout)

    def final_doc(self):
        return dict(video_sha256=hashlib.sha256((self.root / "final.mp4").read_bytes()).hexdigest(),
                    reviewer="synthetic unit test only", reviewed_on="2026-12-03",
                    **{n: {"passed": True, "evidence": "test fixture"} for n in CHECKS + (HUMAN_CHECK,)})

    def test_review_only_for_10_second_sample(self):
        code, result = self.cli("sample")
        self.assertEqual((code, result["status"]), (0, "REVIEW_ONLY"))

    def test_outside_final_duration(self):
        self.assertTrue(any("duration" in s for s in self.cli("sample", "final")[1]["errors"]))

    def test_missing_editorial_attestation(self):
        self.assertIn("attestation", self.cli("final", "final")[1]["errors"][0])

    def test_synthetic_final_with_matching_checklist(self):
        path = self.root / "attestation.json"
        path.write_text(json.dumps(self.final_doc()))
        code, result = self.cli("final", "final", ("--attestation", str(path)))
        self.assertEqual((code, result["status"]), (0, "FINAL_QA_PASS"))

    def test_review_filename_blocked_even_with_matching_checklist(self):
        shutil.copyfile(self.root / "final.mp4", self.root / "finalReview.mp4")
        path = self.root / "attestation-review.json"
        path.write_text(json.dumps(self.final_doc()))
        code, result = self.cli("finalReview", "final", ("--attestation", str(path)))
        self.assertEqual((code, result["status"]), (1, "BLOCK"))
        self.assertIn("a REVIEW file cannot qualify as a final cut", result["errors"])

    def test_legacy_review_manifest_blocks_same_bytes_under_final_name(self):
        path = self.root / "attestation-legacy.json"
        decision = self.final_doc()
        path.write_text(json.dumps(decision))
        revision = self.root / "revision.json"
        try:
            revision.write_text(json.dumps({"status": "REVIEW_ONLY", "sha256": decision["video_sha256"]}))
            code, result = self.cli("final", "final", ("--attestation", str(path)))
            self.assertEqual((code, result["status"]), (1, "BLOCK"))
            self.assertIn("revision.json marks this exact cut as REVIEW", result["errors"])
        finally:
            revision.unlink(missing_ok=True)

    def test_edited_cut_or_poor_motion_not_accepted(self):
        path = self.root / "wrong.json"
        doc = self.final_doc()
        doc.update(video_sha256="wrong")
        doc.pop(HUMAN_CHECK)
        path.write_text(json.dumps(doc))
        code, result = self.cli("final", "final", ("--attestation", str(path)))
        self.assertEqual(code, 1)
        self.assertTrue(any("SHA-256" in s for s in result["errors"]))
        self.assertTrue(any(HUMAN_CHECK in s for s in result["errors"]))

    def test_black_rejected(self):
        self.assertTrue(any("near-black" in s for s in self.cli("dark")[1]["errors"]))

    def test_wide_rejected(self):
        self.assertTrue(any("9:16" in s for s in self.cli("wide")[1]["errors"]))

    def test_near_silent_audio_track_rejected(self):
        self.assertTrue(any("effectively silent" in s for s in self.cli("mute")[1]["errors"]))

    def test_silent_without_audio_track_rejected(self):
        self.assertTrue(any("audio stream" in s for s in self.cli("silent")[1]["errors"]))


if __name__ == "__main__":
    unittest.main()
