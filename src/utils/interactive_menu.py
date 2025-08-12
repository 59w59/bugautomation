#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Menu Interativo
Interface de menu com navegação por setas para Windows
"""

import os
import sys
import msvcrt
from typing import List, Dict, Any, Optional, Callable
from colorama import init, Fore, Back, Style

# Inicializar colorama para Windows
init(autoreset=True)


class InteractiveMenu:
    """
    Classe para criar menus interativos com navegação por setas
    """
    
    def __init__(self):
        """
        Inicializa o menu interativo
        """
        self.current_selection = 0
        self.options = []
        self.title = ""
        self.subtitle = ""
        
        # Códigos de teclas especiais no Windows
        self.KEY_UP = b'\xe0H'
        self.KEY_DOWN = b'\xe0P'
        self.KEY_ENTER = b'\r'
        self.KEY_ESC = b'\x1b'
        self.KEY_BACKSPACE = b'\x08'
        
        # Símbolos e cores
        self.symbols = {
            'selected': '►',
            'unselected': ' ',
            'bullet': '•',
            'arrow_right': '→',
            'check': '✓',
            'cross': '✗'
        }
        
        self.colors = {
            'title': Fore.CYAN + Style.BRIGHT,
            'subtitle': Fore.MAGENTA,
            'selected': Fore.GREEN + Style.BRIGHT,
            'unselected': Fore.WHITE,
            'border': Fore.BLUE,
            'accent': Fore.YELLOW,
            'muted': Fore.LIGHTBLACK_EX
        }
    
    def clear_screen(self):
        """
        Limpa a tela do terminal
        """
        os.system('cls')
    
    def get_terminal_size(self) -> tuple:
        """
        Obtém o tamanho do terminal
        
        Returns:
            tuple: (largura, altura) do terminal
        """
        try:
            size = os.get_terminal_size()
            return size.columns, size.lines
        except OSError:
            return 80, 25  # Tamanho padrão
    
    def center_text(self, text: str, width: int = None) -> str:
        """
        Centraliza texto na largura especificada
        
        Args:
            text (str): Texto para centralizar
            width (int): Largura para centralização
        
        Returns:
            str: Texto centralizado
        """
        if width is None:
            width, _ = self.get_terminal_size()
        
        # Remove códigos de cor para calcular o comprimento real
        clean_text = self._remove_color_codes(text)
        padding = max(0, (width - len(clean_text)) // 2)
        return ' ' * padding + text
    
    def _remove_color_codes(self, text: str) -> str:
        """
        Remove códigos de cor ANSI do texto
        
        Args:
            text (str): Texto com códigos de cor
        
        Returns:
            str: Texto sem códigos de cor
        """
        import re
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub('', text)
    
    def print_header(self):
        """
        Exibe o cabeçalho do menu
        """
        width, _ = self.get_terminal_size()
        border = '═' * (width - 4)
        
        print(f"{self.colors['border']}╔{border}╗")
        
        if self.title:
            title_line = self.center_text(f"{self.colors['title']}{self.title}", width - 4)
            print(f"{self.colors['border']}║{title_line}{self.colors['border']}║")
        
        if self.subtitle:
            subtitle_line = self.center_text(f"{self.colors['subtitle']}{self.subtitle}", width - 4)
            print(f"{self.colors['border']}║{subtitle_line}{self.colors['border']}║")
        
        if self.title or self.subtitle:
            print(f"{self.colors['border']}║{' ' * (width - 4)}║")
        
        print(f"{self.colors['border']}╚{border}╝{Style.RESET_ALL}")
        print()
    
    def print_options(self):
        """
        Exibe as opções do menu
        """
        for i, option in enumerate(self.options):
            if i == self.current_selection:
                symbol = self.symbols['selected']
                color = self.colors['selected']
                bg_color = Back.BLACK
            else:
                symbol = self.symbols['unselected']
                color = self.colors['unselected']
                bg_color = ''
            
            option_text = option.get('text', str(option))
            description = option.get('description', '')
            
            print(f"  {bg_color}{color}{symbol} {option_text}{Style.RESET_ALL}")
            
            if description and i == self.current_selection:
                print(f"    {self.colors['muted']}{description}{Style.RESET_ALL}")
    
    def print_footer(self):
        """
        Exibe o rodapé com instruções
        """
        width, _ = self.get_terminal_size()
        
        print()
        print(f"{self.colors['muted']}{'─' * width}")
        print(f"{self.colors['accent']}Navegação: {self.colors['unselected']}↑/↓ para mover, Enter para selecionar, ESC para sair")
        print(f"{self.colors['muted']}{'─' * width}{Style.RESET_ALL}")
    
    def display_menu(self):
        """
        Exibe o menu completo
        """
        self.clear_screen()
        self.print_header()
        self.print_options()
        self.print_footer()
    
    def get_key_input(self) -> bytes:
        """
        Captura entrada de teclado no Windows
        
        Returns:
            bytes: Código da tecla pressionada
        """
        key = msvcrt.getch()
        
        # Verificar se é uma tecla especial (seta, F1-F12, etc.)
        if key == b'\xe0' or key == b'\x00':
            key += msvcrt.getch()
        
        return key
    
    def handle_navigation(self, key: bytes) -> bool:
        """
        Processa navegação do menu
        
        Args:
            key (bytes): Tecla pressionada
        
        Returns:
            bool: True se deve continuar, False para sair
        """
        if key == self.KEY_UP:
            self.current_selection = (self.current_selection - 1) % len(self.options)
            return True
        
        elif key == self.KEY_DOWN:
            self.current_selection = (self.current_selection + 1) % len(self.options)
            return True
        
        elif key == self.KEY_ENTER:
            return False  # Seleção feita
        
        elif key == self.KEY_ESC:
            self.current_selection = -1  # Cancelar
            return False
        
        return True
    
    def show_menu(self, title: str, options: List[Dict[str, Any]], subtitle: str = None) -> int:
        """
        Exibe menu e retorna a opção selecionada
        
        Args:
            title (str): Título do menu
            options (List[Dict]): Lista de opções do menu
            subtitle (str): Subtítulo opcional
        
        Returns:
            int: Índice da opção selecionada (-1 se cancelado)
        """
        self.title = title
        self.subtitle = subtitle
        self.options = options
        self.current_selection = 0
        
        while True:
            self.display_menu()
            key = self.get_key_input()
            
            if not self.handle_navigation(key):
                break
        
        return self.current_selection
    
    def show_confirmation(self, message: str, default_yes: bool = True) -> bool:
        """
        Exibe diálogo de confirmação
        
        Args:
            message (str): Mensagem de confirmação
            default_yes (bool): Se True, 'Sim' é a opção padrão
        
        Returns:
            bool: True se confirmado, False se cancelado
        """
        options = [
            {'text': 'Sim', 'value': True},
            {'text': 'Não', 'value': False}
        ]
        
        if not default_yes:
            options.reverse()
        
        selection = self.show_menu("Confirmação", options, message)
        
        if selection == -1:
            return False
        
        return options[selection]['value']
    
    def show_progress(self, title: str, current: int, total: int, description: str = ""):
        """
        Exibe barra de progresso
        
        Args:
            title (str): Título da operação
            current (int): Progresso atual
            total (int): Total de itens
            description (str): Descrição da operação atual
        """
        width, _ = self.get_terminal_size()
        bar_width = min(50, width - 20)
        
        percentage = (current / total) * 100 if total > 0 else 0
        filled_width = int((current / total) * bar_width) if total > 0 else 0
        
        bar = '█' * filled_width + '░' * (bar_width - filled_width)
        
        self.clear_screen()
        print(f"\n{self.colors['title']}{title}{Style.RESET_ALL}")
        print(f"\n{self.colors['border']}[{self.colors['selected']}{bar}{self.colors['border']}] {percentage:.1f}%{Style.RESET_ALL}")
        print(f"\n{self.colors['unselected']}{current}/{total} - {description}{Style.RESET_ALL}")
    
    def show_loading(self, message: str = "Carregando..."):
        """
        Exibe animação de carregamento
        
        Args:
            message (str): Mensagem de carregamento
        """
        import time
        import threading
        
        self.loading_active = True
        
        def animate():
            chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
            i = 0
            
            while self.loading_active:
                self.clear_screen()
                print(f"\n{self.colors['accent']}{chars[i]} {message}{Style.RESET_ALL}")
                i = (i + 1) % len(chars)
                time.sleep(0.1)
        
        thread = threading.Thread(target=animate)
        thread.daemon = True
        thread.start()
        
        return thread
    
    def stop_loading(self):
        """
        Para a animação de carregamento
        """
        self.loading_active = False
        time.sleep(0.2)  # Aguardar thread terminar


# Funções utilitárias para menus específicos
def criar_menu_principal() -> InteractiveMenu:
    """
    Cria o menu principal do BugBountyPy
    
    Returns:
        InteractiveMenu: Menu configurado
    """
    menu = InteractiveMenu()
    return menu


def criar_menu_fases() -> InteractiveMenu:
    """
    Cria o menu de seleção de fases
    
    Returns:
        InteractiveMenu: Menu configurado
    """
    menu = InteractiveMenu()
    return menu


def criar_menu_ferramentas() -> InteractiveMenu:
    """
    Cria o menu de seleção de ferramentas
    
    Returns:
        InteractiveMenu: Menu configurado
    """
    menu = InteractiveMenu()
    return menu