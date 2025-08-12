#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Pacote Principal
Sistema automatizado de Bug Bounty
"""

__version__ = "1.0.0"
__author__ = "BugBountyPy Team"
__description__ = "Sistema automatizado de Bug Bounty para testes de segurança"

# Importações principais
from .core.config_manager import ConfigManager
from .core.engine import BugBountyEngine
from .utils.logger import BugBountyLogger, get_logger, init_logger
from .utils.cli_interface import CLIInterface
from .utils.menu_manager import MenuManager
from .utils.automated_tests import AutomatedTests
from .tools.tool_manager import ToolManager
from .reports.report_generator import ReportGenerator

__all__ = [
    'ConfigManager',
    'BugBountyEngine',
    'BugBountyLogger',
    'get_logger',
    'init_logger',
    'CLIInterface',
    'MenuManager',
    'AutomatedTests',
    'ToolManager',
    'ReportGenerator'
]