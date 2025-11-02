#!/usr/bin/env python3
"""
Automatic patch script for js2py Python 3.12 compatibility
"""

import sys
import os
import site

def find_injector_file():
    """Find the injector.py file in installed packages"""
    possible_paths = [
        # User site-packages
        os.path.join(site.USER_SITE, 'js2py', 'utils', 'injector.py'),
        # System site-packages
        os.path.join(site.getsitepackages()[0], 'js2py', 'utils', 'injector.py'),
    ]
    
    # Add common locations
    if sys.platform.startswith('linux'):
        possible_paths.append(
            f'/home/{os.getenv("USER")}/.local/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages/js2py/utils/injector.py'
        )
    
    # Termux
    if os.path.exists('/data/data/com.termux'):
        possible_paths.append(
            f'/data/data/com.termux/files/usr/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages/js2py/utils/injector.py'
        )
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    return None

def patch_file(file_path):
    """Apply the patch to injector.py"""
    print(f"Patching: {file_path}")
    
    try:
        # Read the file
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Check if already patched
        if 'name_translations.get(inst.arg)' in content:
            print("✓ File is already patched!")
            return True
        
        # Apply patch
        old_line = 'arg = name_translations[inst.arg]'
        new_line = 'arg = name_translations.get(inst.arg)'
        
        if old_line in content:
            content = content.replace(old_line, new_line)
            
            # Write back
            with open(file_path, 'w') as f:
                f.write(content)
            
            print("✓ Patch applied successfully!")
            return True
        else:
            print("✗ Could not find the line to patch. File may have been modified.")
            return False
            
    except PermissionError:
        print("✗ Permission denied. Try running with sudo:")
        print(f"  sudo python3 {sys.argv[0]}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def verify_patch():
    """Verify that js2py can be imported"""
    print("\nVerifying patch...")
    try:
        import js2py
        print("✓ js2py imported successfully!")
        
        # Test basic functionality
        result = js2py.eval_js('2 + 2')
        if result == 4:
            print("✓ js2py is working correctly!")
            return True
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        return False

def main():
    print("js2py Python 3.12 Patcher")
    print("=" * 50)
    print(f"Python version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print()
    
    # Check if js2py is installed
    try:
        import js2py
        print("✓ js2py is installed")
    except ImportError:
        print("✗ js2py is not installed. Install it first:")
        print("  pip install js2py")
        sys.exit(1)
    except Exception:
        # It's installed but fails to import - this is expected
        print("✓ js2py is installed (but needs patching)")
    
    # Find the file
    injector_path = find_injector_file()
    
    if not injector_path:
        print("\n✗ Could not find injector.py automatically.")
        print("\nPlease locate it manually and edit line 121:")
        print("  Change: arg = name_translations[inst.arg]")
        print("  To:     arg = name_translations.get(inst.arg)")
        sys.exit(1)
    
    # Apply patch
    if patch_file(injector_path):
        verify_patch()
        print("\n" + "=" * 50)
        print("Patch completed successfully!")
    else:
        sys.exit(1)

if __name__ == '__main__':
    main()
