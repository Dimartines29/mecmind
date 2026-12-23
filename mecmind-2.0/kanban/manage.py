#!/usr/bin/env python3
"""Sobe a tela do Kanban: python3 kanban/manage.py runserver"""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ), str(RAIZ / 'ferramentas')]
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kanban.settings')

from django.core.management import execute_from_command_line

execute_from_command_line(sys.argv)
