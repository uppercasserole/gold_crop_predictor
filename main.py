import stardew.engine
import sys

from pathlib import Path

file_path = Path(sys.argv[1])

config = stardew.engine.Config.config(file_path.read_text(encoding='utf-8'))

stardew.engine.report(config)

