#!/bin/bash
# uso: fai.sh SCRIPT.py NOME ... ; vuole nell ambiente Q (cartella di lavoro), B (Blender), PY (python) e F (foglio di provini)
cd "${Q:?}/caterina"; $B -b -P $1 -- $Q/caterina $Q/caterina/$2 "${@:3}" 2>&1 | grep -E "Error|line [0-9]|panni|rror:|^#" ; ls $2_?.png >/dev/null 2>&1 && $PY $F $2.jpg 3 640 $2_?.png
