#!/usr/bin/env python3
import sys
import os
import site

def find_js2py_file(filename):
    """Find a js2py file"""
    possible_bases = [
        '/data/data/com.termux/files/usr/lib/python3.12/site-packages',
        site.getsitepackages()[0] if site.getsitepackages() else None,
        site.USER_SITE,
    ]
    
    for base in possible_bases:
        if base and os.path.exists(base):
            path = os.path.join(base, 'js2py', filename)
            if os.path.exists(path):
                return path
    return None

def patch_injector():
    """Patch injector.py for Python 3.12"""
    path = find_js2py_file('utils/injector.py')
    if not path:
        print("✗ Could not find injector.py")
        return False
    
    print(f"Patching injector.py: {path}")
    
    with open(path, 'r') as f:
        content = f.read()
    
    if 'name_translations.get(inst.arg)' in content:
        print("  ✓ Already patched")
        return True
    
    # Use regex for robustness against whitespace
    import re
    pattern = re.compile(r"arg\s*=\s*name_translations\[inst\.arg\]")
    if not pattern.search(content):
        print("  ✓ Does not need patching")
        return True

    new_content = pattern.sub("arg = name_translations.get(inst.arg)", content)
    
    with open(path, 'w') as f:
        f.write(new_content)
    
    print("  ✓ Patched successfully")
    return True

def patch_jseval():
    """Patch jseval.py for Python 3.11+ by overwriting it."""
    path = find_js2py_file('host/jseval.py')
    if not path:
        print("✗ Could not find jseval.py")
        return False
    
    print(f"Patching jseval.py by overwriting: {path}")
    
    # This is the known good content for jseval.py
    new_content = """# -*- coding: utf-8 -*-
import inspect
from ..base import PyJs, Js, undefined

@PyJs
def Eval(this, args):
    code = args.get(0)
    if not code.is_string():
        return code.to_string()

    import sys
    local_scope = None
    try:
        if sys.version_info >= (3, 11):
            frame = inspect.stack()[3].frame
            local_scope = frame.f_locals.get('var')
        else:
            local_scope = inspect.stack()[3][0].f_locals.get('var')
    except:
        pass # ignore errors in getting local scope
        
    if local_scope:
        res = PyJs(eval(code.to_string().value, local_scope, local_scope))
    else:
        # fallback to global scope if we fail to get local
        res = PyJs(eval(code.to_string().value, this, this))
        
    return res
"""
    
    try:
        with open(path, 'w') as f:
            f.write(new_content)
        print("  ✓ Overwrote successfully")
        return True
    except Exception as e:
        print(f"  ✗ Failed to overwrite: {e}")
        return False

def main():
    print("=" * 60)
    print("js2py Python 3.12 Complete Patcher")
    print("=" * 60)
    
    success = True
    success &= patch_injector()
    success &= patch_jseval()
    
    if success:
        print("\n" + "=" * 60)
        print("✓ All patches applied successfully!")
        print("=" * 60)
        
        print("\nTesting js2py...")
        try:
            # Clear any cached modules
            modules_to_clear = ['js2py', 'js2py.utils.injector', 'js2py.host.jseval', 'js2py.base']
            for module in modules_to_clear:
                if module in sys.modules:
                    del sys.modules[module]
            import js2py
            result = js2py.eval_js('2 + 2')
            assert result == 4
            print(f"  2 + 2 = {result} (OK)")

            js_code = """function greet(name) {return \"Hello, \" + name + \"!";} greet(\"World\");"""
            result = js2py.eval_js(js_code)
            assert result == "Hello, World!"
            print(f"  greet('World') = {result} (OK)")

            print("\n✓ js2py is working correctly!")
        except Exception as e:
            print(f"✗ Test failed: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    else:
        print("\n✗ Some patches failed")
        sys.exit(1)

if __name__ == '__main__':
    main()