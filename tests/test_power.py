import unittest
from unittest import mock

from test_displayctl import d

LIVE = [{"name": "DP-1", "description": "Dell A 1", "disabled": False},
        {"name": "HDMI-A-1", "description": "Sony TV 2", "disabled": False}]
RULE = 'hl.monitor({ output = "desc:Sony TV 2", mode = "3840x2160@60.00", position = "0x0" })'


class Power(unittest.TestCase):
    def test_off_keeps_the_rule_and_on_restores_it(self):
        off, _ = d.set_disabled(RULE, LIVE[1], LIVE, True)
        self.assertIn('position = "0x0", disabled = true', off)
        on, _ = d.set_disabled(off, LIVE[1], LIVE, False)
        self.assertEqual(on, RULE)

    def test_a_bare_rule_is_removed_again(self):
        off, _ = d.set_disabled("-- x", LIVE[1], LIVE, True)
        self.assertEqual(off.split("\n")[1], 'hl.monitor({ output = "desc:Sony TV 2", disabled = true })')
        self.assertEqual(d.set_disabled(off, LIVE[1], LIVE, False)[0], "-- x")

    def test_refuses_the_only_active_monitor(self):
        live = [LIVE[0], {**LIVE[1], "disabled": True}]
        with mock.patch.object(d, "live_monitors", lambda: live), \
                mock.patch.object(d, "load_trial", lambda: None), \
                mock.patch.object(d, "persist") as persist, \
                mock.patch.object(d, "monitors_lock"):
            with self.assertRaises(RuntimeError):
                d.cmd_power("DP-1", "off")
        persist.assert_not_called()

    def test_rescue_only_when_nothing_is_on(self):
        for disabled, calls in ((False, 0), (True, 2)):
            live = [{**m, "disabled": disabled} for m in LIVE]
            with mock.patch.object(d, "live_monitors", lambda: live), \
                    mock.patch.object(d, "monitors_lock"), \
                    mock.patch.object(d, "hyprctl", return_value="ok") as hyprctl:
                d.cmd_rescue()
            self.assertEqual(hyprctl.call_count, calls)


class Project(unittest.TestCase):
    def test_plans_turn_monitors_on_before_off(self):
        plan = d.project_plan("only", "HDMI-A-1", LIVE)
        self.assertEqual([(m["name"], off) for m, off, _ in plan], [("HDMI-A-1", False), ("DP-1", True)])
        plan = d.project_plan("duplicate", "", LIVE)
        self.assertEqual([(m["name"], mirror) for m, _, mirror in plan], [("DP-1", ""), ("HDMI-A-1", "DP-1")])
        self.assertRaises(ValueError, d.project_plan, "only", "DP-9", LIVE)

    def test_extend_drops_the_mirror(self):
        copy, _ = d.set_disabled(RULE, LIVE[1], LIVE, False, "DP-1")
        self.assertIn('mirror = "DP-1"', copy)
        self.assertEqual(d.set_disabled(copy, LIVE[1], LIVE, False)[0], RULE)
