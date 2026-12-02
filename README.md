# voltibri for Home Assistant

Home Assistant integration for [voltibri](https://github.com/voltibri), the energy management for
homes with PV, battery, wallboxes and heat pump. It reads the values of voltibri over HTTP and
creates entities for them, ready for the energy dashboard. This is not an official project of Home
Assistant.

voltibri can publish the same values over MQTT with Home Assistant discovery. With an MQTT broker,
that needs no integration. Use **one** of the two, otherwise every value appears twice.

## Install

**HACS:** *HACS → ⋮ → Custom repositories*, add `https://github.com/voltibri/voltibri-homeassistant`,
type *Integration*, install *voltibri* and restart Home Assistant.

**By hand:** copy `custom_components/voltibri` to the `custom_components` directory of Home
Assistant and restart.

## Set up

1. voltibri must be reachable from Home Assistant: `site.listen: 0.0.0.0:7070` (the default only
   listens on the local machine). The token travels in plain text over `http://`; outside a
   trusted network use a reverse proxy with HTTPS.
2. In voltibri, as administrator, create an access token on the account page (*Konto*, read only
   is enough).
3. *Settings → Devices & services → Add integration → voltibri*: address, token, poll interval.

## Values

The integration creates one entity per value voltibri reports at `GET /api/homeassistant`. The
answer describes every value (key, name, unit, kind), so new values appear without an update of
the integration.

| | Power (W) | Lifetime (kWh) | Today (kWh) |
|---|---|---|---|
| PV | `pv_power` | `pv_energy_total` | `pv_energy_today` |
| House consumption (with wallboxes) | `load_power` | `load_energy_total` | `load_energy_today` |
| Household without wallboxes | `household_power` | | `household_energy_today` |
| Base consumption: without wallboxes, heat pumps, heating rods and air conditioning | `base_power` | | `base_energy_today` |
| Consumption not measured by a device | `rest_power` | | |
| Grid import | `grid_import_power` | `grid_import_energy_total` | `grid_import_energy_today` |
| Feed-in | `grid_export_power` | `grid_export_energy_total` | `grid_export_energy_today` |
| Battery charging | `battery_charge_power` | `battery_charge_energy_total` | `battery_charge_energy_today` |
| Battery discharging | `battery_discharge_power` | `battery_discharge_energy_total` | `battery_discharge_energy_today` |
| Each device | `device_<id>_power` | `device_<id>_energy_total` | `device_<id>_energy_today` |

Also: `grid_power` (+ import), `battery_power` (+ discharge), `battery_soc`, `autarky_today`,
`self_consumption_today`, `grid_cost_today`, `grid_price`, `feedin_price`,
`pv_forecast_rest_today`, wallboxes (plugged in, charging, mode) and heat pumps (thermal power,
COP, temperatures). An unknown value is *unknown* in Home Assistant, never 0; values of removed devices become *unavailable*.

Energy dashboard: grid import/feed-in, PV and battery `*_energy_total`, single devices
`device_<id>_energy_total`.

## Compatibility

voltibri only adds values to `/api/homeassistant` and does not change or remove existing ones.
Should that ever be unavoidable, it will be announced here and in voltibri first.

## License

[Apache-2.0](LICENSE)
