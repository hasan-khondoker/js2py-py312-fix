#!/usr/bin/env python3
"""
Automatic patch script for js2py Python 3.12 compatibility.
Fixes three known issues:
1. KeyError in injector.py.
2. Scope-related errors in jseval.py.
3. AttributeError in base.py during error construction.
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
    """Apply the patch to js2py/utils/injector.py."""
    print(f"Checking: {file_path}")
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        pattern = re.compile(r"arg\s*=\s*name_translations\[inst\.arg\]")
        if not pattern.search(content):
            print("✓ injector.py is already patched.")
            return True
        print(f"Patching injector.py...")
        new_content = pattern.sub("arg = name_translations.get(inst.arg)", content)
        with open(file_path, 'w') as f:
            f.write(new_content)
        print("✓ Patch applied successfully to injector.py!")
        return True
    except Exception as e:
        print(f"✗ Error patching injector.py: {e}")
        return False

def patch_jseval_file(file_path):
    """Overwrites jseval.py with a robustly patched version."""
    print(f"Checking and patching: {file_path}")
    new_content = """# -*- coding: utf-8 -*-
import sys
from ..base import PyJs, Js, undefined

_getframe = sys._getframe

@PyJs
def Eval(this, args):
    code = args.get(0)
    if not code.is_string():
        return code.to_string()
    try:
        local_scope = _getframe(3).f_locals['var']
        res = PyJs(eval(code.to_string().value, local_scope, local_scope))
    except:
        res = PyJs(eval(code.to_string().value, this, this))
    return res
"""
    try:
        with open(file_path, 'w') as f:
            f.write(new_content)
        print("✓ Successfully overwrote jseval.py.")
        return True
    except Exception as e:
        print(f"✗ Error overwriting jseval.py: {e}")
        return False

def patch_base_file(file_path):
    """Apply the patch to js2py/base.py for error handling."""
    print(f"Checking: {file_path}")
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        
        old_type_error = """@PyJs
def TypeError(this, args):
    message = args.get(0)
    return PyJsError(None if message.is_undefined() else message,
                     '%s is not a function' % message.to_string().value)"""

        new_type_error = """@PyJs
def TypeError(this, args):
    message = args.get(0)
    err = PyJsError(None if message.is_undefined() else message)
    err.message = '%s is not a function' % message.to_string().value
    return err"""

        if old_type_error not in content:
            print("✓ base.py TypeError is already patched.")
            return True

        print("Patching base.py...")
        new_content = content.replace(old_type_error, new_type_error)
        with open(file_path, 'w') as f:
            f.write(new_content)
        print("✓ Patch applied successfully to base.py!")
        return True
    except Exception as e:
        print(f"✗ Error patching base.py: {e}")
        return False

def verify_patch():
    """Verify that js2py can be imported and works"""
    print("\nVerifying patch...")
    try:
        modules_to_clear = ['js2py', 'js2py.utils.injector', 'js2py.host.jseval', 'js2py.base']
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

        js_code = """function greet(name) {return \"Hello, \" + name + \"!\";}"""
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
    
    # Find paths
    injector_path = find_site_packages_path('js2py/utils/injector.py')
    jseval_path = find_site_packages_path('js2py/host/jseval.py')
    base_path = find_site_packages_path('js2py/base.py')

    # Patch files
    if injector_path and not patch_injector_file(injector_path):
        sys.exit(1)
    if jseval_path and not patch_jseval_file(jseval_path):
        sys.exit(1)
    if base_path and not patch_base_file(base_path):
        sys.exit(1)
            
    # Verify
    if verify_patch():
        print("\n" + "=" * 50)
        print("Patch process completed successfully!")
    else:
        print("\n" + "=" * 50)
        print("Patch process completed, but verification failed.")
        sys.exit(1)

if __name__ == '__main__':
    main()