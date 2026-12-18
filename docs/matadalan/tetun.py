# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Formal written Tetun for the handbook."""
import re


def formal(text):
    """The user guide and the translations of Eduka speak to the reader as
    "ita"; the handbook uses the formal "Ita-Boot" of written Tetun. Text
    that already says "Ita-Boot" stays as it is."""
    text = re.sub(r"\b[Ii]ta-nia\b", 'Ita-Boot nia', text)
    text = re.sub(r"\b[Ii]ta\b(?!-Boot)", 'Ita-Boot', text)
    return text
