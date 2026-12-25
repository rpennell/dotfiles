#define DT_DRV_COMPAT toucan_precision_pointer

#include <drivers/input_processor.h>
#include <dt-bindings/zmk/modifiers.h>
#include <zmk/hid.h>

#if IS_ENABLED(CONFIG_LAYER_OVERLAY_REPORT) && DT_INST_PROP(0, report_gestures)
void report_trackpad_gesture(const struct input_event *event);
#endif

static int scale_cursor(const struct device *dev, struct input_event *event, uint32_t param1,
                        uint32_t param2, struct zmk_input_processor_state *state) {
#if IS_ENABLED(CONFIG_LAYER_OVERLAY_REPORT) && DT_INST_PROP(0, report_gestures)
    report_trackpad_gesture(event);
#endif
    if (event->type != INPUT_EV_REL ||
        (event->code != INPUT_REL_X && event->code != INPUT_REL_Y)) {
        return ZMK_INPUT_PROC_CONTINUE;
    }

    /* Keep fractional counts per axis so slow, single-count motion isn't lost. */
    static int remainder[2];
    int axis = event->code == INPUT_REL_Y;
    bool precision = zmk_hid_get_explicit_mods() & (MOD_LSFT | MOD_RSFT);
    int counts = event->value * (precision ? 1 : 2) + remainder[axis];
    if (event->value == 0) {
        return ZMK_INPUT_PROC_CONTINUE;
    }
    /* Round half a count toward the incoming motion; carry the error forward. */
    event->value = (counts + (event->value > 0 ? 2 : -2)) / 4;
    remainder[axis] = counts - event->value * 4;
    return ZMK_INPUT_PROC_CONTINUE;
}

static struct zmk_input_processor_driver_api api = {.handle_event = scale_cursor};

DEVICE_DT_INST_DEFINE(0, NULL, NULL, NULL, NULL, POST_KERNEL,
                      CONFIG_KERNEL_INIT_PRIORITY_DEFAULT, &api);
