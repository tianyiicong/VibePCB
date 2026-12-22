# ESP32 LED · 换脚后为什么灯不亮？

Two synthetic netlist excerpts for a firmware review. These files omit power, ratings, footprints and board geometry. They cannot be fabricated.

这是两个手写教学网表片段，省略供电、额定参数、封装和板框，不能直接制板。

```text
A   U1.GPIO4 ─── R1 ─── D1 ─── GND
B   U1.GPIO5 ─── R1 ─── D1 ─── GND
```

Run from the repository root · 在仓库根目录运行

```sh
python3 skills/pcb-tools/scripts/inspect_board.py examples/esp32-led/a.json --pins --compare examples/esp32-led/b.json
```

Expected · 预期只有一个脚的连接发生变化

```json
{"changes": {"R1.1": ["GPIO4", "GPIO5"]}}
```

If firmware still toggles GPIO4, it no longer drives this LED branch on revision B. Check the active board configuration and other GPIO5 users before changing firmware.

若固件仍控制 GPIO4，新版灯支路就收不到该信号。先检查实际编译的板级配置及 GPIO5 是否另有用途。交换 A 和 B 再运行一次，观察差异的方向。
