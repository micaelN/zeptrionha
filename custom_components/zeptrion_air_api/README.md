# Zeptrion Air API (Home Assistant custom integration)

This folder contains a Home Assistant custom integration wrapper for the
`zeptrion_air_api` Python package included in this repository. Copy the
`custom_components/zeptrion_air_api` directory into your Home Assistant
`config/custom_components/` directory to install the integration.

Installation (manual):

1. Copy the `zeptrion_air_api` package root into your Home Assistant `custom_components` folder:

```bash
# from Home Assistant config directory
cp -r /path/to/repo/custom_components/zeptrion_air_api custom_components/
```

2. Ensure the required Python packages are installed in the HA environment (Home Assistant core / virtualenv):

```bash
pip install -r custom_components/zeptrion_air_api/requirements.txt
```

3. Restart Home Assistant and watch the logs for `Zeptrion Air integration initialized`.

Usage:

- The integration fires `zeptrion_air_api_new_panel` events on the HA event bus when new panels are discovered. The event data contains `name`, `ip`, and `port`.
- The integration exposes smart buttons as binary sensors and light channels as switches.

Notes:

- This is a minimal wrapper to make the existing package usable from Home Assistant. For a production integration you may want to add a `config_flow`, unique IDs improvements, translations, and more platform types (covers, sensors).
