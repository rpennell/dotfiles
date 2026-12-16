"""Exercise the left half's split event wrapper without a board or ZMK SDK."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class SplitEventGuardTest(unittest.TestCase):
    def test_only_right_half_reaches_zmk(self):
        module = Path(__file__).resolve().parents[1] / 'module'
        cmake = (module / 'CMakeLists.txt').read_text()
        self.assertIn('src/split_event_guard.c', cmake)
        self.assertIn('--wrap=zmk_split_transport_central_peripheral_event_handler', cmake)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            split = root / 'zmk/split'
            (split / 'transport').mkdir(parents=True)
            (split / 'central.h').write_text('#define ZMK_SPLIT_CENTRAL_PERIPHERAL_COUNT 1\n')
            (split / 'transport/central.h').write_text('''
#include <stdint.h>
struct zmk_split_transport_central;
struct zmk_split_transport_peripheral_event { int level; };
''')
            test = root / 'test.c'
            test.write_text('''
#include <assert.h>
#include "split_event_guard.c"
static int calls;
int __real_zmk_split_transport_central_peripheral_event_handler(
    const struct zmk_split_transport_central *transport, uint8_t source,
    struct zmk_split_transport_peripheral_event event) {
    assert(source == 0 && event.level == 72);
    ++calls;
    return 17;
}
int main(void) {
    struct zmk_split_transport_peripheral_event event = {0};
    for (int i = 1; i <= UINT8_MAX; ++i) { // Includes the unsigned host lookup error.
        assert(__wrap_zmk_split_transport_central_peripheral_event_handler(0, i, event) == -EINVAL);
    }
    assert(calls == 0);
    event.level = 72;
    assert(__wrap_zmk_split_transport_central_peripheral_event_handler(0, 0, event) == 17);
    assert(calls == 1);
}
''')
            exe = root / 'test'
            subprocess.run(['cc', '-std=c11', '-I', root, '-I', module / 'src',
                            test, '-o', exe], check=True)
            subprocess.run([exe], check=True)
