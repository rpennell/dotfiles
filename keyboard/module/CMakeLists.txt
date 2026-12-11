# ZMK's user-config workflow automatically loads the repository's zephyr/module.yml.
if(CONFIG_ZMK_SPLIT_ROLE_CENTRAL)
  target_sources(app PRIVATE src/behavior_target_bootloader.c src/precision_pointer.c src/behavior_mac_app.c)
endif()
