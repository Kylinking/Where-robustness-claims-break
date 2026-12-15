"""Toggle the fse_gate patch inside ultralytics A2C2f.

python patch_vanilla.py off   # disable the gate (vanilla YOLOv12)
python patch_vanilla.py on    # restore the gate (student's variant)
"""
import shutil
import sys
from pathlib import Path

import ultralytics

BLOCK = str(Path(ultralytics.__file__).parent / "nn" / "modules" / "block.py")
BAK = BLOCK + ".fsepatch.bak"

INIT = "        self.fse_gate = FreqSpatialGate(c2)"
FWD = '        return self.fse_gate(y) if hasattr(self, "fse_gate") else y'
INIT_OFF = "        pass  # fse_gate disabled: vanilla baseline run"
FWD_OFF = "        return y"

mode = sys.argv[1] if len(sys.argv) > 1 else ""
src = open(BLOCK).read()

if mode == "off":
    assert INIT in src, "init line missing; already patched?"
    assert FWD in src, "forward line missing; already patched?"
    shutil.copyfile(BLOCK, BAK)
    open(BLOCK, "w").write(src.replace(INIT, INIT_OFF).replace(FWD, FWD_OFF))
    print("gate disabled")
elif mode == "on":
    assert INIT_OFF in src, "already restored"
    open(BLOCK, "w").write(src.replace(INIT_OFF, INIT).replace(FWD_OFF, FWD))
    if shutil.os.path.exists(BAK):
        shutil.os.remove(BAK)
    print("gate restored")
else:
    raise SystemExit("usage: patch_vanilla.py off|on")
