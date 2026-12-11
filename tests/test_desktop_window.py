# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Arcane Lantern <https://github.com/ArcaneLantern>
"""The desktop window's firmware field, saved settings and password handling (no camera, no sudo, no real Keychain)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "desktop"))
try:
    import tkinter  # noqa: F401
    import open_gate_window as w
except ImportError:                                                       # a Python without tkinter cannot load the window
    w = None

OPTIONS = json.loads((ROOT / "desktop" / "kit_options.json").read_text(encoding="utf-8"))


@unittest.skipIf(w is None, "this Python has no tkinter")
class FirmwareTests(unittest.TestCase):
    def test_empty_firmware_adds_nothing(self):
        self.assertNotIn("--firmware", w.args_for(OPTIONS, 0, {}, {}, [], ""))
        self.assertNotIn("--firmware", w.args_for(OPTIONS, 0, {}, {}, [], "   "))

    def test_firmware_is_passed_last(self):
        self.assertEqual(w.args_for(OPTIONS, 0, {}, {}, [], " 6.02 ")[-2:], ["--firmware", "6.02"])

    def test_yes_adds_y_last(self):
        self.assertEqual(w.args_for(OPTIONS, 0, {}, {}, [], "6.02", yes=True)[-3:], ["--firmware", "6.02", "-y"])
        self.assertNotIn("-y", w.args_for(OPTIONS, 0, {}, {}, [], "6.02"))

    def test_groups_and_experimental_marks(self):
        groups = {a["name"]: w.action_group(a) for a in OPTIONS["actions"]}
        self.assertEqual(groups["4K open gate (3840 x 2560)"], "open")
        self.assertEqual(groups["Big 6 Home Screen only"], "single")
        self.assertEqual(groups["Put back Big 6"], "putback")
        self.assertEqual(w.action_group({"args": ["--xml3x2-check"]}), "single")        # a read-only check is not a state
        self.assertFalse(w.is_experimental(OPTIONS["actions"][0]))                    # 4K: ran on the camera
        self.assertTrue(w.is_experimental({"name": "x", "text": "NOT YET RUN ON AN A7 IV"}))
        self.assertTrue(w.is_experimental({"name": "y (untested on A7 IV)"}))

    def test_firmware_must_be_digits_and_dots(self):
        for bad in ("6.02 x", "--pal", "6..02", "v6.02", "6.02;"):
            with self.assertRaises(ValueError):
                w.args_for(OPTIONS, 0, {}, {}, [], bad)


@unittest.skipIf(w is None, "this Python has no tkinter")
class StateTableTests(unittest.TestCase):
    def facts(self, name):
        return w.state_facts(next(a for a in OPTIONS["actions"] if a["name"] == name))

    def test_4k_row(self):
        f = self.facts("4K open gate (3840 x 2560)")
        self.assertEqual((f["label"], f["res"], f["remux"], f["focus"], f["c3"], f["experimental"]),
                         ("4K open gate", "3840 × 2560", "No", "Yes", "Yes", "No"))

    def test_untested_states_are_marked(self):
        self.assertEqual(self.facts("6.9K open gate (6912 x 2880, 2.4:1, squeezed vertically)")["experimental"], "Yes")
        pal = self.facts("Beyond 5.7K, PAL only: 6528 x 4288")
        self.assertEqual((pal["label"], pal["experimental"]), ("Beyond 5.7K", "Yes"))
        self.assertEqual(pal["pal"], "Yes")
        self.assertNotIn("PAL", pal["notes"])                                    # said once, in its column
        self.assertEqual(self.facts("4K open gate (3840 x 2560)")["pal"], "—")

    def test_aspect_ratios(self):
        self.assertEqual(w.aspect_ratio(3840, 2560), "3:2")
        self.assertEqual(w.aspect_ratio(6912, 2880), "2.4:1")
        self.assertEqual(w.aspect_ratio(5760, 4224), "1.36:1")

    def test_columns_that_say_nothing_are_left_out(self):
        facts = [w.state_facts(a) for a in OPTIONS["actions"] if w.action_group(a) == "open"]
        names = [c for c, _h, _w in w.table_columns(facts)]
        self.assertNotIn("remux", names)                                  # every state: no remux
        self.assertNotIn("c3", names)
        self.assertEqual(names[:2], ["res", "aspect"])
        needs = [dict(facts[0], remux="Yes")] + facts[1:]
        self.assertIn("remux", [c for c, _h, _w in w.table_columns(needs)])

    def test_ellipsize(self):
        measure = len                                                     # one pixel per character
        self.assertEqual(w.ellipsize("short", 10, measure), "short")
        cut = w.ellipsize("300 Mbps; PAL only; record 140M", 12, measure)
        self.assertTrue(cut.endswith("…") and len(cut) <= 12, cut)

    def test_unsaid_facts_are_a_dash_not_a_guess(self):
        f = w.state_facts({"name": "Some state", "text": "", "args": []})
        self.assertEqual((f["res"], f["remux"], f["focus"], f["c3"], f["notes"]), ("—",) * 4 + ("",))


class StepProgressTests(unittest.TestCase):
    def run_lines(self, lines, code=0):
        p = w.StepProgress()
        p.start()
        for line in lines:
            p.feed(line)
        return p

    RULE = "=" * 78

    def test_live_session(self):
        p = self.run_lines([self.RULE, "Step 1 of 9: ogsq_v3, the full-height picture", "Step 1 of 9: done",
                            "", self.RULE, "Step 2 of 9: outsz2560_v1, the output size"])
        self.assertEqual((p.total, p.done, p.current), (9, 1, 2))
        self.assertTrue(p.status().startswith("Step 2 of 9: outsz2560_v1"))
        p.feed("Step 2 of 9: done")
        p.finish(0)
        self.assertEqual((p.state, p.done), ("done", 9))

    def test_stopped(self):
        p = self.run_lines([self.RULE, "Step 1 of 9: a", "Step 1 of 9: done", self.RULE, "Step 2 of 9: b", "STOPPED at step 2: not done."])
        p.finish(1)
        self.assertEqual((p.state, p.done), ("stopped", 1))
        self.assertEqual(p.status(), "Stopped at step 2 of 9 (1 done).")

    def test_waiting_before_any_step(self):
        p = self.run_lines(["Waiting for the camera to show as a USB drive"])
        self.assertIn("Starting", p.status())
        p.finish(1)
        self.assertEqual(p.status(), "Stopped before the first step.")

    def test_simulated_passes_before_the_real_session_are_ignored(self):
        sim = []
        for _ in range(3):                                                # the self-test's simulated runs print the same lines
            for n in range(1, 10):
                sim += [self.RULE, "Step %d of 9: x" % n, "Step %d of 9: done" % n]
        p = self.run_lines(["not done. Before it, the whole plan runs on the simulated camera, and each library passes its own refusals"]
                           + sim)
        self.assertEqual((p.total, p.done), (0, 0))
        self.assertIn("simulated camera", p.status())
        p.feed("Found a camera in service mode")
        for line in [self.RULE, "Step 1 of 9: ogsq_v3, the full-height picture"]:
            p.feed(line)
        self.assertEqual((p.total, p.done, p.current), (9, 0, 1))

    def test_replug(self):
        p = self.run_lines([self.RULE, "Step 1 of 2: level 16, ddxbase: cave", self.RULE, "", "Step 1: done."])
        self.assertEqual((p.total, p.done), (2, 1))

    def test_offline(self):
        p = self.run_lines(["The 6 pinned libraries are present and have the pinned hashes.", "--- step 1: level 13, x: --dry-run",
                            "--- step 2: level 5, y: --dry-run"])
        self.assertEqual((p.total, p.done, p.current), (6, 1, 2))
        p.feed("The 6 steps in ONE session on the simulated camera: every check passed. Nothing was sent to any device.")
        self.assertEqual(p.done, 6)


class NoiseReductionNoteTests(unittest.TestCase):
    def test_note_for_every_saved_switch_off(self):
        for args in (["--nr-off"], ["--nrv-off"], ["--nr-off-only"], ["--nr-off", "--lim28-off"], ["--nrc-off"]):
            self.assertIn("STAYS OFF after a cold boot", w.nr_note(args), args)

    def test_putback_asks_for_the_saving_sequence(self):
        note = w.nr_note(["--nr-putback", "--nr-off", "--lim28-off"])
        self.assertIn("saving sequence", note)
        self.assertNotIn("STAYS OFF", note)

    def test_no_note_when_noise_reduction_is_untouched(self):
        for args in ([], ["--nr-on"], ["--nrs-off"], ["--lim28-off"], ["--big6-only"]):
            self.assertEqual(w.nr_note(args), "", args)

    def test_every_nr_off_choice_gets_the_note(self):
        nr = next(c for c in OPTIONS["choices"] if c["name"] == "Noise reduction")
        for opt in nr["options"]:
            saved = any(a in opt["args"] for a in ("--nr-off", "--nrv-off"))
            self.assertEqual(bool(w.nr_note(opt["args"])), saved, opt["name"])


class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = w.settings_path(OPTIONS, system="macos", home=self.dir.name)

    def tearDown(self):
        self.dir.cleanup()

    def test_paths_per_system(self):
        self.assertEqual(w.settings_path(OPTIONS, system="windows", env={"APPDATA": "/a"}), Path("/a/Open Gate/A7 IV/settings.json"))
        self.assertEqual(w.settings_path(OPTIONS, system="linux", env={}, home="/h"), Path("/h/.config/open-gate/A7 IV/settings.json"))
        self.assertEqual(w.settings_path(OPTIONS, system="linux", env={"XDG_CONFIG_HOME": "/x"}, home="/h"),
                         Path("/x/open-gate/A7 IV/settings.json"))

    def test_round_trip_by_name(self):
        box = OPTIONS["boxes"][1]["name"]
        s = w.settings_from_picks(OPTIONS, 2, {"Video system": 2, "Noise reduction": 2}, {box: True}, ["--rate100"], "6.02")
        w.write_settings(self.path, s)
        self.assertEqual(json.loads(self.path.read_text())["action"], OPTIONS["actions"][2]["name"])
        action, choices, boxes, extra, firmware = w.picks_from_settings(OPTIONS, w.read_settings(self.path))
        self.assertEqual((action, choices["Video system"], choices["Noise reduction"], boxes[box], extra, firmware),
                         (2, 2, 2, True, "--rate100", "6.02"))

    def test_unknown_names_fall_back_to_defaults(self):
        action, choices, boxes, _extra, firmware = w.picks_from_settings(
            OPTIONS, {"format": 1, "action": "gone", "choices": {"Video system": "gone"}, "boxes": {OPTIONS["boxes"][0]["name"]: "yes"},
                      "firmware": 6.02})
        self.assertEqual(action, 0)
        self.assertEqual(choices["Video system"], OPTIONS["choices"][0].get("default", 0))
        self.assertFalse(boxes[OPTIONS["boxes"][0]["name"]])
        self.assertEqual(firmware, "")

    def test_damaged_or_foreign_file_means_defaults(self):
        self.path.parent.mkdir(parents=True)
        for text in ("{bad", "[]", '{"format": 2}'):
            self.path.write_text(text)
            self.assertEqual(w.read_settings(self.path), {})
        self.assertEqual(w.read_settings(self.path.with_name("missing.json")), {})


class Event:
    def __init__(self, type, delta=0, num=None):
        self.type, self.delta, self.num = type, delta, num


@unittest.skipIf(w is None, "this Python has no tkinter")
class ScrollTests(unittest.TestCase):
    def test_touchpad_uses_signed_low_16_bits(self):
        self.assertEqual(w.scroll_steps(Event("39", (3 << 16) | (-5 & 0xFFFF))), 5)
        self.assertEqual(w.scroll_steps(Event("39", 7)), -7)
        self.assertEqual(w.scroll_steps(Event("39", 9 << 16)), 0)                 # sideways only

    def test_wheel_notches_and_small_deltas(self):
        self.assertEqual(w.scroll_steps(Event("MouseWheel", 120)), -40)
        self.assertEqual(w.scroll_steps(Event("MouseWheel", -240)), 80)
        self.assertEqual(w.scroll_steps(Event("MouseWheel", -2)), 20)
        self.assertEqual(w.scroll_steps(Event("MouseWheel", 0)), 0)

    def test_x11_buttons(self):
        self.assertEqual(w.scroll_steps(Event("ButtonPress", num=4)), -40)
        self.assertEqual(w.scroll_steps(Event("ButtonPress", num=5)), 40)


class FakeKeychain:
    def __init__(self):
        self.store = {}

    def get_password(self, service, account):
        return self.store.get((service, account))

    def set_password(self, service, account, password):
        self.store[(service, account)] = password

    def delete_password(self, service, account):
        self.store.pop((service, account), None)


@unittest.skipIf(w is None, "this Python has no tkinter")
class PasswordTests(unittest.TestCase):
    """The window's handling of sudo's answer, fed through its own queue as the reader thread would."""

    def setUp(self):
        try:
            self.root = tkinter.Tk()
        except tkinter.TclError as exc:
            self.skipTest("no display: %s" % exc)
        self.root.withdraw()
        self.dir = tempfile.TemporaryDirectory()
        self.saved = (w.KEYCHAIN, w.settings_path)
        w.KEYCHAIN = FakeKeychain()
        w.settings_path = lambda o: Path(self.dir.name) / "settings.json"
        self.app = w.App(self.root, w.find_desktop(), OPTIONS)

    def tearDown(self):
        w.KEYCHAIN, w.settings_path = self.saved
        self.root.destroy()
        self.dir.cleanup()

    def finish(self, *events):
        for e in events:
            self.app.q.put(e)
        self.app.poll()

    def test_accepted_password_is_kept_and_saved_in_keychain_when_ticked(self):
        self.app.keychain.set(True)
        self.app.run_password = "pw"
        self.finish(("done", 0))
        self.assertEqual(self.app.password, "pw")
        self.assertEqual(w.keychain_get(OPTIONS), "pw")
        self.assertNotIn("pw", (Path(self.dir.name) / "settings.json").read_text())

    def test_accepted_password_not_in_keychain_when_unticked(self):
        self.app.keychain.set(False)
        self.app.run_password = "pw"
        self.finish(("done", 0))
        self.assertEqual(self.app.password, "pw")
        self.assertIsNone(w.keychain_get(OPTIONS))

    def test_refused_password_is_forgotten_everywhere(self):
        self.app.keychain.set(True)
        w.keychain_set(OPTIONS, "old")
        self.app.password = "old"
        self.app.run_password = "old"
        self.finish(("badpw",), ("done", 1))
        self.assertIsNone(self.app.password)
        self.assertIsNone(w.keychain_get(OPTIONS))

    def test_unticking_deletes_the_keychain_copy(self):
        self.app.keychain.set(True)
        w.keychain_set(OPTIONS, "pw")
        self.app.keychain.set(False)
        self.app.keychain_toggled()
        self.assertIsNone(w.keychain_get(OPTIONS))


if __name__ == "__main__":
    unittest.main()
