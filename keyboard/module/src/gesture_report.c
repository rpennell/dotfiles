// Toucan trackpad -> ZMK Layer. Observe before scroll scaling and shortcut mapping.
// Only send gesture transitions, never pointer coordinates or raw motion deltas.
#include <zephyr/kernel.h>
#include <zephyr/input/input.h>
#include <raw_hid/events.h>

BUILD_ASSERT(CONFIG_RAW_HID_REPORT_SIZE >= 32);

// Raw HID 4C 03: byte 2 matches TrackpadGesture in the overlay.
enum gesture {
    CLEAR = 0, CLICK = 1, RIGHT_CLICK = 2,
    SCROLL_UP = 3, SCROLL_DOWN = 4, SCROLL_LEFT = 5, SCROLL_RIGHT = 6,
    ZOOM_IN = 7, ZOOM_OUT = 8,
    SWIPE_UP = 9, SWIPE_DOWN = 10, SWIPE_LEFT = 11, SWIPE_RIGHT = 12,
};

static atomic_t latest;

static void send_gesture(struct k_work *work) {
    uint8_t report[32] = {0x4c, 3, atomic_get(&latest)};
    raise_raw_hid_sent_event(
        (struct raw_hid_sent_event){.data = report, .length = sizeof(report)});
}
static K_WORK_DEFINE(gesture_work, send_gesture);

void report_trackpad_gesture(const struct input_event *event) {
    enum gesture next;
    if (event->type == INPUT_EV_KEY && event->value == 1) {
        // TPS43 can send a tap after touch-up. Keep it until the next contact.
        switch (event->code) {
        case INPUT_BTN_TOUCH: next = CLEAR; break;
        case INPUT_BTN_0: next = CLICK; break;
        case INPUT_BTN_1: next = RIGHT_CLICK; break;
        case INPUT_BTN_NORTH: next = SWIPE_UP; break;
        case INPUT_BTN_SOUTH: next = SWIPE_DOWN; break;
        case INPUT_BTN_WEST: next = SWIPE_LEFT; break;
        case INPUT_BTN_EAST: next = SWIPE_RIGHT; break;
        default: return;
        }
    } else if (event->type == INPUT_EV_REL && event->value != 0) {
        switch (event->code) {
        case INPUT_REL_WHEEL: next = event->value > 0 ? SCROLL_UP : SCROLL_DOWN; break;
        case INPUT_REL_HWHEEL: next = event->value > 0 ? SCROLL_RIGHT : SCROLL_LEFT; break;
        case INPUT_REL_MISC: next = event->value > 0 ? ZOOM_IN : ZOOM_OUT; break;
        default: return;
        }
    } else {
        return;
    }
    if (atomic_set(&latest, next) != next) {
        k_work_submit(&gesture_work);
    }
}
