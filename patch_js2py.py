#!/usr/bin/env python3
"""
Final, correct patch script for js2py to add Python 3.12 compatibility.
Based on user-provided instructions.
"""

import sys
import os
import subprocess
import sysconfig

def run_cmd(command, description):
    """Runs a command and checks for errors."""
    print(f"- {description}...")
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ✗ ERROR: {result.stderr}")
        return False
    print(f"  ✓ Success")
    return True

def apply_patches():
    """Applies the series of required patches to the js2py library files."""
    print("\n- Applying patches...")
    try:
        site_packages = sysconfig.get_paths()['purelib']

        # === Patch 1: translating_nodes.py ===
        file_to_patch_1 = os.path.join(site_packages, 'js2py', 'translators', 'translating_nodes.py')
        print(f"  - Patching {file_to_patch_1}")
        with open(file_to_patch_1, 'r') as f:
            content = f.read()
        if 'six.integer_types[-1](1e8)' in content:
            print("    ✓ Already patched.")
        else:
            content = content.replace('random.randrange(1e8))', 'random.randrange(six.integer_types[-1](1e8)))')
            with open(file_to_patch_1, 'w') as f:
                f.write(content)
            print("    ✓ Patch applied.")

        # === Patch 2: injector.py ===
        file_to_patch_2 = os.path.join(site_packages, 'js2py', 'utils', 'injector.py')
        print(f"  - Patching {file_to_patch_2}")
        with open(file_to_patch_2, 'r') as f:
            content = f.read()
        
        patches = {
            "LOAD_GLOBAL = opcode.opmap['LOAD_GLOBAL']\nSTORE_FAST = opcode.opmap['STORE_FAST']":
                "LOAD_GLOBAL = opcode.opmap['LOAD_GLOBAL']\nLOAD_ATTR = opcode.opmap.get('LOAD_ATTR')\nSTORE_FAST = opcode.opmap['STORE_FAST']",
            
            "is_new_bytecode = sys.version_info >= (3, 11)\n    # Now we modify the actual bytecode":
                "is_new_bytecode = sys.version_info >= (3, 11)\n    is_new_load_attr = sys.version_info >= (3, 12)\n    # Now we modify the actual bytecode",
            
            "if inst.opcode == LOAD_GLOBAL:":
                "if inst.opcode == LOAD_GLOBAL or (is_new_load_attr and inst.opcode == LOAD_ATTR):"
        }

        for old, new in patches.items():
            if new in content:
                print(f"    ✓ Patch section already applied: '{new[:20]}...'")
            else:
                content = content.replace(old, new)
                print(f"    ✓ Applied patch section: '{new[:20]}...'")

        with open(file_to_patch_2, 'w') as f:
            f.write(content)

        print("  ✓ All patches applied.")
        return True

    except FileNotFoundError as e:
        print(f"  ✗ ERROR: Could not find file to patch: {e.filename}")
        return False
    except Exception as e:
        print(f"  ✗ ERROR: An unexpected error occurred: {e}")
        return False

def main():
    print("=" * 60)
    print("js2py Python 3.12 Final Patcher")
    print("=" * 60)

    # 1. Reinstall js2py to ensure a clean state
    if not run_cmd([sys.executable, '-m', 'pip', 'uninstall', '-y', 'js2py'], "Uninstalling existing js2py"):
        # This is not a fatal error, it might not have been installed
        print("  - Continuing...")
    if not run_cmd([sys.executable, '-m', 'pip', 'install', 'js2py==0.74'], "Installing js2py v0.74"):
        sys.exit(1)

    # 2. Apply the new, correct patches
    if not apply_patches():
        sys.exit(1)

    # 3. Verify the fix
    print("\n- Verifying patches...")
    test_code = """
import js2py
print('  - js2py imported successfully.')
result = js2py.eval_js('2 + 2')
assert result == 4
print(f'  - js2py.eval_js("2 + 2") returned {result}. (OK)')
js_code = \"""function greet(name) {return \"Hello, \" + name + \"!\";}
greet(\"World\");"""
result = js2py.eval_js(js_code)
assert result == 'Hello, World!'
print(f'  - js2py.eval_js with function returned \"{result}\". (OK)')
"""
    if not run_cmd([sys.executable, '-c', test_code], "Running test code"):
        print("\n✗ Verification failed.")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("✓ js2py patched and verified successfully!")
    print("=" * 60)

if __name__ == '__main__':
    main()
