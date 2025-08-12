#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Sistema de Logs Estruturado
Gerencia logs detalhados de todas as operações do sistema
"""

import os
import json
import logging
import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from logging.handlers import RotatingFileHandler


class BugBountyLogger:
    """
    Sistema de logs estruturado para o BugBountyPy
    """
    
    def __init__(self, logs_dir: str = "logs", max_size_mb: int = 10, backup_count: int = 5):
        """
        Inicializa o sistema de logs
        
        Args:
            logs_dir (str): Diretório para armazenar logs
            max_size_mb (int): Tamanho máximo do arquivo de log em MB
            backup_count (int): Número de backups a manter
        """
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(exist_ok=True)
        
        # Configurar diferentes tipos de logs
        self.loggers = {}
        self._setup_loggers(max_size_mb, backup_count)
        
        # Metadados da sessão atual
        self.session_id = self._generate_session_id()
        self.session_start = datetime.datetime.now()
        
        # Arquivo de metadados da sessão
        self.session_file = self.logs_dir / f"session_{self.session_id}.json"
        self._init_session_metadata()
    
    def _generate_session_id(self) -> str:
        """
        Gera um ID único para a sessão atual
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"bugbounty_{timestamp}"
    
    def _setup_loggers(self, max_size_mb: int, backup_count: int):
        """
        Configura diferentes loggers para diferentes tipos de eventos
        """
        # Configuração base
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Logger principal do sistema
        self._create_logger(
            'system', 
            self.logs_dir / 'system.log',
            formatter, max_size_mb, backup_count
        )
        
        # Logger para execução de ferramentas
        self._create_logger(
            'tools', 
            self.logs_dir / 'tools.log',
            formatter, max_size_mb, backup_count
        )
        
        # Logger para erros
        self._create_logger(
            'errors', 
            self.logs_dir / 'errors.log',
            formatter, max_size_mb, backup_count,
            level=logging.ERROR
        )
        
        # Logger para resultados
        self._create_logger(
            'results', 
            self.logs_dir / 'results.log',
            formatter, max_size_mb, backup_count
        )
        
        # Logger para debug
        self._create_logger(
            'debug', 
            self.logs_dir / 'debug.log',
            formatter, max_size_mb, backup_count,
            level=logging.DEBUG
        )
    
    def _create_logger(self, name: str, log_file: Path, formatter: logging.Formatter,
                      max_size_mb: int, backup_count: int, level: int = logging.INFO):
        """
        Cria um logger específico
        """
        logger = logging.getLogger(f"bugbountypy.{name}")
        logger.setLevel(level)
        
        # Remover handlers existentes
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # Handler para arquivo com rotação
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_size_mb * 1024 * 1024,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(level)
        logger.addHandler(file_handler)
        
        # Handler para console (apenas para system e errors)
        if name in ['system', 'errors']:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            console_handler.setLevel(level)
            logger.addHandler(console_handler)
        
        # Evitar propagação para o logger raiz
        logger.propagate = False
        
        self.loggers[name] = logger
    
    def _init_session_metadata(self):
        """
        Inicializa metadados da sessão
        """
        metadata = {
            "session_id": self.session_id,
            "start_time": self.session_start.isoformat(),
            "end_time": None,
            "target": None,
            "scan_phases": [],
            "tools_executed": [],
            "total_vulnerabilities": 0,
            "total_subdomains": 0,
            "total_ports": 0,
            "errors_count": 0,
            "status": "running"
        }
        
        with open(self.session_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    def log_system(self, message: str, level: str = "info", **kwargs):
        """
        Log de eventos do sistema
        
        Args:
            message (str): Mensagem do log
            level (str): Nível do log (debug, info, warning, error, critical)
            **kwargs: Dados adicionais para incluir no log
        """
        logger = self.loggers.get('system')
        if not logger:
            return
        
        # Adicionar contexto extra se fornecido
        extra_info = ""
        if kwargs:
            extra_info = f" | Dados: {json.dumps(kwargs, ensure_ascii=False)}"
        
        full_message = f"[{self.session_id}] {message}{extra_info}"
        
        level_map = {
            'debug': logger.debug,
            'info': logger.info,
            'warning': logger.warning,
            'error': logger.error,
            'critical': logger.critical
        }
        
        log_func = level_map.get(level.lower(), logger.info)
        log_func(full_message)
    
    def get(self, key: str, default=None):
        """
        Método get para compatibilidade com código que trata o logger como dict
        
        Args:
            key (str): Chave a ser buscada
            default: Valor padrão se a chave não for encontrada
        
        Returns:
            Any: Valor associado à chave ou valor padrão
        """
        # Mapear algumas chaves comuns que podem ser solicitadas
        if key == 'session_id':
            return self.session_id
        elif key == 'logs_dir':
            return str(self.logs_dir)
        elif key == 'session_start':
            return self.session_start
        else:
            return default
    
    def log_tool_execution(self, tool_name: str, command: str, target: str, 
                          status: str, duration: float = 0, **kwargs):
        """
        Log de execução de ferramentas
        
        Args:
            tool_name (str): Nome da ferramenta
            command (str): Comando executado
            target (str): Alvo do scan
            status (str): Status da execução (started, completed, failed)
            duration (float): Duração em segundos
            **kwargs: Dados adicionais
        """
        logger = self.loggers.get('tools')
        if not logger:
            return
        
        log_data = {
            "session_id": self.session_id,
            "tool": tool_name,
            "command": command,
            "target": target,
            "status": status,
            "duration": duration,
            "timestamp": datetime.datetime.now().isoformat(),
            **kwargs
        }
        
        message = f"Tool: {tool_name} | Status: {status} | Target: {target} | Duration: {duration:.2f}s"
        logger.info(f"{message} | Data: {json.dumps(log_data, ensure_ascii=False)}")
        
        # Atualizar metadados da sessão
        self._update_session_metadata('tool_executed', log_data)
    
    def log_results(self, tool_name: str, results: Dict[str, Any], target: str):
        """
        Log de resultados de ferramentas
        
        Args:
            tool_name (str): Nome da ferramenta
            results (Dict[str, Any]): Resultados processados
            target (str): Alvo do scan
        """
        logger = self.loggers.get('results')
        if not logger:
            return
        
        log_data = {
            "session_id": self.session_id,
            "tool": tool_name,
            "target": target,
            "timestamp": datetime.datetime.now().isoformat(),
            "results": results
        }
        
        # Resumo dos resultados
        summary = self._generate_results_summary(results)
        message = f"Results: {tool_name} | Target: {target} | {summary}"
        
        logger.info(f"{message} | Data: {json.dumps(log_data, ensure_ascii=False)}")
        
        # Atualizar metadados da sessão
        self._update_session_metadata('results', log_data)
    
    def log_error(self, error_type: str, message: str, tool_name: str = None, 
                 target: str = None, exception: Exception = None, **kwargs):
        """
        Log de erros
        
        Args:
            error_type (str): Tipo do erro
            message (str): Mensagem do erro
            tool_name (str): Nome da ferramenta (se aplicável)
            target (str): Alvo (se aplicável)
            exception (Exception): Exceção capturada (se aplicável)
            **kwargs: Dados adicionais
        """
        logger = self.loggers.get('errors')
        if not logger:
            return
        
        error_data = {
            "session_id": self.session_id,
            "error_type": error_type,
            "message": message,
            "tool": tool_name,
            "target": target,
            "timestamp": datetime.datetime.now().isoformat(),
            **kwargs
        }
        
        if exception:
            error_data["exception"] = str(exception)
            error_data["exception_type"] = type(exception).__name__
        
        full_message = f"Error: {error_type} | {message}"
        if tool_name:
            full_message += f" | Tool: {tool_name}"
        if target:
            full_message += f" | Target: {target}"
        
        logger.error(f"{full_message} | Data: {json.dumps(error_data, ensure_ascii=False)}")
        
        # Atualizar contador de erros
        self._update_session_metadata('error', error_data)
    
    def log_debug(self, message: str, component: str = None, **kwargs):
        """
        Log de debug
        
        Args:
            message (str): Mensagem de debug
            component (str): Componente que gerou o debug
            **kwargs: Dados adicionais
        """
        logger = self.loggers.get('debug')
        if not logger:
            return
        
        debug_data = {
            "session_id": self.session_id,
            "component": component,
            "timestamp": datetime.datetime.now().isoformat(),
            **kwargs
        }
        
        full_message = f"Debug: {message}"
        if component:
            full_message += f" | Component: {component}"
        
        logger.debug(f"{full_message} | Data: {json.dumps(debug_data, ensure_ascii=False)}")
    
    def _generate_results_summary(self, results: Dict[str, Any]) -> str:
        """
        Gera um resumo dos resultados
        """
        summary_parts = []
        
        # Contadores comuns
        counters = {
            'subdomains': ['total_subdomains', 'subdomains'],
            'ports': ['total_ports', 'ports'],
            'vulnerabilities': ['total_vulnerabilities', 'vulnerabilities'],
            'directories': ['total_directories', 'directories'],
            'files': ['total_files', 'files'],
            'hosts': ['total_hosts', 'hosts']
        }
        
        for name, keys in counters.items():
            for key in keys:
                if key in results:
                    value = results[key]
                    if isinstance(value, (list, tuple)):
                        count = len(value)
                    else:
                        count = value
                    
                    if count > 0:
                        summary_parts.append(f"{count} {name}")
                    break
        
        return ", ".join(summary_parts) if summary_parts else "No results"
    
    def _update_session_metadata(self, event_type: str, data: Dict[str, Any]):
        """
        Atualiza metadados da sessão
        """
        try:
            # Ler metadados atuais
            with open(self.session_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            # Atualizar baseado no tipo de evento
            if event_type == 'tool_executed':
                metadata['tools_executed'].append({
                    'tool': data.get('tool'),
                    'status': data.get('status'),
                    'timestamp': data.get('timestamp'),
                    'duration': data.get('duration', 0)
                })
            
            elif event_type == 'results':
                results = data.get('results', {})
                
                # Atualizar contadores
                if 'total_subdomains' in results:
                    metadata['total_subdomains'] += results['total_subdomains']
                elif 'subdomains' in results:
                    metadata['total_subdomains'] += len(results['subdomains'])
                
                if 'total_ports' in results:
                    metadata['total_ports'] += results['total_ports']
                elif 'ports' in results:
                    metadata['total_ports'] += len(results['ports'])
                
                if 'total_vulnerabilities' in results:
                    metadata['total_vulnerabilities'] += results['total_vulnerabilities']
                elif 'vulnerabilities' in results:
                    metadata['total_vulnerabilities'] += len(results['vulnerabilities'])
            
            elif event_type == 'error':
                metadata['errors_count'] += 1
            
            # Salvar metadados atualizados
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            # Log do erro sem recursão
            print(f"Erro ao atualizar metadados da sessão: {e}")
    
    def start_scan_phase(self, phase_name: str, target: str):
        """
        Inicia uma nova fase do scan
        
        Args:
            phase_name (str): Nome da fase
            target (str): Alvo do scan
        """
        self.log_system(f"Iniciando fase: {phase_name}", target=target, phase=phase_name)
        
        # Atualizar metadados
        try:
            with open(self.session_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            metadata['target'] = target
            metadata['scan_phases'].append({
                'name': phase_name,
                'start_time': datetime.datetime.now().isoformat(),
                'end_time': None,
                'status': 'running'
            })
            
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            self.log_error("metadata_update", f"Erro ao atualizar fase: {e}")
    
    def end_scan_phase(self, phase_name: str, status: str = "completed"):
        """
        Finaliza uma fase do scan
        
        Args:
            phase_name (str): Nome da fase
            status (str): Status final da fase
        """
        self.log_system(f"Finalizando fase: {phase_name}", phase=phase_name, status=status)
        
        # Atualizar metadados
        try:
            with open(self.session_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            # Encontrar e atualizar a fase
            for phase in reversed(metadata['scan_phases']):
                if phase['name'] == phase_name and phase['end_time'] is None:
                    phase['end_time'] = datetime.datetime.now().isoformat()
                    phase['status'] = status
                    break
            
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            self.log_error("metadata_update", f"Erro ao finalizar fase: {e}")
    
    def finalize_session(self, status: str = "completed"):
        """
        Finaliza a sessão atual
        
        Args:
            status (str): Status final da sessão
        """
        self.log_system(f"Finalizando sessão: {self.session_id}", status=status)
        
        # Atualizar metadados finais
        try:
            with open(self.session_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            metadata['end_time'] = datetime.datetime.now().isoformat()
            metadata['status'] = status
            
            # Calcular duração total
            start_time = datetime.datetime.fromisoformat(metadata['start_time'])
            end_time = datetime.datetime.fromisoformat(metadata['end_time'])
            metadata['total_duration'] = (end_time - start_time).total_seconds()
            
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            self.log_error("metadata_update", f"Erro ao finalizar sessão: {e}")
    
    def get_session_summary(self) -> Dict[str, Any]:
        """
        Retorna um resumo da sessão atual
        
        Returns:
            Dict[str, Any]: Resumo da sessão
        """
        try:
            with open(self.session_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """
        Remove logs antigos
        
        Args:
            days_to_keep (int): Número de dias para manter os logs
        """
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=days_to_keep)
        
        for log_file in self.logs_dir.glob("*.log*"):
            try:
                file_time = datetime.datetime.fromtimestamp(log_file.stat().st_mtime)
                if file_time < cutoff_date:
                    log_file.unlink()
                    self.log_system(f"Log antigo removido: {log_file.name}")
            except Exception as e:
                self.log_error("cleanup", f"Erro ao remover log {log_file.name}: {e}")
        
        # Remover arquivos de sessão antigos
        for session_file in self.logs_dir.glob("session_*.json"):
            try:
                file_time = datetime.datetime.fromtimestamp(session_file.stat().st_mtime)
                if file_time < cutoff_date:
                    session_file.unlink()
                    self.log_system(f"Arquivo de sessão antigo removido: {session_file.name}")
            except Exception as e:
                self.log_error("cleanup", f"Erro ao remover sessão {session_file.name}: {e}")


# Instância global do logger (singleton)
_logger_instance = None


def get_logger(logs_dir: str = "logs") -> BugBountyLogger:
    """
    Obtém a instância global do logger
    
    Args:
        logs_dir (str): Diretório de logs
    
    Returns:
        BugBountyLogger: Instância do logger
    """
    global _logger_instance
    
    if _logger_instance is None:
        _logger_instance = BugBountyLogger(logs_dir)
    
    return _logger_instance


def init_logger(logs_dir: str = "logs", max_size_mb: int = 10, backup_count: int = 5) -> BugBountyLogger:
    """
    Inicializa o sistema de logs
    
    Args:
        logs_dir (str): Diretório de logs
        max_size_mb (int): Tamanho máximo dos arquivos de log
        backup_count (int): Número de backups a manter
    
    Returns:
        BugBountyLogger: Instância do logger
    """
    global _logger_instance
    
    _logger_instance = BugBountyLogger(logs_dir, max_size_mb, backup_count)
    return _logger_instance