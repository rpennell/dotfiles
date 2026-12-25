"""Exercise the real gesture reporter with a synchronous stand-in for Zephyr work."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class GestureReportTest(unittest.TestCase):
    def test_reports(self):
        source = Path(__file__).resolve().parents[1] / "module/src"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("zephyr/kernel.h", "zephyr/input/input.h", "raw_hid/events.h"):
                header = root / name
                header.parent.mkdir(parents=True, exist_ok=True)
                header.touch()
            test = root / "test.c"
            test.write_text(r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#define CONFIG_RAW_HID_REPORT_SIZE 32
#define BUILD_ASSERT(x) _Static_assert(x, #x)
typedef int atomic_t;
static int atomic_get(int *p) { return *p; }
static int atomic_set(int *p, int n) { int old = *p; *p = n; return old; }
struct k_work { void (*run)(struct k_work *); };
#define K_WORK_DEFINE(name, func) struct k_work name = {func}
static void k_work_submit(struct k_work *work) { work->run(work); }
struct input_event { int type, code, value; };
enum { INPUT_EV_KEY, INPUT_EV_REL };
enum { INPUT_BTN_TOUCH, INPUT_BTN_0, INPUT_BTN_1, INPUT_BTN_NORTH, INPUT_BTN_SOUTH,
       INPUT_BTN_WEST, INPUT_BTN_EAST, INPUT_REL_WHEEL, INPUT_REL_HWHEEL,
       INPUT_REL_MISC, INPUT_REL_X, INPUT_REL_Y };
struct raw_hid_sent_event { uint8_t *data; int length; };
static void raise_raw_hid_sent_event(struct raw_hid_sent_event e) {
    fwrite(e.data, 1, e.length, stdout);
}
#include "gesture_report.c"
static void key(int code) {
    report_trackpad_gesture(&(struct input_event){INPUT_EV_KEY, code, 1});
    report_trackpad_gesture(&(struct input_event){INPUT_EV_KEY, code, 0});
}
static void motion(int code, int delta) {
    report_trackpad_gesture(&(struct input_event){INPUT_EV_REL, code, delta});
}
int main(void) {
    key(INPUT_BTN_TOUCH);
    motion(INPUT_REL_X, 350);
    motion(INPUT_REL_Y, -20);
    key(INPUT_BTN_0);
    key(INPUT_BTN_TOUCH);
    key(INPUT_BTN_1);
    motion(INPUT_REL_WHEEL, 10);
    motion(INPUT_REL_WHEEL, 2);
    motion(INPUT_REL_WHEEL, 0);
    motion(INPUT_REL_WHEEL, -1);
    motion(INPUT_REL_HWHEEL, -2);
    motion(INPUT_REL_HWHEEL, 1);
    motion(INPUT_REL_MISC, 5);
    motion(INPUT_REL_MISC, -4);
    key(INPUT_BTN_NORTH);
    key(INPUT_BTN_SOUTH);
    key(INPUT_BTN_WEST);
    key(INPUT_BTN_EAST);
    key(INPUT_BTN_TOUCH);
    key(INPUT_BTN_TOUCH);
}
""")
            exe = root / "test"
            subprocess.run(["cc", "-std=c11", "-I", root, "-I", source, test, "-o", exe], check=True)
            packets = subprocess.check_output([exe])
            expected = b"".join(bytes([0x4c, 3, code]) + bytes(29) for code in (1, 0, *range(2, 13), 0))
            self.assertEqual(packets, expected)
