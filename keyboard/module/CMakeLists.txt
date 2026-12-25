# ZMK's user-config workflow automatically loads the repository's zephyr/module.yml.
if(CONFIG_ZMK_SPLIT_ROLE_CENTRAL)
  target_sources(app PRIVATE src/behavior_target_bootloader.c src/precision_pointer.c src/behavior_mac_app.c)
  target_sources_ifdef(CONFIG_LAYER_OVERLAY_REPORT app PRIVATE src/gesture_report.c)
endif()

if(CONFIG_ZMK_SPLIT_BLE_CENTRAL_BATTERY_LEVEL_FETCHING)
  target_sources(app PRIVATE src/split_event_guard.c)
  zephyr_link_libraries(-Wl,--wrap=zmk_split_transport_central_peripheral_event_handler)
endif()
