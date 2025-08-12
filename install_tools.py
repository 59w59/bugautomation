#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Instalador de Ferramentas Robusto
Script para instalação automática e validação de todas as ferramentas necessárias
"""

import os
import sys
import json
import subprocess
import platform
import shutil
import time
import threading
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from colorama import Fore, Style, init

# Inicializar colorama
init(autoreset=True)

class ToolInstaller:
    """
    Instalador automático e robusto de ferramentas para BugBountyPy
    """
    
    def __init__(self):
        self.system = platform.system().lower()
        self.architecture = platform.machine().lower()
        self.tools_dir = Path("tools")
        self.tools_dir.mkdir(exist_ok=True)
        self.config_file = Path("config/tools.json")
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)
        
        # Status das ferramentas
        self.installed_tools = []
        self.failed_tools = []
        self.skipped_tools = []
        self.updated_tools = []
        
        # Configurações de instalação
        self.max_retries = 3
        self.timeout_seconds = 300  # 5 minutos por ferramenta
        self.parallel_installs = False  # Instalar em paralelo (experimental)
        
        # Carregar configuração de ferramentas
        self.tools_config = self.load_tools_config()
        
        # Verificar dependências do sistema
        self.system_dependencies = self._check_system_dependencies()
    
    def load_tools_config(self) -> Dict[str, Any]:
        """
        Carrega configuração das ferramentas
        
        Returns:
            Dict: Configuração das ferramentas
        """
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                print(f"{Fore.YELLOW}⚠️ Arquivo de configuração não encontrado, usando configuração padrão{Style.RESET_ALL}")
                return self._get_default_tools_config()
        except Exception as e:
            print(f"{Fore.RED}❌ Erro ao carregar configuração: {e}{Style.RESET_ALL}")
            return self._get_default_tools_config()
    
    def _get_default_tools_config(self) -> Dict[str, Any]:
        """
        Retorna configuração padrão das ferramentas
        
        Returns:
            Dict: Configuração padrão
        """
        return {
            "nmap": {
                "category": "portscan",
                "description": "Network exploration tool and security scanner",
                "install_method": "package_manager",
                "windows": {
                    "package": "nmap",
                    "url": "https://nmap.org/download.html",
                    "installer_type": "exe"
                },
                "linux": {
                    "package": "nmap",
                    "commands": ["sudo apt-get install -y nmap"]
                },
                "validation": {
                    "command": "nmap --version",
                    "expected_output": "Nmap version"
                }
            },
            "sublist3r": {
                "category": "recon",
                "description": "Fast subdomains enumeration tool",
                "install_method": "git",
                "git_url": "https://github.com/aboul3la/Sublist3r.git",
                "requirements_file": "requirements.txt",
                "validation": {
                    "command": "python sublist3r.py -h",
                    "expected_output": "usage:"
                }
            },
            "dirsearch": {
                "category": "dirscan",
                "description": "Web path scanner",
                "install_method": "git",
                "git_url": "https://github.com/maurosoria/dirsearch.git",
                "requirements_file": "requirements.txt",
                "validation": {
                    "command": "python dirsearch.py -h",
                    "expected_output": "usage:"
                }
            },
            "nikto": {
                "category": "vulnscan",
                "description": "Web server scanner",
                "install_method": "package_manager",
                "windows": {
                    "package": "nikto",
                    "url": "https://github.com/sullo/nikto",
                    "installer_type": "manual"
                },
                "linux": {
                    "package": "nikto",
                    "commands": ["sudo apt-get install -y nikto"]
                },
                "validation": {
                    "command": "nikto -Version",
                    "expected_output": "Nikto"
                }
            },
            "sqlmap": {
                "category": "exploit",
                "description": "Automatic SQL injection tool",
                "install_method": "git",
                "git_url": "https://github.com/sqlmapproject/sqlmap.git",
                "validation": {
                    "command": "python sqlmap.py --version",
                    "expected_output": "sqlmap"
                }
            },
            "gobuster": {
                "category": "dirscan",
                "description": "Directory/File, DNS and VHost busting tool",
                "install_method": "binary",
                "windows": {
                    "url": "https://github.com/OJ/gobuster/releases",
                    "binary_name": "gobuster.exe"
                },
                "linux": {
                    "url": "https://github.com/OJ/gobuster/releases",
                    "binary_name": "gobuster"
                },
                "validation": {
                    "command": "gobuster version",
                    "expected_output": "gobuster"
                }
            },
            "nuclei": {
                "category": "vulnscan",
                "description": "Fast and customizable vulnerability scanner",
                "install_method": "binary",
                "windows": {
                    "url": "https://github.com/projectdiscovery/nuclei/releases",
                    "binary_name": "nuclei.exe"
                },
                "linux": {
                    "url": "https://github.com/projectdiscovery/nuclei/releases",
                    "binary_name": "nuclei"
                },
                "validation": {
                    "command": "nuclei -version",
                    "expected_output": "nuclei"
                }
            }
        }
    
    def _check_system_dependencies(self) -> Dict[str, bool]:
        """
        Verifica dependências do sistema
        
        Returns:
            Dict: Status das dependências
        """
        dependencies = {
            'python': self._check_command('python --version'),
            'git': self._check_command('git --version'),
            'pip': self._check_command('pip --version'),
            'curl': self._check_command('curl --version')
        }
        
        if self.system == 'windows':
            dependencies['powershell'] = self._check_command('powershell -Command "Get-Host"')
        else:
            dependencies['wget'] = self._check_command('wget --version')
            dependencies['sudo'] = self._check_command('sudo --version')
        
        return dependencies
    
    def _check_command(self, command: str) -> bool:
        """
        Verifica se um comando está disponível
        
        Args:
            command (str): Comando para verificar
        
        Returns:
            bool: True se disponível, False caso contrário
        """
        try:
            result = subprocess.run(
                command.split(),
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except:
            return False
    
    def install_all_tools(self, force_reinstall: bool = False) -> Dict[str, Any]:
        """
        Instala todas as ferramentas configuradas
        
        Args:
            force_reinstall (bool): Forçar reinstalação de ferramentas já instaladas
        
        Returns:
            Dict: Relatório da instalação
        """
        print(f"{Fore.CYAN}🚀 Iniciando instalação de ferramentas do BugBountyPy{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Sistema: {self.system.title()} ({self.architecture}){Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        
        # Verificar dependências do sistema
        self._display_system_dependencies()
        
        # Resetar contadores
        self.installed_tools = []
        self.failed_tools = []
        self.skipped_tools = []
        self.updated_tools = []
        
        total_tools = len(self.tools_config)
        current_tool = 0
        
        for tool_name, tool_config in self.tools_config.items():
            current_tool += 1
            
            print(f"\n{Fore.YELLOW}[{current_tool}/{total_tools}] Processando: {tool_name}{Style.RESET_ALL}")
            print(f"{Fore.WHITE}Descrição: {tool_config.get('description', 'N/A')}{Style.RESET_ALL}")
            
            # Verificar se já está instalado
            if not force_reinstall and self._is_tool_installed(tool_name, tool_config):
                print(f"{Fore.GREEN}✓ {tool_name} já está instalado{Style.RESET_ALL}")
                self.skipped_tools.append(tool_name)
                continue
            
            # Instalar ferramenta
            success = self._install_tool(tool_name, tool_config)
            
            if success:
                print(f"{Fore.GREEN}✓ {tool_name} instalado com sucesso{Style.RESET_ALL}")
                self.installed_tools.append(tool_name)
            else:
                print(f"{Fore.RED}✗ Falha ao instalar {tool_name}{Style.RESET_ALL}")
                self.failed_tools.append(tool_name)
        
        # Exibir relatório final
        return self._generate_installation_report()
    
    def _display_system_dependencies(self):
        """
        Exibe status das dependências do sistema
        """
        print(f"\n{Fore.CYAN}Verificando dependências do sistema:{Style.RESET_ALL}")
        
        for dep_name, is_available in self.system_dependencies.items():
            status = f"{Fore.GREEN}✓" if is_available else f"{Fore.RED}✗"
            print(f"{status} {dep_name}{Style.RESET_ALL}")
        
        missing_deps = [dep for dep, available in self.system_dependencies.items() if not available]
        
        if missing_deps:
            print(f"\n{Fore.YELLOW}⚠️ Dependências faltando: {', '.join(missing_deps)}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Algumas ferramentas podem falhar na instalação{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.GREEN}✓ Todas as dependências estão disponíveis{Style.RESET_ALL}")
    
    def _is_tool_installed(self, tool_name: str, tool_config: Dict[str, Any]) -> bool:
        """
        Verifica se uma ferramenta já está instalada
        
        Args:
            tool_name (str): Nome da ferramenta
            tool_config (Dict): Configuração da ferramenta
        
        Returns:
            bool: True se instalada, False caso contrário
        """
        validation = tool_config.get('validation', {})
        
        if not validation:
            # Se não há validação definida, verificar se existe no diretório tools
            tool_path = self.tools_dir / tool_name
            return tool_path.exists()
        
        command = validation.get('command', '')
        expected_output = validation.get('expected_output', '')
        
        if not command:
            return False
        
        try:
            # Ajustar comando para executar no diretório correto
            if tool_config.get('install_method') == 'git':
                tool_dir = self.tools_dir / tool_name
                if tool_dir.exists():
                    result = subprocess.run(
                        command.split(),
                        cwd=tool_dir,
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                else:
                    return False
            else:
                result = subprocess.run(
                    command.split(),
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            
            if expected_output:
                return expected_output.lower() in result.stdout.lower() or expected_output.lower() in result.stderr.lower()
            else:
                return result.returncode == 0
        
        except Exception as e:
            print(f"{Fore.YELLOW}⚠️ Erro ao verificar {tool_name}: {e}{Style.RESET_ALL}")
            return False
    
    def _install_tool(self, tool_name: str, tool_config: Dict[str, Any]) -> bool:
        """
        Instala uma ferramenta específica
        
        Args:
            tool_name (str): Nome da ferramenta
            tool_config (Dict): Configuração da ferramenta
        
        Returns:
            bool: True se instalação bem-sucedida, False caso contrário
        """
        install_method = tool_config.get('install_method', 'manual')
        
        for attempt in range(self.max_retries):
            if attempt > 0:
                print(f"{Fore.YELLOW}🔄 Tentativa {attempt + 1}/{self.max_retries} para {tool_name}{Style.RESET_ALL}")
            
            try:
                if install_method == 'git':
                    success = self._install_from_git(tool_name, tool_config)
                elif install_method == 'package_manager':
                    success = self._install_from_package_manager(tool_name, tool_config)
                elif install_method == 'binary':
                    success = self._install_binary(tool_name, tool_config)
                elif install_method == 'pip':
                    success = self._install_from_pip(tool_name, tool_config)
                else:
                    print(f"{Fore.YELLOW}⚠️ Método de instalação '{install_method}' não suportado para {tool_name}{Style.RESET_ALL}")
                    success = False
                
                if success:
                    # Validar instalação
                    if self._validate_installation(tool_name, tool_config):
                        return True
                    else:
                        print(f"{Fore.YELLOW}⚠️ Instalação de {tool_name} falhou na validação{Style.RESET_ALL}")
                        success = False
                
                if not success and attempt < self.max_retries - 1:
                    print(f"{Fore.YELLOW}⏳ Aguardando antes da próxima tentativa...{Style.RESET_ALL}")
                    time.sleep(5)
            
            except Exception as e:
                print(f"{Fore.RED}❌ Erro na instalação de {tool_name}: {e}{Style.RESET_ALL}")
                if attempt < self.max_retries - 1:
                    time.sleep(5)
        
        return False
    
    def _install_from_git(self, tool_name: str, tool_config: Dict[str, Any]) -> bool:
        """
        Instala ferramenta via Git
        
        Args:
            tool_name (str): Nome da ferramenta
            tool_config (Dict): Configuração da ferramenta
        
        Returns:
            bool: True se bem-sucedido, False caso contrário
        """
        git_url = tool_config.get('git_url')
        if not git_url:
            print(f"{Fore.RED}❌ URL do Git não especificada para {tool_name}{Style.RESET_ALL}")
            return False
        
        tool_dir = self.tools_dir / tool_name
        
        # Remover diretório existente se houver
        if tool_dir.exists():
            shutil.rmtree(tool_dir)
        
        print(f"{Fore.CYAN}📥 Clonando {tool_name} do Git...{Style.RESET_ALL}")
        
        try:
            # Clonar repositório
            result = subprocess.run(
                ['git', 'clone', git_url, str(tool_dir)],
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds
            )
            
            if result.returncode != 0:
                print(f"{Fore.RED}❌ Erro ao clonar: {result.stderr}{Style.RESET_ALL}")
                return False
            
            # Instalar dependências se houver requirements.txt
            requirements_file = tool_config.get('requirements_file')
            if requirements_file:
                req_path = tool_dir / requirements_file
                if req_path.exists():
                    print(f"{Fore.CYAN}📦 Instalando dependências Python...{Style.RESET_ALL}")
                    
                    pip_result = subprocess.run(
                        ['pip', 'install', '-r', str(req_path)],
                        capture_output=True,
                        text=True,
                        timeout=self.timeout_seconds
                    )
                    
                    if pip_result.returncode != 0:
                        print(f"{Fore.YELLOW}⚠️ Aviso: Erro ao instalar dependências: {pip_result.stderr}{Style.RESET_ALL}")
            
            return True
        
        except subprocess.TimeoutExpired:
            print(f"{Fore.RED}❌ Timeout na instalação de {tool_name}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}❌ Erro inesperado: {e}{Style.RESET_ALL}")
            return False
    
    def _install_from_package_manager(self, tool_name: str, tool_config: Dict[str, Any]) -> bool:
        """
        Instala ferramenta via gerenciador de pacotes
        
        Args:
            tool_name (str): Nome da ferramenta
            tool_config (Dict): Configuração da ferramenta
        
        Returns:
            bool: True se bem-sucedido, False caso contrário
        """
        system_config = tool_config.get(self.system, {})
        
        if not system_config:
            print(f"{Fore.YELLOW}⚠️ Configuração não disponível para {self.system} - {tool_name}{Style.RESET_ALL}")
            return False
        
        commands = system_config.get('commands', [])
        
        if not commands:
            print(f"{Fore.YELLOW}⚠️ Comandos de instalação não especificados para {tool_name}{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.CYAN}📦 Instalando {tool_name} via gerenciador de pacotes...{Style.RESET_ALL}")
        
        for command in commands:
            try:
                print(f"{Fore.WHITE}Executando: {command}{Style.RESET_ALL}")
                
                result = subprocess.run(
                    command.split(),
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_seconds
                )
                
                if result.returncode != 0:
                    print(f"{Fore.RED}❌ Erro no comando: {result.stderr}{Style.RESET_ALL}")
                    return False
            
            except subprocess.TimeoutExpired:
                print(f"{Fore.RED}❌ Timeout no comando: {command}{Style.RESET_ALL}")
                return False
            except Exception as e:
                print(f"{Fore.RED}❌ Erro inesperado: {e}{Style.RESET_ALL}")
                return False
        
        return True
    
    def _install_binary(self, tool_name: str, tool_config: Dict[str, Any]) -> bool:
        """
        Instala ferramenta via download de binário
        
        Args:
            tool_name (str): Nome da ferramenta
            tool_config (Dict): Configuração da ferramenta
        
        Returns:
            bool: True se bem-sucedido, False caso contrário
        """
        system_config = tool_config.get(self.system, {})
        
        if not system_config:
            print(f"{Fore.YELLOW}⚠️ Configuração não disponível para {self.system} - {tool_name}{Style.RESET_ALL}")
            return False
        
        url = system_config.get('url')
        binary_name = system_config.get('binary_name')
        
        if not url or not binary_name:
            print(f"{Fore.RED}❌ URL ou nome do binário não especificado para {tool_name}{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.CYAN}📥 Baixando binário de {tool_name}...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}⚠️ Download manual necessário: {url}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Baixe o arquivo e coloque em: {self.tools_dir / binary_name}{Style.RESET_ALL}")
        
        # Para implementação futura: download automático
        return False
    
    def _install_from_pip(self, tool_name: str, tool_config: Dict[str, Any]) -> bool:
        """
        Instala ferramenta via pip
        
        Args:
            tool_name (str): Nome da ferramenta
            tool_config (Dict): Configuração da ferramenta
        
        Returns:
            bool: True se bem-sucedido, False caso contrário
        """
        package_name = tool_config.get('package_name', tool_name)
        
        print(f"{Fore.CYAN}📦 Instalando {tool_name} via pip...{Style.RESET_ALL}")
        
        try:
            result = subprocess.run(
                ['pip', 'install', package_name],
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds
            )
            
            if result.returncode != 0:
                print(f"{Fore.RED}❌ Erro na instalação via pip: {result.stderr}{Style.RESET_ALL}")
                return False
            
            return True
        
        except subprocess.TimeoutExpired:
            print(f"{Fore.RED}❌ Timeout na instalação via pip de {tool_name}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}❌ Erro inesperado: {e}{Style.RESET_ALL}")
            return False
    
    def _validate_installation(self, tool_name: str, tool_config: Dict[str, Any]) -> bool:
        """
        Valida se a instalação foi bem-sucedida
        
        Args:
            tool_name (str): Nome da ferramenta
            tool_config (Dict): Configuração da ferramenta
        
        Returns:
            bool: True se validação passou, False caso contrário
        """
        print(f"{Fore.CYAN}🔍 Validando instalação de {tool_name}...{Style.RESET_ALL}")
        
        # Aguardar um pouco para garantir que a instalação finalizou
        time.sleep(2)
        
        return self._is_tool_installed(tool_name, tool_config)
    
    def _generate_installation_report(self) -> Dict[str, Any]:
        """
        Gera relatório da instalação
        
        Returns:
            Dict: Relatório da instalação
        """
        total_tools = len(self.tools_config)
        
        report = {
            'total_tools': total_tools,
            'installed': len(self.installed_tools),
            'skipped': len(self.skipped_tools),
            'failed': len(self.failed_tools),
            'success_rate': (len(self.installed_tools) + len(self.skipped_tools)) / total_tools * 100,
            'installed_tools': self.installed_tools,
            'skipped_tools': self.skipped_tools,
            'failed_tools': self.failed_tools,
            'system': self.system,
            'architecture': self.architecture
        }
        
        # Exibir relatório
        print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}RELATÓRIO DE INSTALAÇÃO{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        
        print(f"{Fore.WHITE}Total de ferramentas: {total_tools}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}✓ Instaladas: {len(self.installed_tools)}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}⏭️ Já existiam: {len(self.skipped_tools)}{Style.RESET_ALL}")
        print(f"{Fore.RED}✗ Falharam: {len(self.failed_tools)}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Taxa de sucesso: {report['success_rate']:.1f}%{Style.RESET_ALL}")
        
        if self.failed_tools:
            print(f"\n{Fore.RED}Ferramentas que falharam:{Style.RESET_ALL}")
            for tool in self.failed_tools:
                print(f"{Fore.RED}  - {tool}{Style.RESET_ALL}")
        
        if self.installed_tools:
            print(f"\n{Fore.GREEN}Ferramentas instaladas com sucesso:{Style.RESET_ALL}")
            for tool in self.installed_tools:
                print(f"{Fore.GREEN}  - {tool}{Style.RESET_ALL}")
        
        return report
    
    def check_all_tools(self) -> Dict[str, Any]:
        """
        Verifica status de todas as ferramentas
        
        Returns:
            Dict: Status das ferramentas
        """
        print(f"{Fore.CYAN}🔍 Verificando status de todas as ferramentas...{Style.RESET_ALL}")
        
        status_report = {
            'available': [],
            'missing': [],
            'total': len(self.tools_config)
        }
        
        for tool_name, tool_config in self.tools_config.items():
            if self._is_tool_installed(tool_name, tool_config):
                status_report['available'].append(tool_name)
                print(f"{Fore.GREEN}✓ {tool_name}{Style.RESET_ALL}")
            else:
                status_report['missing'].append(tool_name)
                print(f"{Fore.RED}✗ {tool_name}{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}Resumo:{Style.RESET_ALL}")
        print(f"{Fore.GREEN}Disponíveis: {len(status_report['available'])}/{status_report['total']}{Style.RESET_ALL}")
        print(f"{Fore.RED}Faltando: {len(status_report['missing'])}/{status_report['total']}{Style.RESET_ALL}")
        
        return status_report


def main():
    """
    Função principal do instalador
    """
    print(f"{Fore.CYAN}BugBountyPy - Instalador de Ferramentas{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*40}{Style.RESET_ALL}")
    
    installer = ToolInstaller()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--check':
            installer.check_all_tools()
        elif sys.argv[1] == '--force':
            installer.install_all_tools(force_reinstall=True)
        else:
            print(f"{Fore.YELLOW}Uso: python install_tools.py [--check|--force]{Style.RESET_ALL}")
    else:
        installer.install_all_tools()


if __name__ == "__main__":
    main()