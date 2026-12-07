#!/usr/bin/env python3
"""
run_mexon.py — Runner for mexon_tool.so

Usage:
    python3 run_mexon.py

- mexon_tool.so ကို current directory မှာ ရှာမယ်
- Termux exec-safe dir ($HOME) ကို copy
- import လုပ်ပြီး main() ကို asyncio.run() နဲ့ ခေါ်
"""

import os
import sys
import shutil
import asyncio
import traceback

MODULE_NAME = "mexon_tool"
SO_NAME     = MODULE_NAME + ".so"

# ── 1. .so ရှာမယ် ────────────────────────────────────────
so_path = os.path.join(os.getcwd(), SO_NAME)
if not os.path.isfile(so_path):
    # တခြား extension (.cpython-*.so) ကို ရှာ
    for f in os.listdir(os.getcwd()):
        if f.startswith(MODULE_NAME) and f.endswith(".so"):
            so_path = os.path.join(os.getcwd(), f)
            SO_NAME = f
            break
    else:
        print(f"❌ '{MODULE_NAME}.so' not found in: {os.getcwd()}")
        print("   Compile mexon_tool.py → mexon_tool.so first.")
        sys.exit(1)

# ── 2. Termux exec-safe dir ကို copy ─────────────────────
safe_dir = os.path.join(
    os.environ.get("HOME", "/data/data/com.termux/files/home"),
    ".mexon_lib"
)
os.makedirs(safe_dir, exist_ok=True)

safe_so = os.path.join(safe_dir, SO_NAME)
try:
    shutil.copy2(so_path, safe_so)
    os.chmod(safe_so, 0o755)
except Exception as e:
    print(f"⚠️  Copy failed ({e}); importing from original path.")
    safe_dir = os.getcwd()
    safe_so  = so_path

# ── 3. Import ────────────────────────────────────────────
if safe_dir not in sys.path:
    sys.path.insert(0, safe_dir)

try:
    mexon_tool = __import__(MODULE_NAME)
except ImportError as e:
    print(f"❌ Failed to import '{MODULE_NAME}'. Error: {e}")
    print(f"   Path: {safe_dir}")
    sys.exit(1)

# ── 4. main() ရှိမရှိ စစ် ───────────────────────────────
if not hasattr(mexon_tool, "main"):
    print(f"❌ '{MODULE_NAME}' module has no 'main()' function.")
    print("   Make sure mexon_tool.py defines: async def main(): ...")
    sys.exit(1)

# ── 5. Run ───────────────────────────────────────────────
if __name__ == "__main__":
    try:
        if asyncio.iscoroutinefunction(mexon_tool.main):
            asyncio.run(mexon_tool.main())
        else:
            mexon_tool.main()
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
    except SystemExit:
        pass
    except Exception as e:
        print(f"❌ Runtime error: {e}")
        traceback.print_exc()
