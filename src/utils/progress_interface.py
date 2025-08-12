#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Interface de Progresso em Tempo Real
Sistema avançado de exibição de progresso para operações do BugBountyPy
"""

import os
import sys
import time
import threading
import msvcrt
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from colorama import Fore, Style, init

# Inicializar colorama
init(autoreset=True)


class ProgressInterface:
    """
    Interface avançada de progresso em tempo real
    """
    
    def __init__(self):
        """
        Inicializa a interface de progresso
        """
        self.terminal_width = self._get_terminal_width()
        self.is_running = False
        self.current_operation = None
        self.progress_thread = None
        self.start_time = None
        self.estimated_time = None
        
        # Configurações de exibição
        self.update_interval = 0.1  # Atualizar a cada 100ms
        self.animation_chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        self.animation_index = 0
        
        # Estatísticas
        self.operations_completed = 0
        self.operations_failed = 0
        self.bytes_processed = 0
        
    def _get_terminal_width(self) -> int:
        """
        Obtém a largura do terminal
        
        Returns:
            int: Largura do terminal
        """
        try:
            return os.get_terminal_size().columns
        except:
            return 80  # Fallback padrão
    
    def _clear_line(self):
        """
        Limpa a linha atual do terminal
        """
        print('\r' + ' ' * self.terminal_width + '\r', end='', flush=True)
    
    def _format_time(self, seconds: float) -> str:
        """
        Formata tempo em formato legível
        
        Args:
            seconds (float): Tempo em segundos
        
        Returns:
            str: Tempo formatado
        """
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
    
    def _format_bytes(self, bytes_count: int) -> str:
        """
        Formata bytes em formato legível
        
        Args:
            bytes_count (int): Número de bytes
        
        Returns:
            str: Bytes formatados
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_count < 1024.0:
                return f"{bytes_count:.1f} {unit}"
            bytes_count /= 1024.0
        return f"{bytes_count:.1f} TB"
    
    def _get_progress_bar(self, progress: float, width: int = 30) -> str:
        """
        Cria uma barra de progresso visual
        
        Args:
            progress (float): Progresso (0.0 a 1.0)
            width (int): Largura da barra
        
        Returns:
            str: Barra de progresso formatada
        """
        filled = int(width * progress)
        bar = '█' * filled + '░' * (width - filled)
        percentage = progress * 100
        return f"{Fore.CYAN}[{bar}] {percentage:5.1f}%{Style.RESET_ALL}"
    
    def show_simple_progress(self, message: str, progress: float, details: str = ""):
        """
        Exibe progresso simples em uma linha
        
        Args:
            message (str): Mensagem principal
            progress (float): Progresso (0.0 a 1.0)
            details (str): Detalhes adicionais
        """
        self._clear_line()
        
        # Animação de spinner
        spinner = self.animation_chars[self.animation_index % len(self.animation_chars)]
        self.animation_index += 1
        
        # Barra de progresso
        progress_bar = self._get_progress_bar(progress, 20)
        
        # Tempo decorrido
        elapsed = ""
        if self.start_time:
            elapsed_seconds = (datetime.now() - self.start_time).total_seconds()
            elapsed = f" | {self._format_time(elapsed_seconds)}"
        
        # Montar linha de progresso
        line = f"{Fore.YELLOW}{spinner}{Style.RESET_ALL} {message} {progress_bar}{elapsed}"
        
        if details:
            line += f" | {Fore.WHITE}{details}{Style.RESET_ALL}"
        
        # Truncar se necessário
        if len(line) > self.terminal_width - 5:
            line = line[:self.terminal_width - 8] + "..."
        
        print(line, end='\r', flush=True)
    
    def show_detailed_progress(self, operation_info: Dict[str, Any]):
        """
        Exibe progresso detalhado com múltiplas linhas
        
        Args:
            operation_info (Dict): Informações da operação
        """
        # Limpar área de exibição
        print('\033[2J\033[H', end='')  # Limpar tela e mover cursor para o topo
        
        # Cabeçalho
        print(f"{Fore.CYAN}{'='*self.terminal_width}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}BugBountyPy - Progresso da Operação{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*self.terminal_width}{Style.RESET_ALL}")
        print()
        
        # Informações principais
        operation_name = operation_info.get('name', 'Operação Desconhecida')
        target = operation_info.get('target', 'N/A')
        current_phase = operation_info.get('current_phase', 'N/A')
        current_tool = operation_info.get('current_tool', 'N/A')
        
        print(f"{Fore.WHITE}Operação: {Fore.YELLOW}{operation_name}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Alvo: {Fore.GREEN}{target}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Fase Atual: {Fore.CYAN}{current_phase}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Ferramenta: {Fore.MAGENTA}{current_tool}{Style.RESET_ALL}")
        print()
        
        # Progresso geral
        overall_progress = operation_info.get('overall_progress', 0.0)
        phase_progress = operation_info.get('phase_progress', 0.0)
        
        print(f"{Fore.WHITE}Progresso Geral:{Style.RESET_ALL}")
        print(f"  {self._get_progress_bar(overall_progress, 50)}")
        print()
        
        print(f"{Fore.WHITE}Progresso da Fase:{Style.RESET_ALL}")
        print(f"  {self._get_progress_bar(phase_progress, 50)}")
        print()
        
        # Estatísticas de tempo
        if self.start_time:
            elapsed_seconds = (datetime.now() - self.start_time).total_seconds()
            elapsed_str = self._format_time(elapsed_seconds)
            
            # Estimar tempo restante
            if overall_progress > 0:
                estimated_total = elapsed_seconds / overall_progress
                remaining = estimated_total - elapsed_seconds
                remaining_str = self._format_time(remaining) if remaining > 0 else "Finalizando..."
            else:
                remaining_str = "Calculando..."
            
            print(f"{Fore.WHITE}Tempo Decorrido: {Fore.YELLOW}{elapsed_str}{Style.RESET_ALL}")
            print(f"{Fore.WHITE}Tempo Estimado Restante: {Fore.YELLOW}{remaining_str}{Style.RESET_ALL}")
            print()
        
        # Estatísticas da operação
        stats = operation_info.get('statistics', {})
        if stats:
            print(f"{Fore.WHITE}Estatísticas:{Style.RESET_ALL}")
            
            tools_executed = stats.get('tools_executed', 0)
            vulnerabilities_found = stats.get('vulnerabilities_found', 0)
            errors_encountered = stats.get('errors_encountered', 0)
            
            print(f"  {Fore.CYAN}Ferramentas Executadas: {Fore.WHITE}{tools_executed}{Style.RESET_ALL}")
            print(f"  {Fore.GREEN}Vulnerabilidades Encontradas: {Fore.WHITE}{vulnerabilities_found}{Style.RESET_ALL}")
            print(f"  {Fore.RED}Erros Encontrados: {Fore.WHITE}{errors_encountered}{Style.RESET_ALL}")
            print()
        
        # Log de atividades recentes
        recent_activities = operation_info.get('recent_activities', [])
        if recent_activities:
            print(f"{Fore.WHITE}Atividades Recentes:{Style.RESET_ALL}")
            for activity in recent_activities[-5:]:  # Mostrar últimas 5
                timestamp = activity.get('timestamp', '')
                message = activity.get('message', '')
                level = activity.get('level', 'INFO')
                
                level_color = {
                    'INFO': Fore.WHITE,
                    'SUCCESS': Fore.GREEN,
                    'WARNING': Fore.YELLOW,
                    'ERROR': Fore.RED
                }.get(level, Fore.WHITE)
                
                print(f"  {Fore.CYAN}[{timestamp}]{Style.RESET_ALL} {level_color}{message}{Style.RESET_ALL}")
            print()
        
        # Instruções de controle
        print(f"{Fore.YELLOW}Pressione 'q' para cancelar a operação{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*self.terminal_width}{Style.RESET_ALL}")
    
    def start_progress_monitoring(self, operation_info: Dict[str, Any], 
                                update_callback: Optional[Callable] = None):
        """
        Inicia monitoramento de progresso em thread separada
        
        Args:
            operation_info (Dict): Informações da operação
            update_callback (Callable): Função para atualizar informações
        """
        self.is_running = True
        self.start_time = datetime.now()
        self.current_operation = operation_info
        
        def progress_loop():
            while self.is_running:
                try:
                    # Atualizar informações se callback fornecido
                    if update_callback:
                        updated_info = update_callback()
                        if updated_info:
                            self.current_operation.update(updated_info)
                    
                    # Exibir progresso
                    self.show_detailed_progress(self.current_operation)
                    
                    # Verificar input do usuário
                    if msvcrt.kbhit():
                        key = msvcrt.getch().decode('utf-8', errors='ignore').lower()
                        if key == 'q':
                            self.is_running = False
                            return
                    
                    time.sleep(self.update_interval)
                
                except Exception as e:
                    print(f"\nErro no monitoramento de progresso: {e}")
                    break
        
        self.progress_thread = threading.Thread(target=progress_loop, daemon=True)
        self.progress_thread.start()
    
    def stop_progress_monitoring(self):
        """
        Para o monitoramento de progresso
        """
        self.is_running = False
        if self.progress_thread and self.progress_thread.is_alive():
            self.progress_thread.join(timeout=1.0)
    
    def show_completion_summary(self, operation_info: Dict[str, Any]):
        """
        Exibe resumo de conclusão da operação
        
        Args:
            operation_info (Dict): Informações finais da operação
        """
        # Parar monitoramento
        self.stop_progress_monitoring()
        
        # Limpar tela
        print('\033[2J\033[H', end='')
        
        # Cabeçalho de conclusão
        print(f"{Fore.GREEN}{'='*self.terminal_width}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}OPERAÇÃO CONCLUÍDA{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*self.terminal_width}{Style.RESET_ALL}")
        print()
        
        # Informações da operação
        operation_name = operation_info.get('name', 'Operação')
        target = operation_info.get('target', 'N/A')
        success = operation_info.get('success', True)
        
        status_color = Fore.GREEN if success else Fore.RED
        status_text = "SUCESSO" if success else "FALHA"
        
        print(f"{Fore.WHITE}Operação: {Fore.YELLOW}{operation_name}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Alvo: {Fore.CYAN}{target}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Status: {status_color}{status_text}{Style.RESET_ALL}")
        print()
        
        # Estatísticas finais
        if self.start_time:
            total_time = (datetime.now() - self.start_time).total_seconds()
            print(f"{Fore.WHITE}Tempo Total: {Fore.YELLOW}{self._format_time(total_time)}{Style.RESET_ALL}")
        
        stats = operation_info.get('final_statistics', {})
        if stats:
            print(f"{Fore.WHITE}Estatísticas Finais:{Style.RESET_ALL}")
            
            for key, value in stats.items():
                formatted_key = key.replace('_', ' ').title()
                print(f"  {Fore.CYAN}{formatted_key}: {Fore.WHITE}{value}{Style.RESET_ALL}")
        
        print()
        
        # Resultados importantes
        results = operation_info.get('results', {})
        if results:
            vulnerabilities = results.get('vulnerabilities', [])
            if vulnerabilities:
                print(f"{Fore.RED}Vulnerabilidades Encontradas: {len(vulnerabilities)}{Style.RESET_ALL}")
                for i, vuln in enumerate(vulnerabilities[:5], 1):  # Mostrar primeiras 5
                    print(f"  {i}. {vuln}")
                
                if len(vulnerabilities) > 5:
                    print(f"  ... e mais {len(vulnerabilities) - 5} vulnerabilidades")
                print()
        
        # Arquivos gerados
        output_files = operation_info.get('output_files', [])
        if output_files:
            print(f"{Fore.WHITE}Arquivos Gerados:{Style.RESET_ALL}")
            for file_path in output_files:
                print(f"  {Fore.CYAN}{file_path}{Style.RESET_ALL}")
            print()
        
        print(f"{Fore.GREEN}{'='*self.terminal_width}{Style.RESET_ALL}")
    
    def show_error_details(self, error_info: Dict[str, Any]):
        """
        Exibe detalhes de erro de forma organizada
        
        Args:
            error_info (Dict): Informações do erro
        """
        print(f"\n{Fore.RED}{'='*self.terminal_width}{Style.RESET_ALL}")
        print(f"{Fore.RED}ERRO DETECTADO{Style.RESET_ALL}")
        print(f"{Fore.RED}{'='*self.terminal_width}{Style.RESET_ALL}")
        
        error_type = error_info.get('type', 'Erro Desconhecido')
        error_message = error_info.get('message', 'Nenhuma mensagem disponível')
        error_context = error_info.get('context', {})
        
        print(f"{Fore.WHITE}Tipo: {Fore.RED}{error_type}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Mensagem: {Fore.YELLOW}{error_message}{Style.RESET_ALL}")
        
        if error_context:
            print(f"{Fore.WHITE}Contexto:{Style.RESET_ALL}")
            for key, value in error_context.items():
                print(f"  {Fore.CYAN}{key}: {Fore.WHITE}{value}{Style.RESET_ALL}")
        
        # Sugestões de solução
        suggestions = error_info.get('suggestions', [])
        if suggestions:
            print(f"\n{Fore.WHITE}Sugestões:{Style.RESET_ALL}")
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        
        print(f"\n{Fore.RED}{'='*self.terminal_width}{Style.RESET_ALL}")
    
    def create_progress_context(self, operation_name: str, target: str = ""):
        """
        Cria contexto de progresso para uso com 'with'
        
        Args:
            operation_name (str): Nome da operação
            target (str): Alvo da operação
        
        Returns:
            ProgressContext: Contexto de progresso
        """
        return ProgressContext(self, operation_name, target)


class ProgressContext:
    """
    Contexto para uso com 'with' statement
    """
    
    def __init__(self, progress_interface: ProgressInterface, 
                 operation_name: str, target: str = ""):
        self.progress_interface = progress_interface
        self.operation_info = {
            'name': operation_name,
            'target': target,
            'current_phase': 'Iniciando...',
            'current_tool': '',
            'overall_progress': 0.0,
            'phase_progress': 0.0,
            'statistics': {
                'tools_executed': 0,
                'vulnerabilities_found': 0,
                'errors_encountered': 0
            },
            'recent_activities': [],
            'success': True
        }
    
    def __enter__(self):
        self.progress_interface.start_progress_monitoring(self.operation_info)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.operation_info['success'] = False
        
        self.progress_interface.show_completion_summary(self.operation_info)
        return False
    
    def update_progress(self, overall: float = None, phase: float = None, 
                       current_phase: str = None, current_tool: str = None):
        """
        Atualiza informações de progresso
        
        Args:
            overall (float): Progresso geral (0.0 a 1.0)
            phase (float): Progresso da fase (0.0 a 1.0)
            current_phase (str): Fase atual
            current_tool (str): Ferramenta atual
        """
        if overall is not None:
            self.operation_info['overall_progress'] = overall
        if phase is not None:
            self.operation_info['phase_progress'] = phase
        if current_phase is not None:
            self.operation_info['current_phase'] = current_phase
        if current_tool is not None:
            self.operation_info['current_tool'] = current_tool
    
    def add_activity(self, message: str, level: str = 'INFO'):
        """
        Adiciona atividade ao log
        
        Args:
            message (str): Mensagem da atividade
            level (str): Nível da atividade (INFO, SUCCESS, WARNING, ERROR)
        """
        timestamp = datetime.now().strftime('%H:%M:%S')
        activity = {
            'timestamp': timestamp,
            'message': message,
            'level': level
        }
        
        self.operation_info['recent_activities'].append(activity)
        
        # Manter apenas as últimas 10 atividades
        if len(self.operation_info['recent_activities']) > 10:
            self.operation_info['recent_activities'] = self.operation_info['recent_activities'][-10:]
    
    def update_statistics(self, **kwargs):
        """
        Atualiza estatísticas da operação
        
        Args:
            **kwargs: Estatísticas para atualizar
        """
        self.operation_info['statistics'].update(kwargs)
    
    def set_results(self, results: Dict[str, Any]):
        """
        Define resultados finais da operação
        
        Args:
            results (Dict): Resultados da operação
        """
        self.operation_info['results'] = results
    
    def set_output_files(self, files: List[str]):
        """
        Define arquivos de saída gerados
        
        Args:
            files (List[str]): Lista de arquivos gerados
        """
        self.operation_info['output_files']