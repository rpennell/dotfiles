/* Fixed-target bootloader control for the two-half Toucan. Runs on the left central. */
#define DT_DRV_COMPAT zmk_behavior_target_bootloader

#include <errno.h>
#include <zephyr/device.h>
#include <drivers/behavior.h>
#include <zmk/behavior.h>
#include <zmk/split/central.h>

static int pressed(struct zmk_behavior_binding *binding,
                   struct zmk_behavior_binding_event event) {
    struct zmk_behavior_binding boot = {
        .behavior_dev = DEVICE_DT_NAME(DT_NODELABEL(bootloader)),
    };
    switch (binding->param1) {
    case 0:
        /* Direct local invocation deliberately ignores which half supplied the keypress. */
        return behavior_keymap_binding_pressed(&boot, event);
    case 1:
        /* The Toucan has one peripheral: the right half, in split slot zero. */
        return zmk_split_central_invoke_behavior(0, &boot, event, true);
    default:
        return -EINVAL;
    }
}

static int released(struct zmk_behavior_binding *binding,
                    struct zmk_behavior_binding_event event) {
    return ZMK_BEHAVIOR_OPAQUE;
}

static const struct behavior_driver_api api = {
    .binding_pressed = pressed,
    .binding_released = released,
    .locality = BEHAVIOR_LOCALITY_CENTRAL,
};

BEHAVIOR_DT_INST_DEFINE(0, NULL, NULL, NULL, NULL, POST_KERNEL,
                        CONFIG_KERNEL_INIT_PRIORITY_DEFAULT, &api);
