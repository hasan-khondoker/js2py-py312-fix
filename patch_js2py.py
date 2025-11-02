#!/usr/bin/env python3
"""
Automatic patch script for js2py Python 3.12 compatibility.
Fixes two known issues:
1. KeyError in injector.py due to bytecode changes.
2. Scope-related errors in jseval.py.
"""

import sys
import os
import re
import site
import importlib

def find_site_packages_path(file_rel_path):
    """Find a file in installed site-packages and return its absolute path."""
    possible_paths = site.getsitepackages()
    if site.USER_SITE:
        possible_paths.insert(0, site.USER_SITE)

    if sys.platform.startswith('linux'):
        possible_paths.append(
            f'/home/{os.getenv("USER")}/.local/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages'
        )
    
    if os.path.exists('/data/data/com.termux'):
        possible_paths.append(
            f'/data/data/com.termux/files/usr/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages'
        )

    for path in possible_paths:
        full_path = os.path.join(path, file_rel_path)
        if os.path.exists(full_path):
            return full_path
            
    try:
        spec = importlib.util.find_spec('js2py')
        if spec and spec.origin:
            base_dir = os.path.dirname(os.path.dirname(spec.origin))
            full_path = os.path.join(base_dir, file_rel_path)
            if os.path.exists(full_path):
                return full_path
    except (ImportError, AttributeError):
        pass

    return None

def patch_injector_file(file_path):
    """Apply the patch to js2py/utils/injector.py using regex for robustness."""
    print(f"Checking: {file_path}")
    
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        
        pattern = re.compile(r"arg\s*=\s*name_translations\[inst\.arg\]")
        if not pattern.search(content):
            print("✓ injector.py does not need patching or is already patched.")
            return True

        print(f"Patching injector.py...")
        new_content = pattern.sub("arg = name_translations.get(inst.arg)", content)
        
        with open(file_path, 'w') as f:
            f.write(new_content)
        
        print("✓ Patch applied successfully to injector.py!")
        return True
            
    except PermissionError:
        print(f"✗ Permission denied for {file_path}. Try running with sudo:")
        print(f"  sudo python3 {sys.argv[0]}")
        return False
    except Exception as e:
        print(f"✗ Error patching injector.py: {e}")
        return False

def patch_jseval_file(file_path):
    """Overwrites jseval.py with a robustly patched version."""
    print(f"Checking and patching: {file_path}")

    new_content = """# -*- coding: utf-8 -*-
import sys
from ..base import PyJs, Js, undefined

# This is a hack to get the caller's scope.
# It grabs a reference to the real _getframe function at module load time
# to protect it from being rebound by the js2py runtime.
_getframe = sys._getframe

@PyJs
def Eval(this, args):
    code = args.get(0)
    if not code.is_string():
        return code.to_string()
    
    # Use the direct reference to _getframe to get the caller's scope.
    try:
        local_scope = _getframe(3).f_locals['var']
        res = PyJs(eval(code.to_string().value, local_scope, local_scope))
    except:
        # fallback to global scope if we fail to get local
        res = PyJs(eval(code.to_string().value, this, this))

    return res
"""
    
    try:
        with open(file_path, 'w') as f:
            f.write(new_content)
        print("✓ Successfully overwrote jseval.py with patched version.")
        return True
    except PermissionError:
        print(f"✗ Permission denied for {file_path}. Try running with sudo:")
        print(f"  sudo python3 {sys.argv[0]}")
        return False
    except Exception as e:
        print(f"✗ Error overwriting jseval.py: {e}")
        return False

def verify_patch():
    """Verify that js2py can be imported and works"""
    print("\nVerifying patch...")
    try:
        modules_to_clear = ['js2py', 'js2py.utils.injector', 'js2py.host.jseval']
        for module in modules_to_clear:
            if module in sys.modules:
                del sys.modules[module]

        import js2py
        print("✓ js2py imported successfully!")
        
        result = js2py.eval_js('2 + 2')
        if result == 4:
            print("✓ js2py.eval_js('2 + 2') returned 4.")
        else:
            print(f"✗ js2py.eval_js('2 + 2') returned {result} instead of 4.")
            return False

        js_code = """
        function greet(name) {
            return "Hello, " + name + "!";
        }
        greet("World");
        """
        result = js2py.eval_js(js_code)
        if result == "Hello, World!":
            print("✓ js2py.eval_js with function returned 'Hello, World!'.")
        else:
            print(f"✗ js2py.eval_js with function returned {result}.")
            return False
            
        print("✓ js2py is working correctly!")
        return True
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("js2py Python 3.12 Patcher")
    print("=" * 50)
    print(f"Python version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print()
    
    try:
        import js2py
    except ImportError:
        print("✗ js2py is not installed. Install it first:")
        print("  pip install js2py")
        sys.exit(1)
    except Exception:
        print("✓ js2py is installed (but needs patching)")

    injector_path = find_site_packages_path('js2py/utils/injector.py')
    if not injector_path:
        print("\n✗ Could not find injector.py automatically.")
    else:
        if not patch_injector_file(injector_path):
            sys.exit(1)

    jseval_path = find_site_packages_path('js2py/host/jseval.py')
    if not jseval_path:
        print("\n✗ Could not find jseval.py automatically.")
    else:
        if not patch_jseval_file(jseval_path):
            sys.exit(1)
            
    if verify_patch():
        print("\n" + "=" * 50)
        print("Patch process completed successfully!")
    else:
        print("\n" + "=" * 50)
        print("Patch process completed, but verification failed.")
        sys.exit(1)

if __name__ == '__main__':
    main()
