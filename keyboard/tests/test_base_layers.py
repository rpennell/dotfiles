"""Check picker access and overlay priority for the alternate typing layers."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("build", Path(__file__).parents[2] / "karabiner/build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class BaseLayersTest(unittest.TestCase):
    def test_alternate_bases_and_picker(self):
        layers = build.draft_layers()
        for name, positions in (("BASE2", (28, 31)), ("BASE3", (27, 32))):
            self.assertIn(name, layers)
            self.assertEqual(layers[name], layers["BASE"])
            self.assertEqual(layers[name + "_M"], layers["MIRROR"])
            for picker, prefix in (("LAYERS", ""), ("STAY", ""),
                                   ("LAYERS_M", "m_"), ("STAY_M", "m_")):
                for pos in positions:
                    self.assertEqual(layers[picker][pos], f"&pick_{prefix}{name.lower()}")

    def test_shift_layers_toggles_map_without_changing_layer(self):
        keymap = build.zmk_keymap()
        for name, keys in build.draft_layers().items():
            self.assertEqual(keys[0], "&layers_map", name)
            self.assertEqual(keys[11], "&layers_map", name)
        body = keymap.split("layers_map: layers_map {", 1)[-1].split("};", 1)[0]
        self.assertIn('compatible = "zmk,behavior-mod-morph";', body)
        self.assertIn("bindings = <&mo LAYERS>, <&kp F18>;", body)
        self.assertIn("mods = <(MOD_LSFT|MOD_RSFT)>;", body)
        self.assertNotIn("keep-mods", body)  # The app registers F18 with no modifiers.

    def test_overlays_outrank_all_typing_layers(self):
        order = build.ALL_ZMK_LAYERS
        for base in ("BASE", "BASE2", "BASE3", "MIRROR", "BASE2_M", "BASE3_M"):
            self.assertIn(base, order)
            for overlay in ("SYM", "MAC", "INPUT", "LAYERS", "LAYERS_M", "STAY", "STAY_M"):
                self.assertLess(order.index(base), order.index(overlay), (base, overlay))
        for name in build.ZMK_LAYERS[1:]:
            self.assertGreater(order.index(name + "_M"), order.index(name))


if __name__ == "__main__":
    unittest.main()
