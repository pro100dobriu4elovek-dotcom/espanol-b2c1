#!/bin/bash
# tools/pdf.sh <html> <out.pdf> <title>
set -e
S=/tmp/claude-0/s/450708997336/scratchpad
node /home/user/espanol/tools/pdf.js "$1" "$S"
python3 -c "
from pypdf import PdfWriter
import sys
w=PdfWriter(); w.append('$S/c.pdf'); w.append('$S/b.pdf'); w.add_metadata({'/Title':sys.argv[1]}); w.write(sys.argv[2]); print(len(w.pages),'pages')" "$3" "$2"
