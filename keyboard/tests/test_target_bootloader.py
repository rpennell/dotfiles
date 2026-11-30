"""Host-side routing test: compile the actual handler against non-resetting ZMK stubs."""
import pathlib
import subprocess
import tempfile
import unittest


class TargetBootloaderTest(unittest.TestCase):
    def test_fixed_target_ignores_keypress_half(self):
        source = pathlib.Path(__file__).resolve().parents[1] / 'module/src/behavior_target_bootloader.c'
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / 'stub.h').write_text('''
#pragma once
#include <stddef.h>
struct zmk_behavior_binding { const char *behavior_dev; unsigned param1, param2; };
struct zmk_behavior_binding_event { unsigned source; };
struct behavior_driver_api {
 int (*binding_pressed)(struct zmk_behavior_binding *, struct zmk_behavior_binding_event);
 int (*binding_released)(struct zmk_behavior_binding *, struct zmk_behavior_binding_event);
 int locality;
};
#define DEVICE_DT_NAME(x) "bootload"
#define DT_NODELABEL(x) x
#define ZMK_BEHAVIOR_OPAQUE 0
#define BEHAVIOR_LOCALITY_CENTRAL 0
#define BEHAVIOR_DT_INST_DEFINE(...)
int behavior_keymap_binding_pressed(struct zmk_behavior_binding *, struct zmk_behavior_binding_event);
int zmk_split_central_invoke_behavior(unsigned, struct zmk_behavior_binding *, struct zmk_behavior_binding_event, int);
#include <stdbool.h>
''')
            for name in ('zephyr/device.h', 'drivers/behavior.h', 'zmk/behavior.h', 'zmk/split/central.h'):
                header = root / name
                header.parent.mkdir(parents=True, exist_ok=True)
                header.write_text('#include "stub.h"\n')
            test = root / 'test.c'
            test.write_text('''
#include <assert.h>
#include <string.h>
#include "stub.h"
static int local_calls, remote_calls;
int behavior_keymap_binding_pressed(struct zmk_behavior_binding *b, struct zmk_behavior_binding_event e) {
 assert(!strcmp(b->behavior_dev,"bootload")); ++local_calls; return 17;
}
int zmk_split_central_invoke_behavior(unsigned target, struct zmk_behavior_binding *b,
                                    struct zmk_behavior_binding_event e, int state) {
 assert(target==0 && state==1 && !strcmp(b->behavior_dev,"bootload")); ++remote_calls; return -5;
}
#include "behavior_target_bootloader.c"
int main(void) {
 assert(api.locality==BEHAVIOR_LOCALITY_CENTRAL);
 for (unsigned key_half=0; key_half<2; ++key_half) {
  struct zmk_behavior_binding_event event={.source=key_half};
  struct zmk_behavior_binding b={.param1=0};
  int before_local=local_calls, before_remote=remote_calls;
  assert(pressed(&b,event)==17);
  assert(local_calls==before_local+1 && remote_calls==before_remote);
  b.param1=1;
  assert(pressed(&b,event)==-5); /* Transport failures must reach the caller. */
  assert(local_calls==before_local+1 && remote_calls==before_remote+1);
  b.param1=2;
  assert(pressed(&b,event)==-EINVAL);
  released(&b,event);
  assert(local_calls==before_local+1 && remote_calls==before_remote+1);
 }
}
''')
            exe = root / 'test'
            subprocess.run(['cc', '-std=c11', '-I', str(root), '-I', str(source.parent),
                            str(test), '-o', str(exe)], check=True)
            subprocess.run([str(exe)], check=True)


if __name__ == '__main__':
    unittest.main()
