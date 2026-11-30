import unittest

from trendradar.jingliu.cloud_sync import _merge_report_index


def _entry(date: str, time: str) -> dict:
    return {"name": f"{date}-{time}.html", "date": date, "time": time, "size": 1}


class MergeReportIndexTests(unittest.TestCase):
    """GH 全新 runner 只有本轮报告，索引必须与远端合并，不能覆盖云端历史。"""

    def test_remote_history_survives_fresh_runner(self):
        local = [_entry("2026-11-30", "22-42")]
        remote = [_entry("2026-11-22", "09-00"), _entry("2026-11-20", "18-30")]
        merged = _merge_report_index(local, remote)
        names = [e["name"] for e in merged]
        self.assertEqual(names, [
            "2026-11-30-22-42.html",
            "2026-11-22-09-00.html",
            "2026-11-20-18-30.html",
        ])

    def test_duplicate_name_keeps_local_entry(self):
        local = [{"name": "2026-11-30-22-42.html", "date": "2026-11-30", "time": "22-42", "size": 999}]
        remote = [{"name": "2026-11-30-22-42.html", "date": "2026-11-30", "time": "22-42", "size": 1}]
        merged = _merge_report_index(local, remote)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["size"], 999)

    def test_sorted_desc_and_capped_at_ten(self):
        local = [_entry("2026-11-30", "22-42")]
        remote = [_entry(f"2026-11-{day:02d}", "10-00") for day in range(1, 15)]
        merged = _merge_report_index(local, remote)
        self.assertEqual(len(merged), 10)
        self.assertEqual(merged[0]["name"], "2026-11-30-22-42.html")
        self.assertEqual([e["name"] for e in merged], sorted(
            [e["name"] for e in merged], reverse=True))

    def test_empty_remote_keeps_local(self):
        local = [_entry("2026-11-30", "22-42")]
        self.assertEqual(_merge_report_index(local, []), local)


if __name__ == "__main__":
    unittest.main()
