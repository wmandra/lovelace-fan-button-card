"""Browser tests for fan-button-card (stubbed hass, headless Chromium).

Run: python tests/test_card.py   (needs `pip install playwright` and
`playwright install chromium`; set CHROME_PATH to use an installed browser).
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from playwright.async_api import async_playwright

JS = (Path(__file__).resolve().parent.parent / "lovelace-fan-button-card.js").read_text()
HTML = "<html><body></body></html>"

EVALUATE = """async()=>{
  const S=(s,a={},extra={})=>({state:String(s),attributes:a,last_changed:'2026-12-22T10:00:00+00:00',last_updated:'2026-12-22T10:05:00+00:00',...extra});
  const fmt=x=>x.state==='on'?'On':x.state==='off'?'Off':x.state==='unavailable'?'Unavailable':x.state;
  const fmtAttr=(x,n)=>'<'+n+'>'+x.attributes[n];
  const states={
    'fan.on':S('on',{friendly_name:'Master Bedroom Fan Ceiling',percentage:50,preset_mode:'Auto',direction:'forward',oscillating:true,percentage_step:25}),
    'fan.off':S('off',{friendly_name:'Fan Off',percentage:0}),
    'fan.fast':S('on',{friendly_name:'Fast',percentage:100}),
    'fan.gone':S('unavailable',{friendly_name:'Gone'}),
  };
  const calls=[];
  const hass=(st=states,extra={})=>({states:st,formatEntityState:fmt,formatEntityAttributeValue:fmtAttr,
    entities:{'fan.on':{entity_id:'fan.on',device_id:'d1',area_id:undefined,name:'Ceiling'}},
    devices:{d1:{name:'Master Bedroom Fan',name_by_user:null,area_id:'a1'}},
    areas:{a1:{name:'Master Bedroom'}},
    callService:(d,s,data)=>calls.push([d,s,data]),...extra});
  const mk=(cfg,h=hass())=>{const e=document.createElement('fan-button-card');document.body.appendChild(e);e.setConfig(cfg);e.hass=h;return e};
  const q=(e,s)=>e.shadowRoot.querySelector(s);
  const out={};

  let e=mk({entity:'fan.on'});
  out.defaults={name:q(e,'.name').textContent,secondary:q(e,'.secondary').textContent,spin:q(e,'.icon').classList.contains('spin'),
    height:getComputedStyle(q(e,'ha-card')).height,duration:q(e,'.icon').style.getPropertyValue('--fan-spin-duration')};
  out.bg_defaults=[q(e,'ha-card').style.background,q(mk({entity:'fan.off'}),'ha-card').style.background];
  out.bg_follow_off=[q(mk({entity:'fan.on',state_background:false}),'ha-card').style.background,q(mk({entity:'fan.off',state_background:false,background_on:'red'}),'ha-card').style.background];
  const base=getComputedStyle(q(mk({entity:'fan.on',state_background:false}),'ha-card')).backgroundColor;
  out.bg_follow_off_base=base!=='rgb(62, 71, 88)';

  e=mk({entity:'fan.off',animate_icon:true});
  out.off={spin:q(e,'.icon').classList.contains('spin'),secondary:q(e,'.secondary').textContent};
  e=mk({entity:'fan.fast'});
  out.fast=q(e,'.icon').style.getPropertyValue('--fan-spin-duration');
  out.speeds=[25,33,66].map(p=>q(mk({entity:'fan.on'},hass({'fan.on':S('on',{friendly_name:'X',percentage:p})})),'.icon').style.getPropertyValue('--fan-spin-duration'));
  out.no_pct_speed=q(mk({entity:'fan.on'},hass({'fan.on':S('on',{friendly_name:'X'})})),'.icon').style.getPropertyValue('--fan-spin-duration');
  e=mk({entity:'fan.on',animate_icon:false});
  out.no_anim=q(e,'.icon').classList.contains('spin');

  e=mk({entity:'fan.on',height:'60px'});
  out.height=getComputedStyle(q(e,'ha-card')).height;
  e=mk({entity:'fan.on',height:'   '});
  out.height_fallback=getComputedStyle(q(e,'ha-card')).height;

  // backgrounds by state
  const bg=(cfg)=>{const x=mk(cfg);return q(x,'ha-card').style.background};
  out.bg=[bg({entity:'fan.on',background_on:'#3e4758',background_off:'#292a2e'}),
          bg({entity:'fan.off',background_on:'#3e4758',background_off:'#292a2e'}),
          bg({entity:'fan.on',background_on:'primary'})];
  e=mk({entity:'fan.on',icon_color_on:'red',icon_color_off:'#111'});
  out.icon_on=q(e,'.icon').style.color;
  e=mk({entity:'fan.off',icon_color_on:'red',icon_color_off:'#111'});
  out.icon_off=q(e,'.icon').style.color;

  // secondary info values
  const sec=(v,extra={})=>{const x=mk({entity:'fan.on',secondary_info:v,...extra});const s=q(x,'.secondary');
    return {text:s.textContent,hidden:s.style.display==='none',time:q(x,'ha-relative-time')?q(x,'ha-relative-time').datetime.toISOString():null}};
  out.secondary={state:sec('state'),percentage:sec('percentage'),preset:sec('preset_mode'),preset2:sec('preset-mode'),
    direction:sec('direction'),oscillating:sec('oscillating'),attribute:sec('attribute',{attribute:'percentage_step'}),
    attribute_none:sec('attribute'),none:sec('none'),hidden_flag:sec('state',{show_secondary_info:false}),changed:sec('last-changed'),updated:sec('last_updated')};
  e=mk({entity:'fan.off',secondary_info:'percentage'});
  out.pct_off=q(e,'.secondary').textContent;
  out.pct_gone=q(mk({entity:'fan.gone',secondary_info:'percentage'}),'.secondary').textContent;
  out.pct_on_no_pct=q(mk({entity:'fan.on',secondary_info:'percentage'},hass({'fan.on':S('on',{friendly_name:'X'})})),'.secondary').textContent;
  let bad=null;try{mk({entity:'fan.on',secondary_info:'bogus'})}catch(err){bad=err.message}
  out.bad_secondary=bad;

  // names
  const nm=(name)=>q(mk({entity:'fan.on',name}),'.name').textContent;
  out.names={string:nm('Custom'),area:nm({type:'area'}),
    list:nm([{type:'area'},{type:'device'},{type:'entity'}]),
    entity_only:nm([{type:'entity'}]),
    area_text:nm([{type:'area'},{type:'text',text:'Fan'}]),
    unknown_type:nm([{type:'wat'}]),
    none:nm(undefined),empty_string:nm('')};
  out.floor=q(mk({entity:'fan.on',name:[{type:'floor'},{type:'area'}]},hass(states,{floors:{f1:{name:'Upstairs'}},areas:{a1:{name:'Master Bedroom',floor_id:'f1'}}})),'.name').textContent;
  out.floor_none=q(mk({entity:'fan.on',name:[{type:'floor'}]}),'.name').textContent;
  const noreg=mk({entity:'fan.off',name:[{type:'area'},{type:'device'}]});
  out.names_noreg=q(noreg,'.name').textContent;
  e=mk({entity:'fan.on',name:[{type:'entity'}]},hass(states,{entities:{},devices:{},areas:{}}));
  out.entity_stripped=q(e,'.name').textContent;

  // missing entity, unavailable
  e=mk({entity:'fan.nope'});
  out.missing={name:q(e,'.name').textContent,secondary:q(e,'.secondary').textContent,icon:q(e,'.icon').icon,opacity:q(e,'ha-card').style.opacity};
  e=mk({entity:'fan.gone'});
  out.unavailable={opacity:q(e,'ha-card').style.opacity,spin:q(e,'.icon').classList.contains('spin'),secondary:q(e,'.secondary').textContent};
  e=mk({entity:'fan.on',icon:'mdi:ceiling-fan'});
  out.icon_override=q(e,'.icon').icon;

  // actions
  const more=[];
  e=mk({entity:'fan.on'});
  e.addEventListener('hass-more-info',x=>more.push(x.detail.entityId));
  const card=q(e,'ha-card');
  calls.length=0;
  card.dispatchEvent(new PointerEvent('pointerdown'));card.dispatchEvent(new PointerEvent('pointerup'));card.click();
  out.tap_calls=JSON.stringify(calls);
  card.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));
  card.dispatchEvent(new KeyboardEvent('keydown',{key:' ',bubbles:true}));
  card.dispatchEvent(new KeyboardEvent('keydown',{key:'a',bubbles:true}));
  out.key_calls=calls.length;
  calls.length=0;
  card.dispatchEvent(new PointerEvent('pointerdown'));
  await new Promise(r=>setTimeout(r,650));
  card.dispatchEvent(new PointerEvent('pointerup'));card.click();
  out.hold={more:more.slice(),calls:calls.length};
  card.dispatchEvent(new PointerEvent('pointerdown'));card.dispatchEvent(new PointerEvent('pointerleave'));
  await new Promise(r=>setTimeout(r,650));
  out.leave_cancels=more.length;
  e=mk({entity:'fan.on',tap_action:{action:'more-info'},hold_action:{action:'none'}});
  const m2=[];e.addEventListener('hass-more-info',x=>m2.push(x.detail.entityId));
  calls.length=0;q(e,'ha-card').click();
  out.tap_more_info={more:m2,calls:calls.length};
  e=mk({entity:'fan.on',tap_action:{action:'none'}});
  calls.length=0;q(e,'ha-card').click();out.tap_none=calls.length;
  const lightCalls=[];
  const lh=hass(states,{callService:(d,s,x)=>lightCalls.push([d,s,x])});
  e=mk({entity:'switch.thing',tap_action:{action:'toggle'}},lh);
  q(e,'ha-card').click();out.non_fan_toggle=JSON.stringify(lightCalls);

  // redraw only for own entity or registries; DOM updated in place
  e=mk({entity:'fan.on'});
  let n=0;const orig=e._update.bind(e);e._update=()=>{n++;orig()};
  const nameEl=q(e,'.name');
  const h0=e._hass;
  e.hass={...h0,states:{...states,'light.other':S('on')}};
  out.unrelated_updates=n;
  e.hass={...h0,states:{...states,'fan.on':S('off',{friendly_name:'Master Bedroom Fan Ceiling',percentage:0})}};
  out.related_updates=n;
  out.in_place=q(e,'.name')===nameEl;
  out.after_off={spin:q(e,'.icon').classList.contains('spin'),secondary:q(e,'.secondary').textContent};
  e.hass={...h0,areas:{a1:{name:'Renamed'}}};
  out.registry_updates=n;

  // no formatter
  e=mk({entity:'fan.on'},hass(states,{formatEntityState:undefined,formatEntityAttributeValue:undefined}));
  out.no_formatter=q(e,'.secondary').textContent;

  // setConfig errors, editor and registration
  let err=null;try{document.createElement('fan-button-card').setConfig({})}catch(x){err=x.message}
  out.no_entity=err;
  const C=customElements.get('fan-button-card');
  out.has_form_static=typeof C.getConfigForm;
  const ed=C.getConfigElement();
  out.editor_tag=ed.localName;
  document.body.appendChild(ed);
  ed.hass={x:1};
  ed.setConfig({type:'custom:fan-button-card',entity:'fan.on'});
  const f=ed.querySelector('ha-form');
  const names=(sch)=>sch.flatMap(x=>x.schema?x.schema.map(y=>y.name):[x.name]);
  out.editor_fields=names(f.schema);
  out.editor_data=f.data;
  const nameField=f.schema.find(x=>x.name==='name');
  out.name_selector=[Object.keys(nameField.selector)[0],nameField.context.entity];
  out.labels_missing=names(f.schema).filter(n=>!f.computeLabel({name:n}));
  out.secondary_options=f.schema.find(x=>x.name==='secondary_info').selector.select.options.map(o=>o.value);
  // toggling the secondary info off hides the dropdown and saves the change
  const events=[];ed.addEventListener('config-changed',x=>events.push(x.detail.config));
  f.dispatchEvent(new CustomEvent('value-changed',{detail:{value:{...f.data,show_secondary_info:false}}}));
  out.hidden_fields=names(ed.querySelector('ha-form').schema);
  out.saved=events[0];
  f.dispatchEvent(new CustomEvent('value-changed',{detail:{value:{...f.data,show_secondary_info:true,name:{type:'area'},height:'80px',icon:''}}}));
  out.shown_again=names(ed.querySelector('ha-form').schema).includes('secondary_info');
  out.saved2=events[1];
  ed.setConfig({entity:'fan.on',show_secondary_info:false,secondary_info:'percentage'});
  out.stored_hidden=names(ed.querySelector('ha-form').schema).includes('secondary_info');
  out.appearance_fields=ed.querySelector('ha-form').schema.find(x=>x.name==='appearance').schema.map(x=>x.name);
  out.stub=C.getStubConfig();
  out.registered=window.customCards.map(c=>c.type);
  return out;
}"""

EXPECT = {
    "defaults": {"name": "Master Bedroom Fan Ceiling", "secondary": "On", "spin": True,
                 "height": "97px", "duration": "0.943s"},
    "bg_defaults": ["rgb(62, 71, 88)", "rgb(41, 42, 46)"],
    "bg_follow_off": ["", ""],
    "bg_follow_off_base": True,
    "off": {"spin": False, "secondary": "Off"},
    "fast": "0.667s",
    "no_anim": False,
    "speeds": ["1.333s", "1.161s", "0.821s"],
    "no_pct_speed": "0.667s",
    "height": "60px",
    "height_fallback": "97px",
    "icon_on": "var(--red-color)",
    "icon_off": "rgb(17, 17, 17)",
    "pct_off": "Off",
    "pct_gone": "Unavailable",
    "pct_on_no_pct": "On",
    "bad_secondary": "fan-button-card: secondary_info must be one of state, last-changed, last-updated, percentage, preset-mode, direction, oscillating, attribute, none.",
    "names": {"string": "Custom", "area": "Master Bedroom",
              "list": "Master Bedroom Master Bedroom Fan Ceiling",
              "entity_only": "Ceiling", "area_text": "Master Bedroom Fan",
              "unknown_type": "Master Bedroom Fan Ceiling",
              "none": "Master Bedroom Fan Ceiling", "empty_string": "Master Bedroom Fan Ceiling"},
    "floor": "Upstairs Master Bedroom",
    "floor_none": "Master Bedroom Fan Ceiling",
    "names_noreg": "Fan Off",
    "entity_stripped": "Master Bedroom Fan Ceiling",
    "missing": {"name": "fan.nope", "secondary": "—", "icon": "mdi:fan", "opacity": "0.6"},
    "unavailable": {"opacity": "0.6", "spin": False, "secondary": "Unavailable"},
    "icon_override": "mdi:ceiling-fan",
    "tap_calls": json.dumps([["fan", "toggle", {"entity_id": "fan.on"}]], separators=(",", ":")),
    "key_calls": 3,
    "hold": {"more": ["fan.on"], "calls": 0},
    "leave_cancels": 1,
    "tap_more_info": {"more": ["fan.on"], "calls": 0},
    "tap_none": 0,
    "non_fan_toggle": json.dumps([["homeassistant", "toggle", {"entity_id": "switch.thing"}]], separators=(",", ":")),
    "unrelated_updates": 0,
    "related_updates": 1,
    "in_place": True,
    "after_off": {"spin": False, "secondary": "Off"},
    "registry_updates": 2,
    "no_formatter": "on",
    "no_entity": "fan-button-card: 'entity' is required.",
    "has_form_static": "undefined",
    "editor_tag": "fan-button-card-editor",
    "editor_fields": ["entity", "name", "icon", "show_secondary_info", "secondary_info", "animate_icon", "height", "state_background", "icon_color_on", "icon_color_off"],
    "editor_data": {"show_secondary_info": True, "secondary_info": "state", "animate_icon": True, "state_background": True, "type": "custom:fan-button-card", "entity": "fan.on"},
    "name_selector": ["entity_name", "entity"],
    "labels_missing": [],
    "secondary_options": ["state", "last-changed", "last-updated", "percentage", "preset-mode", "direction", "oscillating", "attribute"],
    "hidden_fields": ["entity", "name", "icon", "show_secondary_info", "animate_icon", "height", "state_background", "icon_color_on", "icon_color_off"],
    "saved": {"type": "custom:fan-button-card", "entity": "fan.on", "show_secondary_info": False},
    "shown_again": True,
    "saved2": {"type": "custom:fan-button-card", "entity": "fan.on", "name": {"type": "area"}, "height": "80px"},
    "stored_hidden": False,
    "appearance_fields": ["height", "state_background", "icon_color_on", "icon_color_off"],
    "stub": {"entity": "", "show_secondary_info": True, "secondary_info": "state", "animate_icon": True, "state_background": True},
    "registered": ["fan-button-card"],
}


def check(out):
    failures = []
    for key, want in EXPECT.items():
        got = out.get(key)
        if got != want:
            failures.append(f"{key}: expected {want!r}, got {got!r}")

    # Backgrounds: the on and off values differ and follow the state.
    bg = out["bg"]
    if not ("62, 71, 88" in bg[0] and "41, 42, 46" in bg[1]):
        failures.append(f"bg: expected on #3e4758 and off #292a2e, got {bg!r}")
    if "var(--primary-color)" not in bg[2]:
        failures.append(f"bg named color: got {bg[2]!r}")

    sec = out["secondary"]
    want_sec = {
        "state": "On", "percentage": "50%", "preset": "<preset_mode>Auto",
        "preset2": "<preset_mode>Auto", "direction": "<direction>forward",
        "oscillating": "<oscillating>true", "attribute": "<percentage_step>25",
    }
    for k, v in want_sec.items():
        if sec[k]["text"] != v:
            failures.append(f"secondary {k}: expected {v!r}, got {sec[k]['text']!r}")
    if sec["attribute_none"]["text"] != "":
        failures.append("secondary attribute without a name should be empty")
    if not sec["hidden_flag"]["hidden"] or sec["hidden_flag"]["text"] != "":
        failures.append("show_secondary_info: false should hide the line")
    if not sec["none"]["hidden"] or sec["state"]["hidden"]:
        failures.append("secondary none should hide the line, state should show it")
    if sec["changed"]["time"] != "2026-12-22T10:00:00.000Z":
        failures.append(f"last-changed: got {sec['changed']['time']!r}")
    if sec["updated"]["time"] != "2026-12-22T10:05:00.000Z":
        failures.append(f"last-updated: got {sec['updated']['time']!r}")
    return failures


async def main():
    async with async_playwright() as p:
        kwargs = {}
        if os.environ.get("CHROME_PATH"):
            kwargs["executable_path"] = os.environ["CHROME_PATH"]
            kwargs["args"] = ["--no-sandbox"]
        browser = await p.chromium.launch(**kwargs)
        page = await browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.set_content(HTML)
        await page.add_script_tag(content=JS)
        out = await page.evaluate(EVALUATE)
        await browser.close()

    failures = check(out)
    if errors:
        failures.append(f"page errors: {errors}")
    if failures:
        print("FAILED")
        for f in failures:
            print(" -", f)
        print(json.dumps(out, indent=1))
        return 1
    print("all browser tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
