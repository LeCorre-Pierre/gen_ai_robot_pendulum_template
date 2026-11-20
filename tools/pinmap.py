import xml.etree.ElementTree as ET
import sys, json

XML = r"D:\Projects\gen_ai_robot_pendulum_deepseek\parts\STM32WB5MMGHx.xml"
NS = "{http://mcd.rou.st.com/modules.php?name=mcu}"

tree = ET.parse(XML)
root = tree.getroot()

pins = {}
for p in root.findall(NS + "Pin"):
    name = p.get("Name")
    pos = p.get("Position")
    typ = p.get("Type")
    sigs = [s.get("Name") for s in p.findall(NS + "Signal")]
    pins[name] = {"pos": pos, "type": typ, "signals": sigs}

if len(sys.argv) > 1 and sys.argv[1] == "--all":
    for n, d in sorted(pins.items(), key=lambda kv: int(kv[1]["pos"])):
        print(f'{d["pos"]:>3} {n:<7} {d["type"]:<6} {", ".join(d["signals"])}')
else:
    sel = sys.argv[1:] or ["PD14", "PA7", "PD15", "PD13", "PB4", "PA1", "PC3", "PA2",
                           "PC10", "PC11", "PA0", "PE3", "PB8", "PA10", "PA4", "PB10",
                           "PD12", "PB2", "PE0", "PC1", "PA5", "PC4", "PC5", "PE1",
                           "PD2", "PD9", "PH0", "PH1", "PC8", "PC9", "PB11", "PB13"]
    for n in sel:
        if n in pins:
            d = pins[n]
            tim = [s for s in d["signals"] if s.startswith("TIM") or s.startswith("LPTIM")]
            print(f'{n:<6} pos={d["pos"]:<3} type={d["type"]:<5} timers={tim}')
            print(f'       all={d["signals"]}')
        else:
            print(f"{n}: NOT PRESENT")
