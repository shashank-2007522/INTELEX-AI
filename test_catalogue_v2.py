import io
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from streamlit.testing.v1 import AppTest

import catalogue_v2 as catalogue

APP = str(Path(__file__).with_name("app.py"))


def picture(colour):
    buffer = io.BytesIO()
    Image.new("RGB", (40, 30), colour).save(buffer, "PNG")
    return catalogue.encode_image(buffer.getvalue())


RECORD = {
    "elephant_id": "ELE-SIM-001", "left_image": picture("red"),
    "right_image": picture("green"), "front_image": picture("blue"),
    "ear_shape": "U", "ear_folds": "U", "left_ear_tear_hole": "NV",
    "right_ear_tear_hole": "NV", "scars": "NV", "tail_condition": "U", "tusk_status": "U",
    "sighting_dates": ["2026-12-20"], "record_type": "SIMULATED DATA",
}
STORED = {**RECORD, "sighting_dates": "2026-12-20"}


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(setattr, catalogue, "DATABASE", catalogue.DATABASE)
        catalogue.DATABASE = str(Path(temp.name) / "test.db")
        catalogue.create_catalogue()

    def open(self, page):
        app = AppTest.from_file(APP, default_timeout=30).run()
        app.radio(key="page").set_value(page).run()
        self.assertFalse(app.exception)
        return app


class DatabaseTests(Base):
    def test_every_field_and_view_round_trips(self):
        catalogue.add_elephant(RECORD)
        self.assertEqual(catalogue.get_elephant("ELE-SIM-001"), STORED)
        self.assertEqual(len({STORED[f] for f in catalogue.IMAGES}), 3)

    def test_each_missing_view_is_independent(self):
        for number, field in enumerate(catalogue.IMAGES):
            record = {**RECORD, "elephant_id": f"M{number}", field: catalogue.MISSING}
            catalogue.add_elephant(record)
            saved = catalogue.get_elephant(f"M{number}")
            for name in catalogue.IMAGES:
                self.assertEqual(saved[name], record[name])

    def test_duplicate_leaves_original_unchanged(self):
        catalogue.add_elephant(RECORD)
        for same in ("ELE-SIM-001", " ele-sim-001 "):
            with self.assertRaisesRegex(ValueError, "already exists"):
                catalogue.add_elephant({**RECORD, "elephant_id": same, "ear_shape": "BROAD"})
        self.assertEqual(catalogue.get_elephant("ELE-SIM-001"), STORED)

    def test_invalid_input_rejected(self):
        for change in ({"elephant_id": " "}, {"sighting_dates": []},
                       {"sighting_dates": ["20-12-2026"]}, {"sighting_dates": ["2026-02-30"]},
                       {"ear_shape": None}, {"tusk_status": "B"},
                       {"record_type": "AUTHORISED DATA"}, {"left_image": "photo.png"},
                       {"left_image": "data:image/png;base64,aGVsbG8="}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                catalogue.add_elephant({**RECORD, **change})
        self.assertEqual(catalogue.list_ids(), [])

    def test_delete_only_selected(self):
        catalogue.add_elephant(RECORD)
        catalogue.add_elephant({**RECORD, "elephant_id": "KEEP"})
        self.assertTrue(catalogue.delete_elephant("ELE-SIM-001"))
        self.assertFalse(catalogue.delete_elephant("ELE-SIM-001"))
        self.assertIsNone(catalogue.get_elephant("ELE-SIM-001"))
        self.assertEqual(catalogue.list_ids(), ["KEEP"])


class InterfaceTests(Base):
    def test_pages_and_attribute_order(self):
        app = self.open("Add Elephant Record")
        self.assertEqual(len(app.radio(key="page").options), 4)
        self.assertEqual([box.key for box in app.selectbox], [
            "ear_shape", "ear_folds", "left_ear_tear_hole", "right_ear_tear_hole",
            "scars", "tail_condition", "tusk_status"])

    def test_save_then_duplicate(self):
        app = self.open("Add Elephant Record")
        app.button(key="save").click().run()
        self.assertIn("not saved", app.error[0].value)
        app.text_input(key="new_id").input("ELE-SIM-001")
        app.text_area(key="dates").input("2026-12-20")
        for field in catalogue.CODES:
            app.selectbox(key=field).set_value(RECORD[field])
        app.button(key="save").click().run()
        self.assertIn("saved", app.success[0].value)
        app.button(key="save").click().run()
        self.assertIn("already exists", app.error[0].value)

    def test_view_assignment_and_legacy_placeholder(self):
        catalogue.add_elephant({**RECORD, "front_image": "Not available"})
        app = self.open("View Elephant Record")
        app.button(key="show").click().run()
        text = [m.value for m in app.markdown]
        for view, field in (("LEFT", "left_image"), ("RIGHT", "right_image")):
            block = next(t for t in text if f"{view} VIEW</b>" in t)
            self.assertIn(RECORD[field], block)
        front = next(t for t in text if "FRONT VIEW</b>" in t)
        self.assertIn("Not Available", front)
        self.assertTrue(any("Unknown" in t and "Not visible" in t for t in text))

    def test_delete_needs_confirmation(self):
        catalogue.add_elephant(RECORD)
        app = self.open("Manage Records")
        self.assertTrue(app.button(key="delete").disabled)
        app.checkbox(key="confirm").check().run()
        app.button(key="cancel").click().run()
        self.assertFalse(app.checkbox(key="confirm").value)
        self.assertEqual(catalogue.list_ids(), ["ELE-SIM-001"])
        app.checkbox(key="confirm").check().run()
        app.button(key="delete").click().run()
        self.assertEqual(catalogue.list_ids(), [])

    def test_navigation_and_intro_once(self):
        app = AppTest.from_file(APP, default_timeout=30).run()
        self.assertIn("skip", [b.key for b in app.button])
        for key, page in (("start", "Add Elephant Record"), ("go0", "Add Elephant Record"),
                          ("go1", "View Elephant Record"), ("go2", "Manage Records")):
            app.radio(key="page").set_value("Home").run()
            app.button(key=key).click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.radio(key="page").value, page)
            self.assertNotIn("skip", [b.key for b in app.button])

    def test_draft_survives_navigation_and_details_opens_record(self):
        catalogue.add_elephant(RECORD)
        app = self.open("Add Elephant Record")
        app.text_input(key="new_id").input("DRAFT-1").run()
        app.radio(key="page").set_value("Manage Records").run()
        app.button(key="details").click().run()
        self.assertEqual(app.radio(key="page").value, "View Elephant Record")
        self.assertTrue(any("Elephant ID: ELE-SIM-001" in m.value for m in app.markdown))
        app.radio(key="page").set_value("Add Elephant Record").run()
        self.assertEqual(app.text_input(key="new_id").value, "DRAFT-1")


if __name__ == "__main__":
    unittest.main()
