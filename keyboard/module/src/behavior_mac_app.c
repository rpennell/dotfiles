/* Keep the native Command-Tab switcher open between taps, without another layer. */
#define DT_DRV_COMPAT toucan_behavior_mac_app

#include <drivers/behavior.h>
#include <dt-bindings/zmk/keys.h>
#include <zmk/behavior.h>
#include <zmk/events/keycode_state_changed.h>
#include <zmk/events/layer_state_changed.h>
#include <zmk/events/endpoint_changed.h>

static bool holding_command;
static bool forwarding_enter;

static void finish(int64_t timestamp) {
    if (holding_command) {
        holding_command = false;
        raise_zmk_keycode_state_changed_from_encoded(LGUI, false, timestamp);
    }
}

static int handle(struct zmk_behavior_binding *binding, struct zmk_behavior_binding_event event,
                  bool pressed) {
    if (binding->param1 == 0) {
        if (pressed && !holding_command) {
            holding_command = true;
            raise_zmk_keycode_state_changed_from_encoded(LGUI, true, event.timestamp);
        }
        return raise_zmk_keycode_state_changed_from_encoded(TAB, pressed, event.timestamp);
    }

    if (pressed) {
        forwarding_enter = !holding_command;
        finish(event.timestamp);
    }
    if (forwarding_enter) {
        struct zmk_behavior_binding enter = {.behavior_dev = DEVICE_DT_NAME(DT_NODELABEL(ret_esc))};
        if (pressed) {
            return behavior_keymap_binding_pressed(&enter, event);
        }
        forwarding_enter = false;
        return behavior_keymap_binding_released(&enter, event);
    }
    return ZMK_BEHAVIOR_OPAQUE;
}

static int pressed(struct zmk_behavior_binding *b, struct zmk_behavior_binding_event e) {
    return handle(b, e, true);
}
static int released(struct zmk_behavior_binding *b, struct zmk_behavior_binding_event e) {
    return handle(b, e, false);
}

static int context_changed(const zmk_event_t *event) {
    finish(k_uptime_get());
    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(mac_app_context, context_changed);
ZMK_SUBSCRIPTION(mac_app_context, zmk_layer_state_changed);
ZMK_SUBSCRIPTION(mac_app_context, zmk_endpoint_changed);

static const struct behavior_driver_api api = {
    .binding_pressed = pressed,
    .binding_released = released,
};

BEHAVIOR_DT_INST_DEFINE(0, NULL, NULL, NULL, NULL, POST_KERNEL,
                        CONFIG_KERNEL_INIT_PRIORITY_DEFAULT, &api);
