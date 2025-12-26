# Shim package to allow importing the hyphenated directory 'genai-for-marketing-main'
import os, sys
_here = os.path.dirname(__file__)
# Try sibling or parent path to the hyphenated folder
_candidates = [
    os.path.join(_here, 'genai-for-marketing-main'),
    os.path.abspath(os.path.join(_here, '..', 'genai-for-marketing-main')),
]
for _c in _candidates:
    if os.path.isdir(_c):
        # Make this package namespace search that folder
        __path__ = [
            _c,
        ]
        # Also ensure it's on sys.path for sub-imports
        if _c not in sys.path:
            sys.path.insert(0, _c)
        break
