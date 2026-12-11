#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Start the strip seal designer with the full model (Linux, macOS). See README.md.
cd "$(dirname "$0")"
python3 -c "import numpy, scipy" 2>/dev/null || python3 -m pip install --user numpy scipy
exec python3 app.py "$@"
