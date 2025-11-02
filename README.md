# js2py Python 3.12 Fix

![Python Version](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A script to patch the `js2py==0.74` library to make it compatible with Python 3.12.

## Problem

`js2py` version 0.74 is not compatible with Python 3.12 due to changes in bytecode handling (`LOAD_ATTR` opcode) and other minor incompatibilities. This results in `AttributeError` and `TypeError` exceptions during execution.

## Solution

This repository provides a single, comprehensive script that:
1.  Ensures you have a clean install of `js2py==0.74`.
2.  Applies the necessary patches to `injector.py` and `translating_nodes.py` to add Python 3.12 support.
3.  Verifies that the patches were successful.

## Installation and Patching

Simply run the patch script. It will handle uninstalling any existing `js2py` version and installing the correct one before patching.

```bash
python patch_js2py.py
```

## Manual Patch Details

The script automates the following changes:

**1. In `js2py/utils/injector.py`:**
   - Adds the `LOAD_ATTR` opcode to internal mappings.
   - Adds a version check for Python 3.12+.
   - Modifies the bytecode injection logic to correctly handle the new `LOAD_ATTR` opcode.

**2. In `js2py/translators/translating_nodes.py`:**
   - Corrects a `TypeError` by ensuring an integer is passed to `random.randrange`.

## Usage

After patching, use js2py normally:

```python
import js2py

# Evaluate JavaScript
result = js2py.eval_js('2 + 2')
print(result)  # 4
```
