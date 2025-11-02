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
    
    content = content.replace(
        "arg = name_translations[inst.arg]",
        "arg = name_translations.get(inst.arg)"
    )
    
    with open(path, 'w') as f:
        f.write(content)
    
    print("  ✓ Patched successfully")
    return True

def patch_jseval():
    """Patch jseval.py for Python 3.12"""
    path = find_js2py_file('host/jseval.py')
    if not path:
        print("✗ Could not find jseval.py")
        return False
    
    print(f"Patching jseval.py: {path}")
    
    with open(path, 'r') as f:
        content = f.read()
    
    if "sys.version_info >= (3, 11)" in content:
        print("  ✓ Already patched")
        return True
    
    old = "local_scope = inspect.stack()[3][0].f_locals['var']"
    new = """import sys
    if sys.version_info >= (3, 11):
        frame = inspect.stack()[3].frame
        local_scope = frame.f_locals.get('var')
    else:
        local_scope = inspect.stack()[3][0].f_locals.get('var')"""
    
    if old in content:
        content = content.replace(old, new)
        
        with open(path, 'w') as f:
            f.write(content)
        
        print("  ✓ Patched successfully")
        return True
    else:
        print("  ✗ Could not find code to patch")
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
            print(f"  2 + 2 = {result}")
            print("✓ js2py is working!")
        except Exception as e:
            print(f"✗ Test failed: {e}")
    else:
        print("\n✗ Some patches failed")
        sys.exit(1)

if __name__ == '__main__':
    main()
