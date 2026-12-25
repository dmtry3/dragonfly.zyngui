# Dragonfly Reverb UI

Touch widgets for all **4 Dragonfly Reverb** LV2 plugins (`dragonfly.zyngui.lv2`), built on `zyngui.zynthian_widget_touch.ZynthianTouchWidget`:
- **Dragonfly Early Reflections** (`urn:dragonfly:early`)
- **Dragonfly Hall Reverb** (`https://github.com/michaelwillis/dragonfly-reverb`)
- **Dragonfly Plate Reverb** (`urn:dragonfly:plate`)
- **Dragonfly Room Reverb** (`urn:dragonfly:room`)

## Testing
```bash
ZYNTHIAN_UI_DIR=/home/demetry/projects/zynthian-ui python3 -m unittest discover -s tests -v
```
