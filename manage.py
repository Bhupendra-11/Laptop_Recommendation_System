#!/usr/bin/env python
# This command-line entry point passes commands such as runserver and migrate to Django.
# `os` sets the Django settings name; `sys` passes typed commands and arguments.
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lapmate.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)
