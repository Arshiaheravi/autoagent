"""AutoAgent engine package.

The engine is authored as a flat namespace: modules import their siblings by
bare name (``import registry``, ``from models import DEFAULT_MODEL``) and the
same source tree is copied verbatim into ``~/.autoagent/engine`` at install
time, where it runs with that directory on ``sys.path``.

To keep those bare imports working when the tree is instead imported as a
package (``import engine.init_agency`` / ``python3 engine/init_agency.py``),
add this directory to ``sys.path`` on first import. Idempotent and cheap.
"""
import os
import sys

_ENGINE_DIR = os.path.dirname(os.path.abspath(__file__))
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)
