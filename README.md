# Fan Button Card

A compact Home Assistant dashboard button for a fan: a spinning icon, the
fan's name, an optional line of secondary info, and a background that follows
the on/off state.

> **Status:** early release. Options may change between versions.

Every style is drawn inside the card itself, so nothing depends on card-mod
applying CSS to another card's internals. That was the reason for the card:
card-mod styles on a Mushroom fan card stopped applying on a long-running wall
tablet.

## Features

- Icon that spins while the fan is on, faster at a higher speed (the same curve as the Mushroom fan card: 100% turns in 0.67 s, 50% in
  0.94 s, 25% in 1.33 s; can be turned off).
- Background that follows on/off (a toggle; off keeps Home Assistant's own
  card background). The two colors default to `#3e4758` and `#292a2e` and can be
  changed in YAML with any CSS color or theme name.
- Card height is configurable.
- Secondary info: the state, last changed, last updated, speed percentage,
  preset mode, direction, oscillating, any attribute, or none.
- Composable names (area, device, entity, text parts in any order), or a plain
  string. The visual editor uses Home Assistant's own name selector (Composed or
  Custom), the same as the core cards.
- Tap toggles the fan, hold opens more-info (both configurable). Keyboard:
  Enter and Space.
- Visual editor support for the common options.

## Installation

### HACS (custom repository)

1. In HACS, add `https://github.com/wmandra/lovelace-fan-button-card` as a
   custom repository with the dashboard (frontend) category.
2. Install **Fan Button Card** and reload the browser.

### Manual

1. Copy `lovelace-fan-button-card.js` into your `config/www/` folder.
2. Add it as a dashboard resource of type *JavaScript module*:
   `/local/lovelace-fan-button-card.js`.

## Configuration

Minimal:

```yaml
type: custom:fan-button-card
entity: fan.master_bedroom_fan
```

A button named after its area, with a fixed height:

```yaml
type: custom:fan-button-card
entity: fan.master_bedroom_fan
name:
  type: area
height: 97px
```

### Options

| Option | Default | Description |
| --- | --- | --- |
| `entity` | required | The fan (other toggleable entities also work). |
| `name` | the entity's friendly name | A string, or a composable name (below). |
| `icon` | the entity's own icon | Any `mdi:` icon. |
| `height` | `97px` | CSS length. |
| `animate_icon` | `true` | Spin the icon while the entity is `on`. |
| `state_background` | `true` | On: the card's background follows the state, using `background_on` and `background_off`. Off: the card keeps Home Assistant's own card background. |
| `background_on` | `#3e4758` | Background while on (YAML only). CSS color or theme name. Used when `state_background` is on. |
| `background_off` | `#292a2e` | Background while off (YAML only). Used when `state_background` is on. |
| `icon_color_on` | `primary` | CSS color or theme name. |
| `icon_color_off` | the theme's state icon color | CSS color or theme name. |
| `show_secondary_info` | `true` | `false` hides the secondary line. |
| `secondary_info` | `state` | One of the values below. `none` also hides the line. |
| `attribute` | | Attribute to show when `secondary_info` is `attribute`. |
| `tap_action` | `{action: toggle}` | `toggle`, `more-info` or `none`. |
| `hold_action` | `{action: more-info}` | `toggle`, `more-info` or `none`. |

The `percentage` value shows the speed ("50%") while the fan is on and the state
("Off") otherwise.

Secondary info values: `state`, `last-changed`, `last-updated`, `percentage`,
`preset-mode`, `direction`, `oscillating`, `attribute`, `none`. Underscores
work as well as hyphens. Times use Home Assistant's relative time ("an hour
ago") and keep themselves current.

Colors accept a bare theme color name (`red`, `primary`, ...), which maps to
`var(--<name>-color)`, or any CSS color.

### Composable names

```yaml
name:
  - type: area
  - type: device
  - type: entity
  - type: floor
  - type: text
    text: Fan
```

The parts are joined with spaces. A single `{type: area}` is accepted too.
Parts with no value (a device with no area, for example) are skipped, and a
name that ends up empty falls back to the friendly name.

The visual editor's **Name** field is Home Assistant's own name selector, so a
composed name (area, device, entity and floor chips) or a custom text name is
set there, and stored in this form. A `floor` part gives the name of the area's
floor.

### Replacing a Mushroom fan card with card-mod

```yaml
# before
type: custom:mushroom-fan-card
entity: fan.master_bedroom_fan
name:
  type: area
fill_container: false
show_percentage_control: false
card_mod:
  style: |
    ha-card {
      height: 97px !important;
      background: {{ '#3e4758' if is_state(config.entity, 'on') else '#292a2e' }} !important;
    }
    mushroom-shape-icon { --shape-color: none !important; }

# after
type: custom:fan-button-card
entity: fan.master_bedroom_fan
name:
  type: area
height: 97px
```

## Development

```
node --check lovelace-fan-button-card.js
pip install playwright && playwright install chromium
python tests/test_card.py
```

Set `CHROME_PATH` to use an installed Chrome or Chromium instead.

## License

MIT
