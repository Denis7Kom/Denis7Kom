import json
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import fetch_flight_data as fetch
import profile_art as art


class VatsimTests(unittest.TestCase):
    def test_feed_unavailable_is_offline_and_preserves_history(self):
        previous = {"online": {"type": "pilot"}, "last": {"type": "pilot", "callsign": "UAL965"}}
        with patch.object(fetch, "get", side_effect=OSError("unavailable")):
            data = fetch.vatsim(previous)
        self.assertIsNone(data["online"])
        self.assertTrue(data["source_error"])
        self.assertEqual(data["last"], previous["last"])

    def test_online_pilot_controller_and_observer(self):
        for entry, collection, expected in [
            ({"cid": fetch.VATSIM_CID, "callsign": "TEST", "groundspeed": 5}, "pilots", "pilot"),
            ({"cid": fetch.VATSIM_CID, "callsign": "TEST", "facility": 3}, "controllers", "atc"),
            ({"cid": fetch.VATSIM_CID, "callsign": "TEST", "facility": 0}, "controllers", "observer"),
        ]:
            feed = {"pilots": [], "controllers": []}
            feed[collection].append(entry)
            with self.subTest(expected=expected), patch.object(fetch, "get", return_value=json.dumps(feed)):
                self.assertEqual(fetch.vatsim({})["online"]["type"], expected)

    def test_phase_requires_matching_recent_samples(self):
        current = {"type": "pilot", "logon_time": "same", "sample_time": "2026-12-21T12:05:00Z", "altitude": 10000, "groundspeed": 250}
        previous = {**current, "sample_time": "2026-12-21T12:00:00Z", "altitude": 5000}
        self.assertEqual(fetch.pilot_phase(current, previous), "CLIMBING")
        self.assertEqual(fetch.pilot_phase(current, {**previous, "altitude": 15000}), "DESCENDING")
        self.assertEqual(fetch.pilot_phase(current, {**previous, "altitude": 10000}), "CRUISING")
        self.assertEqual(fetch.pilot_phase(current, {**previous, "logon_time": "other"}), "ONLINE")
        self.assertEqual(fetch.pilot_phase({**current, "groundspeed": 10}, previous), "ON GROUND")
        self.assertEqual(fetch.pilot_phase({**current, "groundspeed": None}, previous), "ONLINE")

    def test_offline_skips_controller_history(self):
        feed = {"pilots": [], "controllers": []}
        hist = {"items": [{"id": 2, "type": 2, "end": "2026-12-21T12:00:00Z"},
                          {"id": 1, "type": 1, "callsign": "PILOT", "end": "2026-12-20T12:00:00Z"}]}
        plans = [{"connection_id": 1, "dep": "UUDD", "arr": "KEWR"}]
        with patch.object(fetch, "get", side_effect=map(json.dumps, [feed, hist, plans])):
            self.assertEqual(fetch.vatsim({})["last"]["callsign"], "PILOT")

    def test_all_connection_types_show_online(self):
        for kind in ("pilot", "atc", "observer"):
            with self.subTest(kind=kind):
                badge, details, recent = art.vatsim_status({"online": {"type": kind, "phase": "DESCENDING", "callsign": "TEST"}})
                self.assertEqual(badge, "ONLINE")
                self.assertIn("TEST", details)
        self.assertEqual(art.vatsim_status({"online": None})[0], "OFFLINE")

    def test_artwork_all_themes_and_layouts(self):
        for status in (None, {"type": "pilot", "callsign": "UAL965", "dep": "UUDD", "arr": "KEWR", "phase": "CLIMBING"}):
            data = {"online": status, "last": {"type": "pilot", "callsign": "UAL965", "dep": "UUDD", "arr": "KEWR", "end": "2026-12-19T13:00:00Z"}}
            with patch.object(art, "load", return_value=data):
                for theme, colours in art.T.items():
                    for mobile in (False, True):
                        svg = art.strip_bay(colours, theme, mobile)
                        ET.fromstring(svg)
                        self.assertIn("ONLINE" if status else "OFFLINE", svg)
                        self.assertNotIn("CLIMBING", svg)
                        self.assertEqual("MOST RECENT FLIGHT" in svg, not bool(status))
                        self.assertNotIn("CURRENT FLIGHT", svg)
                        self.assertEqual(art.check_motion("strips", svg)[0], [])

if __name__ == "__main__":
    unittest.main()
