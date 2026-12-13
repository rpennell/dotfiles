#include <errno.h>
#include <zmk/split/central.h>
#include <zmk/split/transport/central.h>

int __real_zmk_split_transport_central_peripheral_event_handler(
    const struct zmk_split_transport_central *transport, uint8_t source,
    struct zmk_split_transport_peripheral_event event);

int __wrap_zmk_split_transport_central_peripheral_event_handler(
    const struct zmk_split_transport_central *transport, uint8_t source,
    struct zmk_split_transport_peripheral_event event) {
    // ZMK v0.3 queues a split battery event even for host disconnects. Its slot
    // lookup returns -EINVAL, converted to uint8_t before indexing the battery array.
    if (source >= ZMK_SPLIT_CENTRAL_PERIPHERAL_COUNT) {
        return -EINVAL;
    }

    return __real_zmk_split_transport_central_peripheral_event_handler(transport, source, event);
}
