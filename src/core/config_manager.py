#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Gerenciador de Configurações
Gerencia configurações de ferramentas e sistema
"""

import os
import json
import shutil
from pathlib import Path
from typing import Dict, List, Any


class ConfigManager:
    """
    Gerenciador de configurações do BugBountyPy
    Carrega e gerencia configurações de ferramentas e sistema
    """
    
    def __init__(self):
        """
        Inicializa o gerenciador de configurações
        """
        self.config_dir = Path("config")
        self.config_file = self.config_dir / "config.json"
        self.tools_config_file = self.config_dir / "tools.json"
        self.wordlists_dir = Path("wordlists")
        
        self.config = {}
        self.tools_config = {}
        
        # Garantir que diretórios existam
        self.config_dir.mkdir(exist_ok=True)
        self.wordlists_dir.mkdir(exist_ok=True)
    
    def carregar_configuracao(self):
        """
        Carrega todas as configurações do sistema
        """
        self._carregar_config_principal()
        self._carregar_config_ferramentas()
        self._verificar_wordlists()
    
    def _carregar_config_principal(self):
        """
        Carrega a configuração principal do sistema
        """
        if self.config_file.exists():
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            # Criar configuração padrão
            self.config = self._criar_config_padrao()
            self._salvar_config_principal()
    
    def _carregar_config_ferramentas(self):
        """
        Carrega a configuração das ferramentas
        """
        if self.tools_config_file.exists():
            with open(self.tools_config_file, 'r', encoding='utf-8') as f:
                self.tools_config = json.load(f)
        else:
            # Criar configuração padrão de ferramentas
            self.tools_config = self._criar_config_ferramentas_padrao()
            self._salvar_config_ferramentas()
    
    def _criar_config_padrao(self):
        """
        Cria a configuração padrão do sistema
        
        Returns:
            dict: Configuração padrão
        """
        return {
            "system": {
                "version": "1.0.0",
                "log_level": "INFO",
                "max_log_size": "100MB",
                "max_concurrent_tools": 3,
                "default_timeout": 300
            },
            "output": {
                "base_directory": "results",
                "keep_raw_output": True,
                "compress_old_results": True,
                "max_results_age_days": 30
            },
            "wordlists": {
                "subdomain_enumeration": "wordlists/subdomains.txt",
                "directory_enumeration": "wordlists/directories.txt",
                "common_passwords": "wordlists/passwords.txt"
            },
            "network": {
                "user_agent": "BugBountyPy/1.0",
                "request_delay": 0.1,
                "max_retries": 3,
                "timeout": 30
            }
        }
    
    def _criar_config_ferramentas_padrao(self):
        """
        Cria a configuração padrão das ferramentas
        
        Returns:
            dict: Configuração padrão das ferramentas
        """
        return {
            "subdomain_enumeration": {
                "sublist3r": {
                    "installed": False,
                    "path": "tools/Sublist3r",
                    "command": "python sublist3r.py -d {target} -o {output_file}",
                    "timeout": 600,
                    "output_parser": "sublist3r",
                    "install_command": "git clone https://github.com/aboul3la/Sublist3r.git && cd Sublist3r && pip install -r requirements.txt"
                },
                "dnscan": {
                    "installed": False,
                    "path": "tools/dnscan",
                    "command": "python dnscan.py -d {target} -w {wordlist} -o {output_file}",
                    "timeout": 300,
                    "output_parser": "dnscan",
                    "install_command": "git clone https://github.com/rbsec/dnscan.git && cd dnscan && pip install -r requirements.txt"
                },
                "knockpy": {
                    "installed": False,
                    "path": "tools/knockpy",
                    "command": "knockpy {target} --recon --bruteforce",
                    "timeout": 900,
                    "output_parser": "knockpy",
                    "install_command": "pip install knock-subdomains"
                }
            },
            "port_scanning": {
                "nmap": {
                    "installed": False,
                    "path": "/usr/bin/nmap",
                    "command": "nmap -v -A -oX {output_file} {target}",
                    "timeout": 1800,
                    "output_parser": "nmap_xml",
                    "install_command": "sudo apt install nmap"
                },
                "masscan": {
                    "installed": False,
                    "path": "tools/masscan",
                    "command": "masscan -p1-65535 --rate=1000 -oX {output_file} {target}",
                    "timeout": 600,
                    "output_parser": "masscan_xml",
                    "install_command": "git clone https://github.com/robertdavidgraham/masscan && cd masscan && make"
                }
            },
            "directory_enumeration": {
                "dirsearch": {
                    "installed": False,
                    "path": "tools/dirsearch",
                    "command": "python3 dirsearch.py -u {target} -w {wordlist} --format=json -o {output_file}",
                    "timeout": 900,
                    "output_parser": "dirsearch_json",
                    "install_command": "git clone https://github.com/maurosoria/dirsearch.git"
                },
                "dirb": {
                    "installed": False,
                    "path": "/usr/bin/dirb",
                    "command": "dirb {target} {wordlist} -o {output_file}",
                    "timeout": 1200,
                    "output_parser": "dirb",
                    "install_command": "sudo apt install dirb"
                }
            },
            "vulnerability_scanning": {
                "wfuzz": {
                    "installed": False,
                    "path": "/usr/bin/wfuzz",
                    "command": "wfuzz -c -z file,{wordlist} --hc 404 {target}/FUZZ",
                    "timeout": 600,
                    "output_parser": "wfuzz",
                    "install_command": "pip install wfuzz"
                },
                "xray": {
                    "installed": False,
                    "path": "tools/xray",
                    "command": "xray -domain {target} -output {output_file}",
                    "timeout": 900,
                    "output_parser": "xray",
                    "install_command": "go get github.com/evilsocket/xray"
                },
                "changeme": {
                    "installed": False,
                    "path": "tools/changeme",
                    "command": "python changeme.py {target} --output {output_file}",
                    "timeout": 300,
                    "output_parser": "changeme",
                    "install_command": "git clone https://github.com/ztgrace/changeme.git && cd changeme && pip install -r requirements.txt"
                }
            },
            "exploitation": {
                "cve-2021-41773": {
                    "installed": False,
                    "path": "tools/cve-2021-41773",
                    "command": "python main.py -u {target}",
                    "timeout": 60,
                    "output_parser": "cve_generic",
                    "install_command": "git clone https://github.com/example/cve-2021-41773.git"
                },
                "cve-2022-40470": {
                    "installed": False,
                    "path": "tools/cve-2022-40470",
                    "command": "php exploit.php {target}",
                    "timeout": 60,
                    "output_parser": "cve_generic",
                    "install_command": "git clone https://github.com/example/cve-2022-40470.git"
                },
                "follinaxploit": {
                    "installed": False,
                    "path": "tools/FollinaXploit",
                    "command": "python follinaExploiter.py -u {target}",
                    "timeout": 120,
                    "output_parser": "follina",
                    "install_command": "git clone https://github.com/example/FollinaXploit.git && cd FollinaXploit && pip install pyfiglet"
                }
            }
        }
    
    def _salvar_config_principal(self):
        """
        Salva a configuração principal em arquivo
        """
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def _salvar_config_ferramentas(self):
        """
        Salva a configuração das ferramentas em arquivo
        """
        with open(self.tools_config_file, 'w', encoding='utf-8') as f:
            json.dump(self.tools_config, f, indent=2, ensure_ascii=False)
    
    def _verificar_wordlists(self):
        """
        Verifica se as wordlists necessárias existem
        """
        wordlists_necessarias = {
            "subdomains.txt": self._criar_wordlist_subdomains,
            "directories.txt": self._criar_wordlist_directories,
            "passwords.txt": self._criar_wordlist_passwords
        }
        
        for wordlist, criar_func in wordlists_necessarias.items():
            wordlist_path = self.wordlists_dir / wordlist
            if not wordlist_path.exists():
                criar_func(wordlist_path)
    
    def _criar_wordlist_subdomains(self, path):
        """
        Cria uma wordlist básica de subdomínios
        
        Args:
            path (Path): Caminho para salvar a wordlist
        """
        subdomains = [
            "www", "mail", "ftp", "admin", "test", "dev", "staging", "api",
            "blog", "shop", "store", "support", "help", "docs", "portal",
            "secure", "vpn", "remote", "login", "dashboard", "panel",
            "cpanel", "webmail", "email", "mx", "ns1", "ns2", "dns",
            "cdn", "static", "media", "images", "img", "assets", "files"
        ]
        
        with open(path, 'w', encoding='utf-8') as f:
            for subdomain in subdomains:
                f.write(f"{subdomain}\n")
    
    def _criar_wordlist_directories(self, path):
        """
        Cria uma wordlist básica de diretórios
        
        Args:
            path (Path): Caminho para salvar a wordlist
        """
        directories = [
            "admin", "administrator", "login", "panel", "dashboard", "cpanel",
            "wp-admin", "wp-content", "wp-includes", "wordpress", "wp",
            "phpmyadmin", "pma", "mysql", "database", "db", "backup",
            "backups", "old", "test", "testing", "dev", "development",
            "staging", "temp", "tmp", "cache", "logs", "log", "config",
            "configuration", "settings", "setup", "install", "installation",
            "api", "v1", "v2", "rest", "json", "xml", "upload", "uploads",
            "files", "documents", "docs", "images", "img", "css", "js",
            "scripts", "assets", "static", "media", "downloads", "download"
        ]
        
        with open(path, 'w', encoding='utf-8') as f:
            for directory in directories:
                f.write(f"{directory}\n")
    
    def _criar_wordlist_passwords(self, path):
        """
        Cria uma wordlist básica de senhas comuns
        
        Args:
            path (Path): Caminho para salvar a wordlist
        """
        passwords = [
            "admin", "password", "123456", "12345678", "qwerty", "abc123",
            "password123", "admin123", "root", "toor", "pass", "test",
            "guest", "user", "demo", "default", "changeme", "letmein",
            "welcome", "login", "administrator", "master", "super",
            "supervisor", "manager", "operator", "service", "support"
        ]
        
        with open(path, 'w', encoding='utf-8') as f:
            for password in passwords:
                f.write(f"{password}\n")
    
    def obter_config_ferramenta(self, categoria, nome_ferramenta):
        """
        Obtém a configuração de uma ferramenta específica
        
        Args:
            categoria (str): Categoria da ferramenta
            nome_ferramenta (str): Nome da ferramenta
        
        Returns:
            dict: Configuração da ferramenta ou None se não encontrada
        """
        # Se o arquivo tools.json tem estrutura com 'categories', navegar corretamente
        if 'categories' in self.tools_config:
            return self.tools_config.get('categories', {}).get(categoria, {}).get('tools', {}).get(nome_ferramenta)
        return self.tools_config.get(categoria, {}).get(nome_ferramenta)
    
    def obter_ferramentas_disponiveis(self):
        """
        Obtém todas as ferramentas disponíveis organizadas por categoria
        
        Returns:
            dict: Ferramentas organizadas por categoria
        """
        # Se o arquivo tools.json tem estrutura com 'categories', extrair apenas as categorias
        if 'categories' in self.tools_config:
            ferramentas = self.tools_config['categories'].copy()
            # Verificar status de instalação real para cada ferramenta
            for categoria_nome, categoria_info in ferramentas.items():
                if 'tools' in categoria_info:
                    for nome_ferramenta, config_ferramenta in categoria_info['tools'].items():
                        config_ferramenta['installed'] = self._verificar_ferramenta_instalada_real(nome_ferramenta, config_ferramenta)
            return ferramentas
        else:
            ferramentas = self.tools_config.copy()
            # Verificar status de instalação real para cada ferramenta
            for categoria_nome, categoria_info in ferramentas.items():
                for nome_ferramenta, config_ferramenta in categoria_info.items():
                    config_ferramenta['installed'] = self._verificar_ferramenta_instalada_real(nome_ferramenta, config_ferramenta)
            return ferramentas
    
    def marcar_ferramenta_instalada(self, categoria, nome_ferramenta, instalada=True):
        """
        Marca uma ferramenta como instalada ou não instalada
        
        Args:
            categoria (str): Categoria da ferramenta
            nome_ferramenta (str): Nome da ferramenta
            instalada (bool): Status de instalação
        """
        # Se o arquivo tools.json tem estrutura com 'categories', navegar corretamente
        if 'categories' in self.tools_config:
            if (categoria in self.tools_config.get('categories', {}) and 
                nome_ferramenta in self.tools_config['categories'][categoria].get('tools', {})):
                self.tools_config['categories'][categoria]['tools'][nome_ferramenta]["installed"] = instalada
                self._salvar_config_ferramentas()
        else:
            if categoria in self.tools_config and nome_ferramenta in self.tools_config[categoria]:
                self.tools_config[categoria][nome_ferramenta]["installed"] = instalada
                self._salvar_config_ferramentas()
    
    def verificar_dependencias(self):
        """
        Verifica quais dependências estão faltando no sistema
        
        Returns:
            list: Lista de dependências faltando
        """
        dependencias_faltando = []
        
        # Verificar Python
        if not shutil.which("python3") and not shutil.which("python"):
            dependencias_faltando.append("Python 3.9+")
        
        # Verificar Git
        if not shutil.which("git"):
            dependencias_faltando.append("Git")
        
        # Verificar Go (opcional)
        if not shutil.which("go"):
            dependencias_faltando.append("Go (opcional para algumas ferramentas)")
        
        # Verificar ferramentas do sistema
        ferramentas_sistema = ["nmap", "dirb", "wfuzz"]
        for ferramenta in ferramentas_sistema:
            if not shutil.which(ferramenta):
                dependencias_faltando.append(f"{ferramenta} (instalar via apt/yum)")
        
        return dependencias_faltando
    
    def obter_config_sistema(self, chave=None):
        """
        Obtém configuração do sistema
        
        Args:
            chave (str, optional): Chave específica da configuração
        
        Returns:
            dict or Any: Configuração completa ou valor específico
        """
        if chave:
            return self.config.get(chave)
        return self.config
    
    def obter_wordlist_path(self, tipo):
        """
        Obtém o caminho para uma wordlist específica
        
        Args:
            tipo (str): Tipo da wordlist
        
        Returns:
            str: Caminho para a wordlist
        """
        wordlists = self.config.get("wordlists", {})
        return wordlists.get(tipo, f"wordlists/{tipo}.txt")
    
    def _verificar_ferramenta_instalada_real(self, nome_ferramenta, config_ferramenta):
        """
        Verifica se uma ferramenta está realmente instalada
        
        Args:
            nome_ferramenta (str): Nome da ferramenta
            config_ferramenta (dict): Configuração da ferramenta
        
        Returns:
            bool: True se instalada, False caso contrário
        """
        try:
            # Verificar se está no PATH do sistema
            if shutil.which(nome_ferramenta):
                return True
            
            # Verificar se existe no diretório tools
            tools_dir = Path("tools")
            tool_dir = tools_dir / nome_ferramenta
            
            if tool_dir.exists():
                # Para ferramentas Python, verificar se existe o arquivo principal
                if config_ferramenta.get('language') == 'python':
                    executable = config_ferramenta.get('executable', '')
                    if executable.startswith('python '):
                        script_name = executable.replace('python ', '')
                        script_path = tool_dir / script_name
                        return script_path.exists()
                    return True
                
                # Para outras ferramentas, verificar se o diretório não está vazio
                return any(tool_dir.iterdir())
            
            # Verificar ferramentas específicas já baixadas
            ferramentas_conhecidas = {
                'sublist3r': tools_dir / 'Sublist3r' / 'sublist3r.py',
                'dirsearch': tools_dir / 'dirsearch' / 'dirsearch.py',
                'sqlmap': tools_dir / 'sqlmap' / 'sqlmap.py',
                'nuclei': tools_dir / 'nuclei-templates',
                'seclists': tools_dir / 'SecLists'
            }
            
            if nome_ferramenta in ferramentas_conhecidas:
                return ferramentas_conhecidas[nome_ferramenta].exists()
            
            return False
            
        except Exception as e:
            # Em caso de erro, assumir que não está instalada
            return False