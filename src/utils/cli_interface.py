#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Interface CLI Estilizada
Interface de linha de comando com cores e formatação
"""

import os
import sys
import time
import threading
from typing import List, Dict, Any, Optional
from colorama import init, Fore, Back, Style

# Inicializar colorama para Windows
init(autoreset=True)


class CLIInterface:
    """
    Interface CLI estilizada para o BugBountyPy
    """
    
    def __init__(self):
        """
        Inicializa a interface CLI
        """
        self.width = self._get_terminal_width()
        self.spinner_active = False
        self.spinner_thread = None
        
        # Símbolos e ícones
        self.symbols = {
            'success': '✓',
            'error': '✗',
            'warning': '⚠',
            'info': 'ℹ',
            'arrow': '→',
            'bullet': '•',
            'star': '★',
            'gear': '⚙',
            'target': '🎯',
            'shield': '🛡',
            'bug': '🐛',
            'key': '🔑'
        }
        
        # Cores personalizadas
        self.colors = {
            'primary': Fore.CYAN,
            'secondary': Fore.MAGENTA,
            'success': Fore.GREEN,
            'error': Fore.RED,
            'warning': Fore.YELLOW,
            'info': Fore.BLUE,
            'muted': Fore.LIGHTBLACK_EX,
            'highlight': Fore.WHITE,
            'accent': Fore.LIGHTCYAN_EX
        }
    
    def _get_terminal_width(self) -> int:
        """
        Obtém a largura do terminal
        """
        try:
            return os.get_terminal_size().columns
        except OSError:
            return 80  # Largura padrão
    
    def clear_screen(self):
        """
        Limpa a tela do terminal
        """
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_banner(self):
        """
        Exibe o banner principal do BugBountyPy
        """
        banner = f"""
{self.colors['primary']}╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  {self.colors['highlight']}██████╗ ██╗   ██╗ ██████╗ ██████╗  ██████╗ ██╗   ██╗███╗   ██╗████████╗██╗   ██╗{self.colors['primary']}  ║
║  {self.colors['highlight']}██╔══██╗██║   ██║██╔════╝ ██╔══██╗██╔═══██╗██║   ██║████╗  ██║╚══██╔══╝╚██╗ ██╔╝{self.colors['primary']}  ║
║  {self.colors['highlight']}██████╔╝██║   ██║██║  ███╗██████╔╝██║   ██║██║   ██║██╔██╗ ██║   ██║    ╚████╔╝ {self.colors['primary']}  ║
║  {self.colors['highlight']}██╔══██╗██║   ██║██║   ██║██╔══██╗██║   ██║██║   ██║██║╚██╗██║   ██║     ╚██╔╝  {self.colors['primary']}  ║
║  {self.colors['highlight']}██████╔╝╚██████╔╝╚██████╔╝██████╔╝╚██████╔╝╚██████╔╝██║ ╚████║   ██║      ██║   {self.colors['primary']}  ║
║  {self.colors['highlight']}╚═════╝  ╚═════╝  ╚═════╝ ╚═════╝  ╚═════╝  ╚═════╝ ╚═╝  ╚═══╝   ╚═╝      ╚═╝   {self.colors['primary']}  ║
║                                                                              ║
║  {self.colors['secondary']}                    Sistema Automatizado de Bug Bounty                     {self.colors['primary']}  ║
║  {self.colors['accent']}                         Versão 1.0 - Python Edition                        {self.colors['primary']}  ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
        print(banner)
    
    def print_section_header(self, title: str, icon: str = None):
        """
        Exibe cabeçalho de seção
        
        Args:
            title (str): Título da seção
            icon (str): Ícone da seção
        """
        icon_str = f"{icon} " if icon else ""
        border = "═" * (self.width - 4)
        
        print(f"\n{self.colors['primary']}╔{border}╗")
        print(f"║ {icon_str}{self.colors['highlight']}{title.upper():<{self.width-6}}{self.colors['primary']} ║")
        print(f"╚{border}╝{Style.RESET_ALL}")
    
    def print_subsection(self, title: str, icon: str = None):
        """
        Exibe cabeçalho de subseção
        
        Args:
            title (str): Título da subseção
            icon (str): Ícone da subseção
        """
        icon_str = f"{icon} " if icon else ""
        print(f"\n{self.colors['secondary']}┌─ {icon_str}{title} {'─' * (self.width - len(title) - 8)}┐{Style.RESET_ALL}")
    
    def print_success(self, message: str, details: str = None):
        """
        Exibe mensagem de sucesso
        
        Args:
            message (str): Mensagem principal
            details (str): Detalhes adicionais
        """
        print(f"{self.colors['success']}{self.symbols['success']} {message}{Style.RESET_ALL}")
        if details:
            print(f"  {self.colors['muted']}{details}{Style.RESET_ALL}")
    
    def print_error(self, message: str, details: str = None):
        """
        Exibe mensagem de erro
        
        Args:
            message (str): Mensagem principal
            details (str): Detalhes adicionais
        """
        print(f"{self.colors['error']}{self.symbols['error']} {message}{Style.RESET_ALL}")
        if details:
            print(f"  {self.colors['muted']}{details}{Style.RESET_ALL}")
    
    def print_warning(self, message: str, details: str = None):
        """
        Exibe mensagem de aviso
        
        Args:
            message (str): Mensagem principal
            details (str): Detalhes adicionais
        """
        print(f"{self.colors['warning']}{self.symbols['warning']} {message}{Style.RESET_ALL}")
        if details:
            print(f"  {self.colors['muted']}{details}{Style.RESET_ALL}")
    
    def print_info(self, message: str, details: str = None):
        """
        Exibe mensagem informativa
        
        Args:
            message (str): Mensagem principal
            details (str): Detalhes adicionais
        """
        print(f"{self.colors['info']}{self.symbols['info']} {message}{Style.RESET_ALL}")
        if details:
            print(f"  {self.colors['muted']}{details}{Style.RESET_ALL}")
    
    def print_tool_execution(self, tool_name: str, command: str, status: str = "running"):
        """
        Exibe informações de execução de ferramenta
        
        Args:
            tool_name (str): Nome da ferramenta
            command (str): Comando sendo executado
            status (str): Status da execução
        """
        status_colors = {
            'running': self.colors['info'],
            'completed': self.colors['success'],
            'failed': self.colors['error'],
            'timeout': self.colors['warning']
        }
        
        status_symbols = {
            'running': self.symbols['gear'],
            'completed': self.symbols['success'],
            'failed': self.symbols['error'],
            'timeout': self.symbols['warning']
        }
        
        color = status_colors.get(status, self.colors['info'])
        symbol = status_symbols.get(status, self.symbols['gear'])
        
        print(f"{color}{symbol} {self.colors['highlight']}{tool_name}{color} - {status.upper()}{Style.RESET_ALL}")
        print(f"  {self.colors['muted']}Comando: {command[:80]}{'...' if len(command) > 80 else ''}{Style.RESET_ALL}")
    
    def print_results_summary(self, results: Dict[str, Any]):
        """
        Exibe resumo dos resultados
        
        Args:
            results (Dict[str, Any]): Resultados para exibir
        """
        print(f"\n{self.colors['accent']}┌─ RESUMO DOS RESULTADOS {'─' * (self.width - 25)}┐{Style.RESET_ALL}")
        
        # Contadores principais
        counters = [
            ('Subdomínios', results.get('total_subdomains', 0), self.symbols['target']),
            ('Portas Abertas', results.get('total_ports', 0), self.symbols['key']),
            ('Vulnerabilidades', results.get('total_vulnerabilities', 0), self.symbols['bug']),
            ('Diretórios', results.get('total_directories', 0), self.symbols['arrow']),
            ('Arquivos', results.get('total_files', 0), self.symbols['bullet'])
        ]
        
        for name, count, symbol in counters:
            if count > 0:
                color = self.colors['success'] if count > 0 else self.colors['muted']
                print(f"{color}{symbol} {name}: {self.colors['highlight']}{count}{Style.RESET_ALL}")
        
        print(f"{self.colors['accent']}└{'─' * (self.width - 2)}┘{Style.RESET_ALL}")
    
    def print_tool_list(self, tools: List[Dict[str, Any]], category: str = None):
        """
        Exibe lista de ferramentas
        
        Args:
            tools (List[Dict[str, Any]]): Lista de ferramentas
            category (str): Categoria das ferramentas
        """
        if category:
            self.print_subsection(f"Ferramentas - {category}", self.symbols['gear'])
        
        for i, tool in enumerate(tools, 1):
            name = tool.get('name', 'Desconhecida')
            description = tool.get('description', 'Sem descrição')
            installed = tool.get('installed', False)
            
            status_color = self.colors['success'] if installed else self.colors['warning']
            status_symbol = self.symbols['success'] if installed else self.symbols['warning']
            
            print(f"{self.colors['primary']}{i:2d}. {self.colors['highlight']}{name:<20} {status_color}{status_symbol}{Style.RESET_ALL}")
            print(f"    {self.colors['muted']}{description}{Style.RESET_ALL}")
    
    def print_progress_bar(self, current: int, total: int, prefix: str = "", suffix: str = ""):
        """
        Exibe barra de progresso
        
        Args:
            current (int): Valor atual
            total (int): Valor total
            prefix (str): Prefixo da barra
            suffix (str): Sufixo da barra
        """
        if total == 0:
            return
        
        bar_length = 40
        progress = current / total
        filled_length = int(bar_length * progress)
        
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        percent = progress * 100
        
        print(f"\r{prefix} {self.colors['primary']}[{self.colors['accent']}{bar}{self.colors['primary']}] {percent:6.1f}% {suffix}{Style.RESET_ALL}", end='', flush=True)
        
        if current == total:
            print()  # Nova linha quando completo
    
    def start_spinner(self, message: str = "Processando..."):
        """
        Inicia um spinner de carregamento
        
        Args:
            message (str): Mensagem a exibir
        """
        if self.spinner_active:
            return
        
        self.spinner_active = True
        self.spinner_thread = threading.Thread(target=self._spinner_animation, args=(message,))
        self.spinner_thread.daemon = True
        self.spinner_thread.start()
    
    def stop_spinner(self):
        """
        Para o spinner de carregamento
        """
        self.spinner_active = False
        if self.spinner_thread:
            self.spinner_thread.join(timeout=1)
        print("\r" + " " * 80 + "\r", end='', flush=True)  # Limpar linha
    
    def _spinner_animation(self, message: str):
        """
        Animação do spinner
        
        Args:
            message (str): Mensagem a exibir
        """
        spinner_chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        i = 0
        
        while self.spinner_active:
            char = spinner_chars[i % len(spinner_chars)]
            print(f"\r{self.colors['primary']}{char} {message}{Style.RESET_ALL}", end='', flush=True)
            time.sleep(0.1)
            i += 1
    
    def print_table(self, headers: List[str], rows: List[List[str]], title: str = None):
        """
        Exibe uma tabela formatada
        
        Args:
            headers (List[str]): Cabeçalhos da tabela
            rows (List[List[str]]): Linhas da tabela
            title (str): Título da tabela
        """
        if not headers or not rows:
            return
        
        # Calcular larguras das colunas
        col_widths = [len(header) for header in headers]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Ajustar para largura do terminal
        total_width = sum(col_widths) + len(headers) * 3 + 1
        if total_width > self.width:
            # Reduzir larguras proporcionalmente
            reduction = (total_width - self.width) / len(col_widths)
            col_widths = [max(10, int(w - reduction)) for w in col_widths]
        
        # Título da tabela
        if title:
            print(f"\n{self.colors['secondary']}{title}{Style.RESET_ALL}")
        
        # Linha superior
        top_line = "┌" + "┬".join("─" * (w + 2) for w in col_widths) + "┐"
        print(f"{self.colors['primary']}{top_line}{Style.RESET_ALL}")
        
        # Cabeçalhos
        header_row = "│"
        for i, header in enumerate(headers):
            header_row += f" {self.colors['highlight']}{header:<{col_widths[i]}}{self.colors['primary']} │"
        print(f"{header_row}{Style.RESET_ALL}")
        
        # Linha separadora
        sep_line = "├" + "┼".join("─" * (w + 2) for w in col_widths) + "┤"
        print(f"{self.colors['primary']}{sep_line}{Style.RESET_ALL}")
        
        # Linhas de dados
        for row in rows:
            data_row = "│"
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    cell_str = str(cell)[:col_widths[i]]  # Truncar se necessário
                    data_row += f" {cell_str:<{col_widths[i]}} │"
            print(f"{self.colors['primary']}{data_row}{Style.RESET_ALL}")
        
        # Linha inferior
        bottom_line = "└" + "┴".join("─" * (w + 2) for w in col_widths) + "┘"
        print(f"{self.colors['primary']}{bottom_line}{Style.RESET_ALL}")
    
    def prompt_user(self, message: str, options: List[str] = None, default: str = None) -> str:
        """
        Solicita entrada do usuário
        
        Args:
            message (str): Mensagem do prompt
            options (List[str]): Opções válidas
            default (str): Valor padrão
        
        Returns:
            str: Resposta do usuário
        """
        prompt = f"{self.colors['accent']}{self.symbols['arrow']} {message}"
        
        if options:
            options_str = "/".join(options)
            prompt += f" ({options_str})"
        
        if default:
            prompt += f" [padrão: {default}]"
        
        prompt += f": {self.colors['highlight']}"
        
        try:
            response = input(prompt).strip()
            print(Style.RESET_ALL, end='')  # Reset da cor
            
            if not response and default:
                return default
            
            if options and response.lower() not in [opt.lower() for opt in options]:
                self.print_error(f"Opção inválida. Escolha entre: {', '.join(options)}")
                return self.prompt_user(message, options, default)
            
            return response
            
        except KeyboardInterrupt:
            print(f"\n{self.colors['warning']}Operação cancelada pelo usuário.{Style.RESET_ALL}")
            sys.exit(0)
        except EOFError:
            print(f"\n{self.colors['error']}Entrada inesperada.{Style.RESET_ALL}")
            sys.exit(1)
    
    def confirm(self, message: str, default: bool = False) -> bool:
        """
        Solicita confirmação do usuário
        
        Args:
            message (str): Mensagem de confirmação
            default (bool): Valor padrão
        
        Returns:
            bool: True se confirmado, False caso contrário
        """
        options = ["s", "n"] if default else ["n", "s"]
        default_str = "s" if default else "n"
        
        response = self.prompt_user(f"{message} (s/n)", options, default_str)
        return response.lower() in ['s', 'sim', 'y', 'yes']
    
    def print_separator(self, char: str = "─", color: str = None):
        """
        Exibe uma linha separadora
        
        Args:
            char (str): Caractere da linha
            color (str): Cor da linha
        """
        line_color = color or self.colors['muted']
        print(f"{line_color}{char * self.width}{Style.RESET_ALL}")
    
    def print_footer(self):
        """
        Exibe rodapé do sistema
        """
        print(f"\n{self.colors['muted']}{'─' * self.width}")
        print(f"BugBountyPy v1.0 | Sistema Automatizado de Bug Bounty | Python Edition")
        print(f"Desenvolvido para automação de testes de segurança{Style.RESET_ALL}")


# Instância global da interface
_cli_instance = None


def get_cli() -> CLIInterface:
    """
    Obtém a instância global da interface CLI
    
    Returns:
        CLIInterface: Instância da interface
    """
    global _cli_instance
    
    if _cli_instance is None:
        _cli_instance = CLIInterface()
    
    return _cli_instance


def init_cli() -> CLIInterface:
    """
    Inicializa a interface CLI
    
    Returns:
        CLIInterface: Instância da interface
    """
    global _cli_instance
    
    _cli_instance = CLIInterface()
    return _cli_instance