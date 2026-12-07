import asyncio
import importlib.util
import sys
import os

# .so ဖိုင်ရဲ့ လမ်းကြောင်း
SO_FILE = "mexon_tool.so"  # သင့်ဖိုင်နာမည် အတိအကျ ထည့်ပါ

def load_so_module(filepath):
    if not os.path.exists(filepath):
        print(f"❌ ဖိုင်မတွေ့ပါ: {filepath}")
        sys.exit(1)
        
    # module နာမည် သတ်မှတ်
    module_name = "mexon_tool_module"
    spec = importlib.util.spec_from_file_location(module_name, filepath)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

if __name__ == "__main__":
    print("Loading .so module...")
    tool = load_so_module(SO_FILE)
    
    # .so ထဲက main() ကို ခေါ်ခြင်း
    if hasattr(tool, 'main'):
        try:
            asyncio.run(tool.main())
        except SystemExit:
            pass
        except KeyboardInterrupt:
            print("\n⚠️ Interrupted")
    else:
        print("❌ .so ထဲမှာ main() function မတွေ့ပါ။")
