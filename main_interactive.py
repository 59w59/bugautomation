#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Interface Interativa Principal
Interface de navegação por setas para o sistema BugBountyPy
"""

import os
import sys
from pathlib import Path

# Adicionar diretório src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from bugbountypy import BugBountyPy
from utils.cli_interface import CLIInterface
from utils.logger import get_logger


def main():
    """
    Função principal da interface interativa
    """
    try:
        # Inicializar logger
        logger = get_logger()
        logger.log_system("Iniciando interface interativa do BugBountyPy", "info")
        
        # Inicializar sistema principal
        bugbounty = BugBountyPy()
        
        if not bugbounty.inicializar_sistema():
            print("❌ Falha na inicialização do sistema")
            sys.exit(1)
        
        # Executar modo interativo
        bugbounty.executar_modo_interativo()
        
    except KeyboardInterrupt:
        print("\n\n⚠ Operação cancelada pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Erro inesperado: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()