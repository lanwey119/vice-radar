"""Offline smoke tests for the six installed AUTO MIND YouTube skill helpers."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / ".agents" / "skills"
TRANSCRIPT = """1
00:00:00,000 --> 00:00:04,000
Open the microphone settings.

2
00:00:05,000 --> 00:00:09,000
Check the input level.

3
00:00:13,000 --> 00:00:17,000
Record a short comparison.

4
00:00:18,000 --> 00:00:22,000
Listen for background noise.

5
00:00:26,000 --> 00:00:30,000
Export both recordings.

6
00:00:31,000 --> 00:00:37,000
Compare the original and the edited take.
"""


class YouTubeSkillTools(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def fixture(self, name, text):
        path = self.directory / name
        path.write_text(text, encoding="utf-8")
        return path

    def cli(self, relative_path, *args, expected_exit=0):
        result = subprocess.run(
            [sys.executable, "-B", str(SKILLS / relative_path), *(str(arg) for arg in args)],
            cwd=self.directory, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, expected_exit, result.stderr)
        return json.loads(result.stdout) if expected_exit == 0 else result.stderr

    def test_hook_scores_one_line(self):
        hook = "I tested three free editors and only one fixed the audio problem."
        result = self.cli("yt-script/hookscore.py", "--hook", hook, "--json")
        self.assertIn(hook, json.dumps(result))
        self.assertTrue(result)

    def test_title_flags_repeated_thumbnail_words(self):
        result = self.cli("yt-package/title.py", "--title", "3 Audio Fixes", "--thumb", "Audio Fixes", "--json")
        self.assertEqual(len(result), 1)
        self.assertTrue(any(issue[0] == "duplicate" for issue in result[0]["issues"]))

    def test_deadair_parses_srt_and_both_whisper_json_shapes(self):
        srt = self.fixture("clip.srt", TRANSCRIPT)
        cut = self.cli("yt-edit/deadair.py", srt, "--floor", ".5", "--json")
        self.assertEqual(cut["duration"], 37)
        self.assertTrue(any(item["kind"] == "DEAD" for item in cut["cuts"]))
        segments = [
            {"start": 0, "end": 1, "text": "Test the microphone."},
            {"start": 2, "end": 4, "text": "Compare the output."},
        ]
        for data in (segments, {"segments": segments}):
            with self.subTest(data=data):
                source = self.fixture("whisper.json", json.dumps(data))
                report = self.cli("yt-edit/deadair.py", source, "--json")
                self.assertEqual(report["duration"], 4)
                self.assertEqual([item["kind"] for item in report["cuts"]], ["DEAD"])

    def test_chapters_validate_timestamps_from_sibling_transcript_helper(self):
        result = self.cli("yt-chapters/chapters.py", self.fixture("clip.srt", TRANSCRIPT), "--target", "3", "--json")
        self.assertTrue(result["valid"])
        self.assertEqual(len(result["chapters"]), 3)
        self.assertEqual(result["chapters"][0]["start"], 0)
        self.assertTrue(all(item["seconds"] >= 10 for item in result["chapters"]))

    def test_retention_explicit_units_headers_and_decimal_commas(self):
        transcript = self.fixture("clip.srt", TRANSCRIPT)
        values = [(0, 100), (5, 95.5), (10, 93), (15, 75.5), (20, 72), (25, 70), (30, 68), (35, 67)]
        ambiguous = self.fixture("axis.csv", "Position,Audience retention\n"
                                 + "".join(f"{x},{y}\n" for x, y in values))
        args = ("yt-retention/retention.py", ambiguous, "--json")
        self.assertIn("--unit", self.cli(*args, expected_exit=2))
        seconds = self.cli(*args, "--unit", "seconds", "--transcript", transcript)
        self.assertEqual(seconds["cliffs"][0]["at_seconds"], 10)
        self.assertIn("comparison", seconds["said"]["10.0"])
        sparse_hook = self.cli(*args, "--unit", "seconds", "--hook-seconds", "2")
        self.assertIsNone(sparse_hook["hook_leak"])
        self.assertEqual(sparse_hook["opening_window"], {"value": 2.0, "unit": "seconds"})
        sampled_hook = self.cli(*args, "--unit", "seconds", "--hook-seconds", "6")
        self.assertEqual(sampled_hook["hook_leak"], 4.5)
        percent = self.cli(*args, "--unit", "percent", "--duration", "200")
        self.assertEqual(percent["cliffs"][0]["at_seconds"], 20)
        self.assertIn("requires --duration", self.cli(*args, "--unit", "percent", "--hook-seconds", "2",
                                                        expected_exit=2))

        spanish = self.fixture("export-es.csv", "Tiempo (segundos);Retención de audiencia\n"
                               + "".join(f"{x};{str(y).replace('.', ',')}%\n" for x, y in values))
        auto = self.cli("yt-retention/retention.py", spanish, "--json")
        self.assertEqual(auto["points"], 8)
        self.assertEqual(auto["cliffs"][0]["at_seconds"], 10)
        self.assertEqual(auto["cliffs"][0]["lost"], 17.5)
        self.assertEqual(auto["end"], 67)

        split_values = self.fixture("unquoted.csv", "Position (s),Audience retention\n"
                                    + "".join(f"{x},{str(y).replace('.', ',')}\n" for x, y in values))
        self.assertIn("quote decimal commas", self.cli("yt-retention/retention.py", split_values, "--json",
                                                       expected_exit=2))

        studio = self.fixture("studio.csv", "Video position (%),Audience retention (%)\n"
                              + "".join(f'{x}%,"{str(y).replace(".", ",")}"\n' for x, y in values))
        auto = self.cli("yt-retention/retention.py", studio, "--json", "--duration", "200")
        self.assertEqual(auto["cliffs"][0]["at_seconds"], 20)
        self.assertEqual(auto["cliffs"][0]["lost"], 17.5)

    def test_swipe_uses_channel_median_and_rejects_thin_sample(self):
        rows = [{"channel": "Demo", "title": f"Tested {i} editors", "views": views}
                for i, views in enumerate((10, 10, 10, 50))]
        rows.append({"channel": "Thin", "title": "Sample", "views": 999})
        report = self.cli("yt-viral/swipe.py", self.fixture("videos.json", json.dumps(rows)),
                          "--min", "2", "--json")
        self.assertEqual(report["skipped_thin_channels"], [["Thin", 1]])
        self.assertEqual(len(report["outliers"]), 1)
        self.assertEqual(report["outliers"][0]["multiple"], 5)


if __name__ == "__main__":
    unittest.main()
