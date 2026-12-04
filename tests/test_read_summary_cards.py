from datetime import date
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from scripts.read_summary_cards import NS, monthly_counts

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_CARD = ROOT / "tests" / "fixtures" / "monthly-14.svg"
NOVEMBER_CARD = ROOT / "profile-summary-card-output" / "github" / "0-profile-details.svg"


class MonthlyCountsTests(unittest.TestCase):
    def test_public_card_with_fourteen_months(self):
        months = monthly_counts(ET.parse(PUBLIC_CARD).getroot())
        self.assertEqual(
            months,
            tuple(zip(
                [date(2025, 11, 1), date(2025, 12, 1)]
                + [date(2026, month, 1) for month in range(1, 13)],
                [0, 12, 1, 0, 0, 2, 0, 8, 172, 317, 585, 73, 67, 0],
                strict=True,
            )),
        )

    def test_existing_profile_card_remains_readable(self):
        months = monthly_counts(ET.parse(NOVEMBER_CARD).getroot())
        self.assertIn(len(months), (12, 13, 14))
        self.assertTrue(all(day.day == 1 for day, _ in months))

    def test_inconsistent_month_tick_is_not_silently_relabelled(self):
        svg = ET.parse(PUBLIC_CARD).getroot()
        tick = next(node for node in svg.findall(".//s:text", NS) if node.text == "26/01")
        tick.text = "26/02"
        with self.assertRaisesRegex(ValueError, "month tick"):
            monthly_counts(svg)

    def test_misplaced_month_vertex_is_not_silently_relabelled(self):
        svg = ET.parse(PUBLIC_CARD).getroot()
        path = svg.find(".//s:path", NS)
        path.set("d", path.get("d").replace(",28.860759493670887,107.8C", ",29.860759493670887,107.8C", 1))
        with self.assertRaisesRegex(ValueError, "month positions"):
            monthly_counts(svg)
