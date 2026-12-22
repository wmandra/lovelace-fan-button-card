// fan-button-card
// A compact fan button: spinning icon, name, optional secondary info, and a
// background that follows the on/off state. All styles live inside the card's
// own shadow DOM and inline styles, so nothing depends on card-mod.
//
//   type: custom:fan-button-card
//   entity: fan.master_bedroom_fan      # required
//   name: ...                           # text, or a composable name (below)
//   name_parts: [area, device]          # composable name from the editor
//   icon: mdi:fan                       # default: the entity's own icon
//   height: 97px                        # CSS length
//   animate_icon: true                  # spin the icon while the fan is on
//   background_on: ...                  # CSS color or theme name (primary, ...)
//   background_off: ...
//   icon_color_on: primary              # default: primary
//   icon_color_off: ...                 # default: the theme's state icon color
//   show_secondary_info: true           # false hides the line
//   secondary_info: state               # state | last-changed | last-updated |
//                                       # percentage | preset-mode | direction |
//                                       # oscillating | attribute | none
//   attribute: percentage_step          # used when secondary_info is attribute
//   tap_action: {action: toggle}        # toggle | more-info | none
//   hold_action: {action: more-info}
//
// Composable names, as in the Mushroom cards (any order, any combination):
//
//   name:
//     - type: area
//     - type: device
//     - type: entity
//     - type: text
//       text: Fan
//
// A single {type: area} is also accepted. The visual editor sets the same
// thing with name_parts, an ordered list of area, device and entity:
//
//   name_parts: [area, device, entity]
//
// A plain text name wins over name_parts, which wins over a composable name.

const DEFAULTS = {
  height: "97px",
  animate_icon: true,
  background_on: "color-mix(in srgb, var(--primary-color) 20%, var(--card-background-color))",
  background_off: "var(--ha-card-background, var(--card-background-color))",
  icon_color_on: "var(--primary-color)",
  icon_color_off: "var(--state-icon-color)",
  show_secondary_info: true,
  secondary_info: "state",
  tap_action: { action: "toggle" },
  hold_action: { action: "more-info" },
};

const SECONDARY = [
  "state",
  "last-changed",
  "last-updated",
  "percentage",
  "preset-mode",
  "direction",
  "oscillating",
  "attribute",
  "none",
];

const HOLD_MS = 500;

const EDITOR_LABELS = {
  entity: "Entity",
  name: "Custom name",
  name_parts: "Name parts (composed)",
  icon: "Icon",
  show_secondary_info: "Show secondary info",
  secondary_info: "Secondary info",
  animate_icon: "Animate icon",
  height: "Height",
  background_on: "Background when on",
  background_off: "Background when off",
  icon_color_on: "Icon color when on",
  icon_color_off: "Icon color when off",
};

const EDITOR_HELPERS = {
  name: "Text shown instead of the composed name. Leave empty to use the name parts.",
  name_parts: "Area, device and entity in the order added, joined with spaces. Drag to reorder.",
  height: "A CSS length, for example 97px.",
};

class FanButtonCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = undefined;
    this._built = false;
    this._entity = undefined;
    this._registries = [];
    this._holdTimer = undefined;
    this._held = false;
  }

  setConfig(config) {
    if (!config || !config.entity) {
      throw new Error("fan-button-card: 'entity' is required.");
    }
    const merged = { ...DEFAULTS, ...config };
    merged.secondary_info = String(merged.secondary_info ?? "state").replace(/_/g, "-");
    if (!SECONDARY.includes(merged.secondary_info)) {
      throw new Error(
        `fan-button-card: secondary_info must be one of ${SECONDARY.join(", ")}.`
      );
    }
    this._config = merged;
    this._build();
    this._update();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._built) return;

    // hass is set on every state change in the system. Only redraw when this
    // card's entity, or the registries that supply its names, changed.
    const entity = this._getEntity();
    const registries = [hass?.entities, hass?.devices, hass?.areas];
    const same =
      entity === this._entity &&
      registries.every((r, i) => r === this._registries[i]);
    if (same) return;
    this._update();
  }

  getCardSize() {
    return 2;
  }

  _getEntity() {
    return this._hass ? this._hass.states[this._config.entity] : undefined;
  }

  // Bare color names (primary, red, ...) map to the theme variable. Anything
  // else (var(...), hex, rgb, color-mix, ...) is used as given.
  _color(value) {
    const passthrough = ["transparent", "inherit", "currentcolor", "initial", "unset", "none"];
    if (
      typeof value === "string" &&
      /^[a-z]+(-[a-z]+)*$/i.test(value) &&
      !passthrough.includes(value.toLowerCase())
    ) {
      return `var(--${value}-color)`;
    }
    return value;
  }

  _cssValue(value, fallback) {
    return typeof value === "string" && value.trim() ? value : fallback;
  }

  // The structure and styles depend only on the config, so they are built once.
  _build() {
    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          min-width: 0;
        }

        ha-card {
          box-sizing: border-box;
          height: ${this._cssValue(this._config.height, DEFAULTS.height)};
          display: flex;
          align-items: center;
          gap: 12px;
          padding: 0 12px;
          color: var(--primary-text-color);
          border-radius: var(--ha-card-border-radius, 12px);
          box-shadow: var(--ha-card-box-shadow, none);
          border: var(--ha-card-border-width, 0px) solid var(--ha-card-border-color, transparent);
          overflow: hidden;
          cursor: pointer;
          user-select: none;
          -webkit-user-select: none;
          -webkit-tap-highlight-color: transparent;
          outline: none;
        }

        ha-card:focus-visible {
          box-shadow: 0 0 0 2px var(--primary-color);
        }

        .icon-wrap {
          flex: none;
          width: 36px;
          height: 36px;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .icon {
          --mdc-icon-size: 24px;
          display: flex;
          width: 24px;
          height: 24px;
        }

        .icon.spin {
          animation: fan-spin var(--fan-spin-duration, 1s) linear infinite;
        }

        @keyframes fan-spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }

        .text {
          flex: 1 1 auto;
          min-width: 0;
          display: flex;
          flex-direction: column;
          justify-content: center;
          gap: 2px;
        }

        .name {
          font-size: 14px;
          font-weight: 500;
          line-height: 1.3;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .secondary {
          font-size: 12px;
          line-height: 1.3;
          color: var(--secondary-text-color);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
      </style>

      <ha-card role="button" tabindex="0">
        <div class="icon-wrap"><ha-state-icon class="icon"></ha-state-icon></div>
        <div class="text">
          <div class="name"></div>
          <div class="secondary"></div>
        </div>
      </ha-card>
    `;

    const root = this.shadowRoot;
    this._card = root.querySelector("ha-card");
    this._iconEl = root.querySelector(".icon");
    this._nameEl = root.querySelector(".name");
    this._secondaryEl = root.querySelector(".secondary");

    const card = this._card;
    card.addEventListener("pointerdown", () => this._pointerDown());
    card.addEventListener("pointerup", () => this._pointerUp());
    card.addEventListener("pointerleave", () => this._cancelHold());
    card.addEventListener("pointercancel", () => this._cancelHold());
    card.addEventListener("contextmenu", (e) => e.preventDefault());
    card.addEventListener("click", () => this._click());
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        this._run(this._config.tap_action);
      }
    });

    this._built = true;
  }

  _pointerDown() {
    this._held = false;
    this._cancelHold();
    this._holdTimer = setTimeout(() => {
      this._holdTimer = undefined;
      this._held = true;
      this._run(this._config.hold_action);
    }, HOLD_MS);
  }

  _pointerUp() {
    this._cancelHold();
  }

  _cancelHold() {
    if (this._holdTimer) {
      clearTimeout(this._holdTimer);
      this._holdTimer = undefined;
    }
  }

  _click() {
    // A hold already ran its action; the click that ends it is ignored.
    if (this._held) {
      this._held = false;
      return;
    }
    this._run(this._config.tap_action);
  }

  _run(actionConfig) {
    const action = actionConfig?.action ?? "none";
    const entityId = this._config.entity;
    if (action === "toggle") {
      if (!this._hass) return;
      const domain = entityId.split(".")[0];
      if (domain === "fan") {
        this._hass.callService("fan", "toggle", { entity_id: entityId });
      } else {
        this._hass.callService("homeassistant", "toggle", { entity_id: entityId });
      }
    } else if (action === "more-info") {
      this.dispatchEvent(
        new CustomEvent("hass-more-info", {
          detail: { entityId },
          bubbles: true,
          composed: true,
        })
      );
    }
  }

  // The name shown: a plain string, or the parts of a composable name joined
  // with spaces. Falls back to the entity's friendly name.
  _name(entity) {
    let cfg = this._config.name;
    if (typeof cfg === "string" && cfg !== "") return cfg;
    const picked = this._config.name_parts;
    if (Array.isArray(picked) && picked.length) {
      cfg = picked.map((type) => ({ type }));
    }

    const id = this._config.entity;
    const friendly = entity?.attributes?.friendly_name ?? id;
    const parts = Array.isArray(cfg) ? cfg : cfg && typeof cfg === "object" ? [cfg] : null;
    if (!parts) return friendly;

    const h = this._hass;
    const reg = h?.entities?.[id];
    const dev = reg?.device_id ? h?.devices?.[reg.device_id] : undefined;
    const areaId = reg?.area_id ?? dev?.area_id;
    const area = areaId ? h?.areas?.[areaId] : undefined;
    const deviceName = dev ? dev.name_by_user || dev.name : undefined;

    const out = [];
    for (const part of parts) {
      let value;
      switch (part?.type) {
        case "area":
          value = area?.name;
          break;
        case "device":
          value = deviceName;
          break;
        case "entity":
          value =
            reg?.name ||
            (deviceName && friendly.startsWith(`${deviceName} `)
              ? friendly.slice(deviceName.length + 1)
              : friendly);
          break;
        case "text":
          value = part.text;
          break;
        default:
          value = undefined;
      }
      if (value) out.push(value);
    }
    return out.length ? out.join(" ") : friendly;
  }

  _formatState(entity) {
    if (!entity) return "—";
    if (this._hass && typeof this._hass.formatEntityState === "function") {
      try {
        return this._hass.formatEntityState(entity);
      } catch (e) {
        // Fall back to the raw state.
      }
    }
    return entity.state ?? "—";
  }

  _formatAttribute(entity, name) {
    const value = entity?.attributes?.[name];
    if (value === undefined || value === null) return "";
    if (this._hass && typeof this._hass.formatEntityAttributeValue === "function") {
      try {
        return String(this._hass.formatEntityAttributeValue(entity, name));
      } catch (e) {
        // Fall back to the raw value.
      }
    }
    return String(value);
  }

  // Sets the secondary line. Times use Home Assistant's own relative-time
  // element, which keeps itself current.
  _setSecondary(entity) {
    const el = this._secondaryEl;
    const mode = this._config.secondary_info;
    const hidden = mode === "none" || this._config.show_secondary_info === false;
    el.style.display = hidden ? "none" : "";
    if (hidden) {
      el.textContent = "";
      this._timeEl = undefined;
      return;
    }

    if (mode === "last-changed" || mode === "last-updated") {
      const stamp = entity
        ? mode === "last-changed"
          ? entity.last_changed
          : entity.last_updated
        : undefined;
      if (!stamp) {
        el.textContent = "—";
        this._timeEl = undefined;
        return;
      }
      if (!this._timeEl || this._timeEl.parentNode !== el) {
        el.textContent = "";
        this._timeEl = document.createElement("ha-relative-time");
        el.appendChild(this._timeEl);
      }
      this._timeEl.hass = this._hass;
      this._timeEl.datetime = new Date(stamp);
      return;
    }

    this._timeEl = undefined;
    const a = entity?.attributes ?? {};
    let text = "";
    if (mode === "state") {
      text = this._formatState(entity);
    } else if (mode === "percentage") {
      // Only an "on" fan shows its speed; off (or unavailable) shows the state.
      text =
        entity?.state === "on" && a.percentage !== undefined && a.percentage !== null
          ? `${a.percentage}%`
          : this._formatState(entity);
    } else if (mode === "preset-mode") {
      text = this._formatAttribute(entity, "preset_mode");
    } else if (mode === "direction") {
      text = this._formatAttribute(entity, "direction");
    } else if (mode === "oscillating") {
      text = this._formatAttribute(entity, "oscillating");
    } else if (mode === "attribute") {
      text = this._config.attribute ? this._formatAttribute(entity, this._config.attribute) : "";
    }
    el.textContent = text;
  }

  // Updates text, icon and colors in place.
  _update() {
    const config = this._config;
    const entity = this._getEntity();
    this._entity = entity;
    this._registries = [this._hass?.entities, this._hass?.devices, this._hass?.areas];

    const on = entity?.state === "on";
    const name = this._name(entity);
    this._card.setAttribute("aria-label", name);
    this._card.style.background = this._color(on ? config.background_on : config.background_off);
    this._card.style.opacity = entity && entity.state !== "unavailable" ? "" : "0.6";

    this._nameEl.textContent = name;

    this._iconEl.hass = this._hass;
    this._iconEl.stateObj = entity;
    this._iconEl.icon = config.icon ?? (entity ? undefined : "mdi:fan");
    this._iconEl.style.color = this._color(on ? config.icon_color_on : config.icon_color_off);

    const spin = on && config.animate_icon !== false;
    this._iconEl.classList.toggle("spin", spin);
    if (spin) {
      // Faster at a higher speed: 100% turns once a second, 50% every two.
      const pct = Number(entity.attributes?.percentage);
      const duration = pct > 0 ? Math.min(Math.max(100 / pct, 0.5), 6) : 1;
      this._iconEl.style.setProperty("--fan-spin-duration", `${duration}s`);
    } else {
      this._iconEl.style.removeProperty("--fan-spin-duration");
    }

    this._setSecondary(entity);
  }

  static getConfigForm() {
    return {
      schema: [
        { name: "entity", required: true, selector: { entity: { domain: "fan" } } },
        {
          type: "expandable",
          name: "name_group",
          title: "Name",
          flatten: true,
          schema: [
            { name: "name", selector: { text: {} } },
            {
              name: "name_parts",
              selector: {
                select: {
                  multiple: true,
                  reorder: true,
                  options: [
                    { value: "area", label: "Area" },
                    { value: "device", label: "Device" },
                    { value: "entity", label: "Entity" },
                  ],
                },
              },
            },
          ],
        },
        { name: "icon", selector: { icon: {} } },
        { name: "show_secondary_info", selector: { boolean: {} } },
        {
          name: "secondary_info",
          selector: {
            select: {
              mode: "dropdown",
              options: SECONDARY.map((v) => ({ value: v, label: v })),
            },
          },
        },
        { name: "animate_icon", selector: { boolean: {} } },
        {
          type: "expandable",
          name: "appearance",
          title: "Appearance",
          flatten: true,
          schema: [
            { name: "height", selector: { text: {} } },
            { name: "background_on", selector: { ui_color: {} } },
            { name: "background_off", selector: { ui_color: {} } },
            { name: "icon_color_on", selector: { ui_color: {} } },
            { name: "icon_color_off", selector: { ui_color: {} } },
          ],
        },
      ],
      computeLabel: (schema) => EDITOR_LABELS[schema.name],
      computeHelper: (schema) => EDITOR_HELPERS[schema.name],
      // A composable name written in YAML cannot be shown in a text field, so
      // such a card opens in the code editor instead of being overwritten.
      assertConfig: (config) => {
        if (config.name !== undefined && typeof config.name !== "string") {
          throw new Error(
            "A composable name in 'name' is edited in YAML. Use 'name_parts' for the visual editor."
          );
        }
      },
    };
  }

  static getStubConfig() {
    return {
      entity: "",
      show_secondary_info: true,
      secondary_info: "state",
      animate_icon: true,
    };
  }
}

if (!customElements.get("fan-button-card")) {
  customElements.define("fan-button-card", FanButtonCard);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: "fan-button-card",
  name: "Fan Button Card",
  description: "A fan button with a spinning icon, state background and secondary info.",
});
