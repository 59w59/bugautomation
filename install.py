#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Instalação Automatizada do BugBountyPy
Instala dependências e configura o ambiente automaticamente
"""

import os
import sys
import subprocess
import platform
import json
from pathlib import Path

class BugBountyInstaller:
    def __init__(self):
        self.system = platform.system().lower()
        self.project_root = Path(__file__).parent
        self.tools_config_path = self.project_root / "config" / "tools.json"
        
    def print_banner(self):
        """Exibe banner de instalação"""
        print("\n" + "="*60)
        print("     BugBountyPy - Script de Instalação Automatizada")
        print("="*60)
        print(f"Sistema detectado: {platform.system()} {platform.release()}")
        print(f"Python: {sys.version.split()[0]}")
        print("="*60 + "\n")
    
    def check_python_version(self):
        """Verifica se a versão do Python é compatível"""
        print("[1/6] Verificando versão do Python...")
        if sys.version_info < (3, 7):
            print("❌ Python 3.7+ é necessário")
            return False
        print("✅ Versão do Python compatível")
        return True
    
    def install_python_dependencies(self):
        """Instala dependências Python"""
        print("\n[2/6] Instalando dependências Python...")
        
        requirements = [
            "colorama>=0.4.4",
            "requests>=2.25.1",
            "jinja2>=3.0.0",
            "pyyaml>=5.4.1",
            "psutil>=5.8.0",
            "python-dateutil>=2.8.2"
        ]
        
        for req in requirements:
            try:
                print(f"  Instalando {req}...")
                result = subprocess.run([sys.executable, "-m", "pip", "install", req], 
                                      check=True, capture_output=True, text=True)
                print(f"  ✅ {req} instalado")
            except subprocess.CalledProcessError as e:
                print(f"  ❌ Erro ao instalar {req}:")
                print(f"      {e.stderr if e.stderr else e.stdout}")
                return False
            except Exception as e:
                print(f"  ❌ Erro inesperado ao instalar {req}: {e}")
                return False
        
        print("✅ Dependências Python instaladas")
        return True
    
    def install_system_tools(self):
        """Instala ferramentas do sistema"""
        print("\n[3/6] Instalando ferramentas do sistema...")
        
        if self.system == "linux":
            return self._install_linux_tools()
        elif self.system == "windows":
            return self._install_windows_tools()
        elif self.system == "darwin":
            return self._install_macos_tools()
        else:
            print(f"❌ Sistema {self.system} não suportado")
            return False
    
    def _install_linux_tools(self):
        """Instala ferramentas no Linux"""
        tools = {
            "nmap": "nmap",
            "dirb": "dirb",
            "wfuzz": "wfuzz",
            "git": "git",
            "curl": "curl",
            "wget": "wget"
        }
        
        # Detectar gerenciador de pacotes
        if self._command_exists("apt"):
            pkg_manager = "apt"
            install_cmd = ["sudo", "apt", "update", "&&", "sudo", "apt", "install", "-y"]
        elif self._command_exists("yum"):
            pkg_manager = "yum"
            install_cmd = ["sudo", "yum", "install", "-y"]
        elif self._command_exists("pacman"):
            pkg_manager = "pacman"
            install_cmd = ["sudo", "pacman", "-S", "--noconfirm"]
        else:
            print("❌ Gerenciador de pacotes não suportado")
            return False
        
        print(f"  Usando {pkg_manager} como gerenciador de pacotes")
        
        for tool, package in tools.items():
            if not self._command_exists(tool):
                try:
                    print(f"  Instalando {tool}...")
                    cmd = install_cmd + [package]
                    subprocess.run(" ".join(cmd), shell=True, check=True)
                    print(f"  ✅ {tool} instalado")
                except subprocess.CalledProcessError:
                    print(f"  ⚠️ Erro ao instalar {tool}")
            else:
                print(f"  ✅ {tool} já instalado")
        
        return True
    
    def _install_windows_tools(self):
        """Instala ferramentas no Windows"""
        print("  ⚠️ Instalação automática no Windows limitada")
        print("  Recomendações para Windows:")
        print("    - Instalar Nmap: https://nmap.org/download.html")
        print("    - Instalar Git: https://git-scm.com/download/win")
        print("    - Usar WSL para ferramentas Linux")
        return True
    
    def _install_macos_tools(self):
        """Instala ferramentas no macOS"""
        if not self._command_exists("brew"):
            print("  ❌ Homebrew não encontrado. Instale em: https://brew.sh")
            return False
        
        tools = ["nmap", "dirb", "git", "curl", "wget"]
        
        for tool in tools:
            if not self._command_exists(tool):
                try:
                    print(f"  Instalando {tool}...")
                    subprocess.run(["brew", "install", tool], check=True)
                    print(f"  ✅ {tool} instalado")
                except subprocess.CalledProcessError:
                    print(f"  ⚠️ Erro ao instalar {tool}")
            else:
                print(f"  ✅ {tool} já instalado")
        
        return True
    
    def install_security_tools(self):
        """Instala ferramentas de segurança específicas"""
        print("\n[4/6] Instalando ferramentas de segurança...")
        
        tools_to_install = [
            {
                "name": "sublist3r",
                "repo": "https://github.com/aboul3la/Sublist3r.git",
                "install_cmd": ["pip", "install", "-r", "requirements.txt"]
            },
            {
                "name": "dirsearch",
                "repo": "https://github.com/maurosoria/dirsearch.git",
                "install_cmd": ["pip", "install", "-r", "requirements.txt"]
            }
        ]
        
        tools_dir = self.project_root / "tools"
        tools_dir.mkdir(exist_ok=True)
        
        for tool in tools_to_install:
            tool_path = tools_dir / tool["name"]
            
            if not tool_path.exists():
                try:
                    print(f"  Clonando {tool['name']}...")
                    subprocess.run(["git", "clone", tool["repo"], str(tool_path)], 
                                 check=True, capture_output=True)
                    
                    # Instalar dependências se necessário
                    if tool["install_cmd"]:
                        print(f"  Instalando dependências do {tool['name']}...")
                        subprocess.run(tool["install_cmd"], 
                                     cwd=tool_path, check=True, capture_output=True)
                    
                    print(f"  ✅ {tool['name']} instalado")
                except subprocess.CalledProcessError as e:
                    print(f"  ⚠️ Erro ao instalar {tool['name']}: {e}")
            else:
                print(f"  ✅ {tool['name']} já instalado")
        
        return True
    
    def create_directories(self):
        """Cria diretórios necessários"""
        print("\n[5/6] Criando diretórios...")
        
        directories = [
            "results",
            "logs",
            "wordlists",
            "tools",
            "config",
            "reports"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(exist_ok=True)
            print(f"  ✅ Diretório {directory} criado")
        
        return True
    
    def setup_configuration(self):
        """Configura arquivos de configuração"""
        print("\n[6/6] Configurando sistema...")
        
        # Verificar se o arquivo de configuração existe
        config_dir = self.project_root / "config"
        if not (config_dir / "config.json").exists():
            print("  ⚠️ Execute o BugBountyPy uma vez para gerar configurações")
        
        # Criar script de execução
        if self.system != "windows":
            script_content = f"""#!/bin/bash
cd "{self.project_root}"
python3 bugbountypy.py "$@"
"""
            script_path = self.project_root / "bugbounty"
            with open(script_path, "w") as f:
                f.write(script_content)
            os.chmod(script_path, 0o755)
            print("  ✅ Script de execução criado")
        
        print("✅ Configuração concluída")
        return True
    
    def _command_exists(self, command):
        """Verifica se um comando existe no sistema"""
        try:
            if self.system == "windows":
                subprocess.run(["where", command], check=True, capture_output=True, shell=True)
            else:
                subprocess.run(["which", command], check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError:
            return False
        except Exception:
            return False
    
    def run_installation(self):
        """Executa o processo completo de instalação"""
        self.print_banner()
        
        steps = [
            ("Verificação do Python", self.check_python_version),
            ("Dependências Python", self.install_python_dependencies),
            ("Ferramentas do sistema", self.install_system_tools),
            ("Ferramentas de segurança", self.install_security_tools),
            ("Criação de diretórios", self.create_directories),
            ("Configuração", self.setup_configuration)
        ]
        
        for step_name, step_func in steps:
            try:
                if not step_func():
                    print(f"\n❌ Instalação falhou na etapa: {step_name}")
                    return False
            except Exception as e:
                print(f"\n❌ Erro na etapa {step_name}: {e}")
                import traceback
                traceback.print_exc()
                return False
        
        print("\n" + "="*60)
        print("🎉 INSTALAÇÃO CONCLUÍDA COM SUCESSO!")
        print("="*60)
        print("\nPróximos passos:")
        print("1. Execute: python bugbountypy.py --verificar-deps")
        print("2. Execute: python bugbountypy.py --listar-ferramentas")
        print("3. Teste: python bugbountypy.py -t example.com --fases recon")
        print("\nDocumentação: README.md")
        print("="*60)
        
        return True

def main():
    """Função principal"""
    installer = BugBountyInstaller()
    
    try:
        success = installer.run_installation()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ Instalação cancelada pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()