"""Valide 05-stm32wb5m.ioc contre 04-...txt et contre le fichier MCU ST.

Trois contrôles :
 1. coherence .ioc <-> fichier d'allocation (broches, labels, signaux, defauts) ;
 2. coherence interne du .ioc (liste Mcu.Pin, unicite, signal declare) ;
 3. validite de chaque signal vis-a-vis des fonctions reelles de la broche (XML).
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(r"D:\Projects\gen_ai_robot_pendulum_deepseek")
DOC = ROOT / "doc" / "pendulum"
ALLOC = DOC / "04-stm32wb5m-pins-allocations.txt"
IOC = DOC / "05-stm32wb5m.ioc"
XML = ROOT / "parts" / "STM32WB5MMGHx.xml"
NS = "{http://mcd.rou.st.com/modules.php?name=mcu}"

errors, warnings = [], []


def err(m):
    errors.append(m)


def warn(m):
    warnings.append(m)


# ---------- 1. fichier d'allocation ----------
alloc = {}
for line in ALLOC.read_text(encoding="utf-8").splitlines():
    if not line.startswith(("P", "PA")) or "|" not in line:
        continue
    f = [x.strip() for x in line.split("|")]
    if len(f) < 8 or not re.fullmatch(r"P[A-H]\d{1,2}", f[0]):
        continue
    alloc[f[0]] = {"pos": f[1], "type": f[2], "signal": f[3], "label": f[4],
                   "conn": f[5], "default": f[6]}

# ---------- 2. fichier .ioc ----------
props = {}
for raw in IOC.read_text(encoding="utf-8").splitlines():
    if not raw.strip() or raw.lstrip().startswith("#"):
        continue
    if "=" not in raw:
        continue
    k, v = raw.split("=", 1)
    props[k.strip()] = v.strip()

mcu_pins = [props[k] for k in props if re.fullmatch(r"Mcu\.Pin\d+", k)]
mcu_pins.sort(key=lambda p: int([k for k in props if props[k] == p and k.startswith("Mcu.Pin")][0][7:]))

ioc_pins = {}
for k, v in props.items():
    m = re.fullmatch(r"(P[A-H]\d{1,2})\.Signal", k)
    if m:
        ioc_pins[m.group(1)] = v

# ---------- 3. capacites reelles du MCU ----------
tree = ET.parse(XML)
caps = {}
for p in tree.getroot().findall(NS + "Pin"):
    caps[p.get("Name")] = [s.get("Name") for s in p.findall(NS + "Signal")]


def signal_is_valid(pin, sig):
    """GPIO_* et GPXTIx relevent de la fonction GPIO de la broche."""
    if pin not in caps:
        return False, "broche absente du XML MCU"
    base = sig[2:] if sig.startswith("S_") else sig
    if sig in ("GPIO_Input", "GPIO_Output", "GPIO_Analog") or sig.startswith("GPXTI"):
        return ("GPIO" in caps[pin]), f"fonctions: {caps[pin]}"
    if sig.startswith("SYS_"):
        return True, "signal systeme"
    if base in caps[pin]:
        return True, ""
    return False, f"'{base}' absent de {caps[pin]}"


print(f"allocation : {len(alloc)} broches")
print(f".ioc       : {len(ioc_pins)} broches declarees, {len(mcu_pins)} dans Mcu.PinX")
print(f"XML MCU    : {len(caps)} broches\n")

# --- coherence des ensembles ---
if set(alloc) != set(ioc_pins):
    only_a = sorted(set(alloc) - set(ioc_pins))
    only_i = sorted(set(ioc_pins) - set(alloc))
    if only_a:
        err(f"broches dans l'allocation mais absentes du .ioc : {only_a}")
    if only_i:
        err(f"broches dans le .ioc mais absentes de l'allocation : {only_i}")

if len(mcu_pins) != len(set(mcu_pins)):
    err("doublon dans la liste Mcu.PinX")
if set(mcu_pins) != set(ioc_pins):
    miss = set(ioc_pins) - set(mcu_pins)
    extra = set(mcu_pins) - set(ioc_pins)
    if miss:
        err(f"broches configurees mais hors Mcu.PinX : {sorted(miss)}")
    if extra:
        err(f"Mcu.PinX reference des broches non configurees : {sorted(extra)}")
if str(len(mcu_pins)) != props.get("Mcu.PinNb"):
    err(f"Mcu.PinNb={props.get('Mcu.PinNb')} alors que {len(mcu_pins)} pins sont listes")

# --- coherence par broche ---
labels = {}
for pin, a in sorted(alloc.items()):
    sig = ioc_pins.get(pin)
    if sig is None:
        continue
    if sig != a["signal"]:
        err(f"{pin}: .ioc signal={sig} <> allocation signal={a['signal']}")
    ok, why = signal_is_valid(pin, sig)
    if not ok:
        err(f"{pin}: signal '{sig}' invalide ({why})")
    lab = props.get(f"{pin}.GPIO_Label")
    if a["label"] and not sig.startswith("SYS_"):
        if lab != a["label"]:
            err(f"{pin}: label .ioc='{lab}' <> allocation='{a['label']}'")
        if lab in labels:
            err(f"label '{lab}' duplique ({labels[lab]} et {pin})")
        labels[lab] = pin
    # defaut
    d = a["default"]
    ps = props.get(f"{pin}.PinState")
    if d in ("0", "1"):
        want = "GPIO_PIN_RESET" if d == "0" else "GPIO_PIN_SET"
        if ps != want and not (d == "0" and ps is None):
            err(f"{pin}: defaut {d} attendu {want}, trouve {ps}")
    # position
    if a["pos"] != caps.get(pin, {}) and pin in caps:
        pass

# --- positions (verif croisee avec le XML) ---
for pin, a in alloc.items():
    node = [p for p in tree.getroot().findall(NS + "Pin") if p.get("Name") == pin]
    if node and node[0].get("Position") != a["pos"]:
        err(f"{pin}: position {a['pos']} <> XML {node[0].get('Position')}")

# --- peripheriques ---
# --- peripheriques attendus en v3 ---
for ip in ("ADC1", "I2C3", "SPI1", "USART1", "LPTIM1", "LPTIM2", "TIM16", "TIM17", "FREERTOS", "IWDG", "RCC", "SYS"):
    if f"{ip}.IPParameters" not in props:
        warn(f"{ip} absent des IPParameters")

for tim in ("TIM1", "TIM2"):
    if props.get(f"{tim}.Encoder_Interface") != "Encoder_Interface":
        err(f"{tim}: interface encodeur non configuree alors que l'allocation v3 l'exige")

key = "TIM16.Channel-PWM\\ Generation1\\ CH1"
if key not in props:
    err("TIM16: canal PWM CH1 non configure alors que l'allocation v3 le demande")
arr = props.get("TIM16.Period")
psc = props.get("TIM16.Prescaler")
if arr and psc:
    f = 64_000_000 / ((int(arr) + 1) * (int(psc) + 1))
    if abs(f - 20_000) > 1:
        err(f"TIM16: frequence calculee {f:.0f} Hz <> 20 kHz")
    else:
        print(f"TIM16: PWM droit {f/1000:.1f} kHz, {int(arr)+1} pas")

if props.get("SYS.TimebaseSource") != "TIM17":
    err("SYS.TimebaseSource doit etre TIM17 (SysTick appartient a FreeRTOS)")

l1 = props.get("LPTIM1.Period")
if l1:
    f = 64_000_000 / int(l1)
    print(f"LPTIM1: PWM gauche {f/1000:.1f} kHz, {int(l1)} pas")
    if abs(f - 20_000) > 50:
        err(f"LPTIM1: {f:.0f} Hz <> 20 kHz attendu")

ips = [props[k] for k in props if re.fullmatch(r"Mcu\.IP\d+", k)]
if str(len(ips)) != props.get("Mcu.IPNb"):
    err(f"Mcu.IPNb={props.get('Mcu.IPNb')} alors que {len(ips)} IP sont listes")

# --- verifications v3 deja effectuees ci-dessus ---
l2 = props.get("LPTIM2.Period")
if l2:
    # LPTIM_CLKSOURCE_APB = 64 MHz, prescaler DIV128 -> 500 kHz
    f = 500_000 / (int(l2) + 1)
    print(f"LPTIM2: reveil controle {f:.1f} Hz")
    if abs(f - 200) > 1:
        err(f"LPTIM2: {f:.1f} Hz <> 200 Hz attendu")

print()
for w in warnings:
    print("AVERTISSEMENT:", w)
for e in errors:
    print("ERREUR      :", e)
print()
print(f"RESULTAT: {len(errors)} erreur(s), {len(warnings)} avertissement(s)")
sys.exit(1 if errors else 0)
