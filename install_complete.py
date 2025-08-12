#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Script de Instalação Completa
Instala todas as dependências e ferramentas necessárias para o BugBountyPy
"""

import os
import sys
import json
import subprocess
import shutil
import urllib.request
import zipfile
import tarfile
import time
import socket
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from colorama import init, Fore, Style

# Inicializar colorama para Windows
init(autoreset=True)


class BugBountyInstaller:
    """
    Instalador completo para o sistema BugBountyPy
    """
    
    def __init__(self):
        """
        Inicializa o instalador
        """
        self.base_dir = Path(__file__).parent
        self.tools_dir = self.base_dir / "tools"
        self.config_dir = self.base_dir / "config"
        self.wordlists_dir = self.base_dir / "wordlists"
        
        # Criar diretórios necessários
        self.tools_dir.mkdir(exist_ok=True)
        self.wordlists_dir.mkdir(exist_ok=True)
        
        # Contadores de progresso
        self.total_steps = 0
        self.current_step = 0
        
        # Status da instalação
        self.installation_log = []
        self.failed_installations = []
        
        print(f"{Fore.CYAN}🚀 BugBountyPy - Instalador Completo{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{'=' * 60}{Style.RESET_ALL}")
    
    def log_step(self, message: str, status: str = "info"):
        """
        Registra um passo da instalação
        
        Args:
            message (str): Mensagem do passo
            status (str): Status (info, success, warning, error)
        """
        colors = {
            'info': Fore.CYAN,
            'success': Fore.GREEN,
            'warning': Fore.YELLOW,
            'error': Fore.RED
        }
        
        symbols = {
            'info': '🔄',
            'success': '✅',
            'warning': '⚠️',
            'error': '❌'
        }
        
        color = colors.get(status, Fore.WHITE)
        symbol = symbols.get(status, '•')
        
        self.current_step += 1
        progress = f"[{self.current_step}/{self.total_steps}]"
        
        print(f"{color}{symbol} {progress} {message}{Style.RESET_ALL}")
        
        self.installation_log.append({
            'step': self.current_step,
            'message': message,
            'status': status
        })
    
    def verificar_python(self) -> bool:
        """
        Verifica se a versão do Python é compatível
        
        Returns:
            bool: True se a versão é compatível
        """
        version = sys.version_info
        
        if version.major < 3 or (version.major == 3 and version.minor < 7):
            self.log_step(f"Python {version.major}.{version.minor} não é compatível. Requer Python 3.7+", "error")
            return False
        
        self.log_step(f"Python {version.major}.{version.minor}.{version.micro} - Compatível", "success")
        return True
    
    def verificar_git(self) -> bool:
        """
        Verifica se o Git está instalado
        
        Returns:
            bool: True se o Git está disponível
        """
        try:
            result = subprocess.run(['git', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                version = result.stdout.strip()
                self.log_step(f"Git encontrado: {version}", "success")
                return True
            else:
                self.log_step("Git não encontrado", "error")
                return False
        
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.log_step("Git não está instalado ou não está no PATH", "error")
            return False
    
    def instalar_dependencias_python(self) -> bool:
        """
        Instala dependências Python do requirements.txt
        
        Returns:
            bool: True se a instalação foi bem-sucedida
        """
        requirements_file = self.base_dir / "requirements.txt"
        
        if not requirements_file.exists():
            self.log_step("Arquivo requirements.txt não encontrado", "error")
            return False
        
        try:
            self.log_step("Instalando dependências Python...", "info")
            
            # Atualizar pip primeiro
            subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], 
                         check=True, capture_output=True)
            
            # Instalar dependências
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
                capture_output=True, text=True, timeout=300
            )
            
            if result.returncode == 0:
                self.log_step("Dependências Python instaladas com sucesso", "success")
                return True
            else:
                self.log_step(f"Erro ao instalar dependências: {result.stderr}", "error")
                return False
        
        except subprocess.TimeoutExpired:
            self.log_step("Timeout na instalação das dependências Python", "error")
            return False
        
        except Exception as e:
            self.log_step(f"Erro inesperado na instalação: {str(e)}", "error")
            return False
    
    def verificar_conectividade(self, host: str = "github.com", port: int = 443, timeout: int = 5) -> bool:
        """
        Verifica conectividade com a internet
        
        Args:
            host (str): Host para testar
            port (int): Porta para testar
            timeout (int): Timeout em segundos
        
        Returns:
            bool: True se há conectividade
        """
        try:
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
            return True
        except socket.error:
            return False
    
    def clonar_ferramenta_git_com_retry(self, nome: str, url: str, diretorio: str = None, max_tentativas: int = 3) -> bool:
        """
        Clona uma ferramenta do Git com retry e verificação de conectividade
        
        Args:
            nome (str): Nome da ferramenta
            url (str): URL do repositório
            diretorio (str): Diretório de destino (opcional)
            max_tentativas (int): Número máximo de tentativas
        
        Returns:
            bool: True se o clone foi bem-sucedido
        """
        # Verificar conectividade primeiro
        if not self.verificar_conectividade():
            self.log_step(f"Sem conectividade com a internet para clonar {nome}", "error")
            self.failed_installations.append(nome)
            return False
        
        for tentativa in range(1, max_tentativas + 1):
            try:
                if diretorio is None:
                    diretorio = nome
                
                target_dir = self.tools_dir / diretorio
                
                # Verificar se já existe
                if target_dir.exists():
                    self.log_step(f"{nome} já existe, atualizando...", "info")
                    
                    # Tentar atualizar
                    try:
                        result = subprocess.run(
                            ['git', 'pull'],
                            cwd=target_dir,
                            capture_output=True,
                            text=True,
                            timeout=120
                        )
                        
                        if result.returncode == 0:
                            self.log_step(f"{nome} atualizado com sucesso", "success")
                            return True
                        else:
                            self.log_step(f"Erro ao atualizar {nome}, removendo e clonando novamente", "warning")
                            shutil.rmtree(target_dir)
                    
                    except Exception:
                        self.log_step(f"Erro ao atualizar {nome}, removendo e clonando novamente", "warning")
                        if target_dir.exists():
                            shutil.rmtree(target_dir)
                
                # Clonar repositório
                if tentativa > 1:
                    self.log_step(f"Tentativa {tentativa}/{max_tentativas} - Clonando {nome}...", "info")
                else:
                    self.log_step(f"Clonando {nome}...", "info")
                
                # Timeout progressivo: 120s, 180s, 240s
                timeout = 120 + (tentativa - 1) * 60
                
                result = subprocess.run(
                    ['git', 'clone', '--depth', '1', url, str(target_dir)],
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                
                if result.returncode == 0:
                    self.log_step(f"{nome} clonado com sucesso", "success")
                    return True
                else:
                    if tentativa < max_tentativas:
                        self.log_step(f"Tentativa {tentativa} falhou para {nome}, tentando novamente em 5s...", "warning")
                        time.sleep(5)
                    else:
                        self.log_step(f"Erro ao clonar {nome}: {result.stderr}", "error")
                        self.failed_installations.append(nome)
                        return False
            
            except subprocess.TimeoutExpired:
                if tentativa < max_tentativas:
                    self.log_step(f"Timeout na tentativa {tentativa} para {nome}, tentando novamente...", "warning")
                    time.sleep(5)
                else:
                    self.log_step(f"Timeout ao clonar {nome} após {max_tentativas} tentativas", "error")
                    self.failed_installations.append(nome)
                    return False
            
            except Exception as e:
                if tentativa < max_tentativas:
                    self.log_step(f"Erro na tentativa {tentativa} para {nome}: {str(e)}, tentando novamente...", "warning")
                    time.sleep(5)
                else:
                    self.log_step(f"Erro inesperado ao clonar {nome}: {str(e)}", "error")
                    self.failed_installations.append(nome)
                    return False
        
        return False
    
    def instalar_dependencias_ferramenta(self, nome: str, diretorio: str = None) -> bool:
        """
        Instala dependências de uma ferramenta específica
        
        Args:
            nome (str): Nome da ferramenta
            diretorio (str): Diretório da ferramenta
        
        Returns:
            bool: True se a instalação foi bem-sucedida
        """
        try:
            if diretorio is None:
                diretorio = nome
            
            tool_dir = self.tools_dir / diretorio
            
            if not tool_dir.exists():
                self.log_step(f"Diretório da ferramenta {nome} não encontrado", "error")
                return False
            
            # Verificar se existe requirements.txt
            requirements_file = tool_dir / "requirements.txt"
            
            if requirements_file.exists():
                self.log_step(f"Instalando dependências para {nome}...", "info")
                
                result = subprocess.run(
                    [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
                    capture_output=True,
                    text=True,
                    timeout=180
                )
                
                if result.returncode == 0:
                    self.log_step(f"Dependências de {nome} instaladas", "success")
                    return True
                else:
                    self.log_step(f"Erro ao instalar dependências de {nome}: {result.stderr}", "warning")
                    return False
            
            # Verificar se existe setup.py
            setup_file = tool_dir / "setup.py"
            
            if setup_file.exists():
                self.log_step(f"Executando setup.py para {nome}...", "info")
                
                result = subprocess.run(
                    [sys.executable, 'setup.py', 'install'],
                    cwd=tool_dir,
                    capture_output=True,
                    text=True,
                    timeout=180
                )
                
                if result.returncode == 0:
                    self.log_step(f"Setup de {nome} concluído", "success")
                    return True
                else:
                    self.log_step(f"Erro no setup de {nome}: {result.stderr}", "warning")
                    return False
            
            self.log_step(f"Nenhuma dependência específica encontrada para {nome}", "info")
            return True
        
        except subprocess.TimeoutExpired:
            self.log_step(f"Timeout na instalação de dependências de {nome}", "error")
            return False
        
        except Exception as e:
            self.log_step(f"Erro inesperado na instalação de {nome}: {str(e)}", "error")
            return False
    
    def baixar_wordlists(self) -> bool:
        """
        Baixa wordlists essenciais
        
        Returns:
            bool: True se o download foi bem-sucedido
        """
        wordlists = {
            'directories.txt': 'https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/directory-list-2.3-medium.txt',
            'subdomains.txt': 'https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/DNS/subdomains-top1million-110000.txt',
            'passwords.txt': 'https://raw.githubusercontent.com/danielmiessler/SecLists/master/Passwords/Common-Credentials/10-million-password-list-top-1000000.txt'
        }
        
        success_count = 0
        
        for filename, url in wordlists.items():
            try:
                filepath = self.wordlists_dir / filename
                
                if filepath.exists():
                    self.log_step(f"Wordlist {filename} já existe", "info")
                    success_count += 1
                    continue
                
                self.log_step(f"Baixando wordlist {filename}...", "info")
                
                # Baixar arquivo
                urllib.request.urlretrieve(url, filepath)
                
                if filepath.exists() and filepath.stat().st_size > 0:
                    self.log_step(f"Wordlist {filename} baixada com sucesso", "success")
                    success_count += 1
                else:
                    self.log_step(f"Erro ao baixar wordlist {filename}", "error")
            
            except Exception as e:
                self.log_step(f"Erro ao baixar {filename}: {str(e)}", "error")
        
        return success_count > 0
    
    def instalar_ferramentas_principais(self) -> bool:
        """
        Instala as principais ferramentas de bug bounty com retry
        
        Returns:
            bool: True se pelo menos uma ferramenta foi instalada
        """
        ferramentas = {
            'sublist3r': 'https://github.com/aboul3la/Sublist3r.git',
            'dirsearch': 'https://github.com/maurosoria/dirsearch.git',
            'sqlmap': 'https://github.com/sqlmapproject/sqlmap.git',
            'nuclei-templates': 'https://github.com/projectdiscovery/nuclei-templates.git',
            'SecLists': 'https://github.com/danielmiessler/SecLists.git'
        }
        
        success_count = 0
        
        for nome, url in ferramentas.items():
            if self.clonar_ferramenta_git_com_retry(nome, url, max_tentativas=3):
                # Tentar instalar dependências
                self.instalar_dependencias_ferramenta(nome)
                success_count += 1
        
        return success_count > 0
    
    def instalar_nmap_windows(self) -> bool:
        """
        Instala o Nmap no Windows automaticamente
        
        Returns:
            bool: True se a instalação foi bem-sucedida
        """
        try:
            if os.name != 'nt':
                return False
            
            self.log_step("Tentando instalar Nmap para Windows...", "info")
            
            # URL do instalador do Nmap para Windows
            nmap_url = "https://nmap.org/dist/nmap-7.94-setup.exe"
            nmap_installer = self.base_dir / "nmap-setup.exe"
            
            # Baixar instalador
            urllib.request.urlretrieve(nmap_url, nmap_installer)
            
            # Executar instalador silencioso
            result = subprocess.run(
                [str(nmap_installer), '/S'],
                capture_output=True,
                timeout=300
            )
            
            # Limpar arquivo temporário
            if nmap_installer.exists():
                nmap_installer.unlink()
            
            if result.returncode == 0:
                self.log_step("Nmap instalado com sucesso", "success")
                return True
            else:
                self.log_step("Erro na instalação automática do Nmap", "warning")
                return False
        
        except Exception as e:
            self.log_step(f"Erro ao instalar Nmap: {str(e)}", "warning")
            return False
    
    def instalar_wget_windows(self) -> bool:
        """
        Instala o wget no Windows automaticamente
        
        Returns:
            bool: True se a instalação foi bem-sucedida
        """
        try:
            if os.name != 'nt':
                return False
            
            self.log_step("Tentando instalar wget para Windows...", "info")
            
            # Criar diretório para wget
            wget_dir = self.base_dir / "tools" / "wget"
            wget_dir.mkdir(exist_ok=True)
            
            # URL do wget para Windows
            wget_url = "https://eternallybored.org/misc/wget/1.21.4/64/wget.exe"
            wget_exe = wget_dir / "wget.exe"
            
            # Baixar wget
            urllib.request.urlretrieve(wget_url, wget_exe)
            
            # Adicionar ao PATH temporariamente
            current_path = os.environ.get('PATH', '')
            os.environ['PATH'] = f"{wget_dir};{current_path}"
            
            self.log_step("wget instalado com sucesso", "success")
            return True
        
        except Exception as e:
            self.log_step(f"Erro ao instalar wget: {str(e)}", "warning")
            return False
    
    def verificar_e_instalar_ferramentas_sistema(self) -> Dict[str, bool]:
        """
        Verifica e instala ferramentas do sistema (nmap, etc.)
        
        Returns:
            Dict[str, bool]: Status das ferramentas do sistema
        """
        ferramentas_sistema = {
            'nmap': ['nmap', '--version'],
            'curl': ['curl', '--version'],
            'wget': ['wget', '--version']
        }
        
        status = {}
        
        for nome, comando in ferramentas_sistema.items():
            try:
                result = subprocess.run(comando, capture_output=True, timeout=10)
                
                if result.returncode == 0:
                    self.log_step(f"{nome} está disponível", "success")
                    status[nome] = True
                else:
                    self.log_step(f"{nome} não está disponível", "warning")
                    status[nome] = False
                    
                    # Tentar instalação automática no Windows
                    if os.name == 'nt':
                        if nome == 'nmap':
                            status[nome] = self.instalar_nmap_windows()
                        elif nome == 'wget':
                            status[nome] = self.instalar_wget_windows()
            
            except (subprocess.TimeoutExpired, FileNotFoundError):
                self.log_step(f"{nome} não encontrado no sistema", "warning")
                status[nome] = False
                
                # Tentar instalação automática no Windows
                if os.name == 'nt':
                    if nome == 'nmap':
                        status[nome] = self.instalar_nmap_windows()
                    elif nome == 'wget':
                        status[nome] = self.instalar_wget_windows()
        
        return status
    
    def criar_arquivos_configuracao(self) -> bool:
        """
        Cria arquivos de configuração necessários
        
        Returns:
            bool: True se os arquivos foram criados
        """
        try:
            # Verificar se config.json existe
            config_file = self.config_dir / "config.json"
            
            if not config_file.exists():
                self.log_step("Criando arquivo de configuração padrão...", "info")
                
                config_padrao = {
                    "version": "1.0",
                    "timeout_default": 300,
                    "max_threads": 10,
                    "output_format": "json",
                    "log_level": "info",
                    "tools_directory": "tools",
                    "results_directory": "results",
                    "wordlists_directory": "wordlists"
                }
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config_padrao, f, indent=2, ensure_ascii=False)
                
                self.log_step("Arquivo de configuração criado", "success")
            
            # Verificar se tools.json existe
            tools_file = self.config_dir / "tools.json"
            
            if not tools_file.exists():
                self.log_step("Criando configuração de ferramentas...", "info")
                
                tools_config = {
                    "reconnaissance": {
                        "sublist3r": {
                            "command": "python {tool_path}/sublist3r.py -d {target} -o {output_file}",
                            "output_parser": "sublist3r",
                            "timeout": 300
                        }
                    },
                    "directory_enumeration": {
                        "dirsearch": {
                            "command": "python {tool_path}/dirsearch.py -u {target} -e php,html,js -o {output_file}",
                            "output_parser": "dirsearch",
                            "timeout": 600
                        }
                    },
                    "vulnerability_scanning": {
                        "sqlmap": {
                            "command": "python {tool_path}/sqlmap.py -u {target} --batch --output-dir={output_dir}",
                            "output_parser": "sqlmap",
                            "timeout": 900
                        }
                    }
                }
                
                with open(tools_file, 'w', encoding='utf-8') as f:
                    json.dump(tools_config, f, indent=2, ensure_ascii=False)
                
                self.log_step("Configuração de ferramentas criada", "success")
            
            return True
        
        except Exception as e:
            self.log_step(f"Erro ao criar arquivos de configuração: {str(e)}", "error")
            return False
    
    def executar_instalacao_completa(self) -> bool:
        """
        Executa a instalação completa do sistema
        
        Returns:
            bool: True se a instalação foi bem-sucedida
        """
        # Calcular total de passos
        self.total_steps = 10  # Ajustar conforme necessário
        self.current_step = 0
        
        print(f"\n{Fore.CYAN}🔧 Iniciando instalação completa do BugBountyPy...{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{'=' * 60}{Style.RESET_ALL}")
        
        # 1. Verificar Python
        if not self.verificar_python():
            return False
        
        # 2. Verificar Git
        git_disponivel = self.verificar_git()
        
        # 3. Instalar dependências Python
        if not self.instalar_dependencias_python():
            self.log_step("Falha na instalação de dependências Python", "error")
            return False
        
        # 4. Criar arquivos de configuração
        self.criar_arquivos_configuracao()
        
        # 5. Baixar wordlists
        self.baixar_wordlists()
        
        # 6. Instalar ferramentas (se Git estiver disponível)
        if git_disponivel:
            self.instalar_ferramentas_principais()
        else:
            self.log_step("Git não disponível, pulando instalação de ferramentas", "warning")
        
        # 7. Verificar e instalar ferramentas do sistema
        self.verificar_e_instalar_ferramentas_sistema()
        
        # 8. Finalizar
        self.log_step("Instalação concluída", "success")
        
        return True
    
    def exibir_relatorio_final(self):
        """
        Exibe relatório final da instalação
        """
        print(f"\n{Fore.CYAN}📊 RELATÓRIO DE INSTALAÇÃO{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{'=' * 60}{Style.RESET_ALL}")
        
        # Contar sucessos e falhas
        sucessos = len([log for log in self.installation_log if log['status'] == 'success'])
        erros = len([log for log in self.installation_log if log['status'] == 'error'])
        avisos = len([log for log in self.installation_log if log['status'] == 'warning'])
        
        print(f"{Fore.GREEN}✅ Sucessos: {sucessos}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}⚠️ Avisos: {avisos}{Style.RESET_ALL}")
        print(f"{Fore.RED}❌ Erros: {erros}{Style.RESET_ALL}")
        
        if self.failed_installations:
            print(f"\n{Fore.RED}❌ Ferramentas que falharam na instalação:{Style.RESET_ALL}")
            for ferramenta in self.failed_installations:
                print(f"  • {ferramenta}")
        
        print(f"\n{Fore.CYAN}🚀 Para executar o BugBountyPy:{Style.RESET_ALL}")
        print(f"{Fore.WHITE}  python main_interactive.py{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}📚 Para mais informações:{Style.RESET_ALL}")
        print(f"{Fore.WHITE}  python bugbountypy.py --help{Style.RESET_ALL}")


def main():
    """
    Função principal do instalador
    """
    try:
        print(f"{Fore.CYAN}🎯 BugBountyPy - Instalador Completo{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Sistema Automatizado de Bug Bounty{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{'=' * 60}{Style.RESET_ALL}")
        
        # Verificar se está sendo executado como administrador (recomendado)
        if os.name == 'nt':  # Windows
            try:
                import ctypes
                is_admin = ctypes.windll.shell32.IsUserAnAdmin()
                if not is_admin:
                    print(f"{Fore.YELLOW}⚠️ Recomenda-se executar como Administrador para melhor compatibilidade{Style.RESET_ALL}")
            except:
                pass
        
        # Confirmar instalação
        print(f"\n{Fore.YELLOW}Esta instalação irá:{Style.RESET_ALL}")
        print(f"  • Verificar dependências do sistema")
        print(f"  • Instalar bibliotecas Python necessárias")
        print(f"  • Baixar ferramentas de bug bounty")
        print(f"  • Configurar wordlists")
        print(f"  • Criar arquivos de configuração")
        
        resposta = input(f"\n{Fore.CYAN}Deseja continuar? (s/N): {Style.RESET_ALL}").strip().lower()
        
        if resposta not in ['s', 'sim', 'y', 'yes']:
            print(f"{Fore.YELLOW}Instalação cancelada pelo usuário{Style.RESET_ALL}")
            return
        
        # Executar instalação
        installer = BugBountyInstaller()
        sucesso = installer.executar_instalacao_completa()
        
        # Exibir relatório final
        installer.exibir_relatorio_final()
        
        if sucesso:
            print(f"\n{Fore.GREEN}🎉 Instalação concluída com sucesso!{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.RED}❌ Instalação concluída com alguns problemas{Style.RESET_ALL}")
            print(f"{Fore.CYAN}💡 Verifique os logs acima para mais detalhes{Style.RESET_ALL}")
    
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}\n⚠️ Instalação interrompida pelo usuário{Style.RESET_ALL}")
    
    except Exception as e:
        print(f"\n{Fore.RED}❌ Erro crítico durante a instalação: {str(e)}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()