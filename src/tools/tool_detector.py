#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Detector de Ferramentas
Sistema para detecção e verificação de status de ferramentas instaladas
"""

import os
import subprocess
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional
from colorama import Fore, Style


class ToolDetector:
    """
    Detector de ferramentas instaladas no sistema
    """
    
    def __init__(self, tools_dir: str = "tools", logger=None):
        """
        Inicializa o detector de ferramentas
        
        Args:
            tools_dir (str): Diretório das ferramentas
            logger: Sistema de logging
        """
        self.tools_dir = Path(tools_dir)
        self.logger = logger
        
        # Criar diretório de ferramentas se não existir
        self.tools_dir.mkdir(exist_ok=True)
    
    def detectar_ferramentas_instaladas(self) -> List[Dict[str, Any]]:
        """
        Detecta todas as ferramentas instaladas no diretório tools/
        
        Returns:
            List[Dict[str, Any]]: Lista de ferramentas com status
        """
        try:
            ferramentas = []
            
            # Buscar por diretórios de ferramentas
            for item in self.tools_dir.iterdir():
                if item.is_dir() and not item.name.startswith('.'):
                    ferramenta_info = self._analisar_ferramenta(item)
                    if ferramenta_info:
                        ferramentas.append(ferramenta_info)
            
            # Buscar por scripts de ferramentas
            for script in self.tools_dir.glob('*.py'):
                if script.is_file():
                    ferramenta_info = self._analisar_script_ferramenta(script)
                    if ferramenta_info:
                        ferramentas.append(ferramenta_info)
            
            # Buscar por executáveis
            for exe in self.tools_dir.glob('*.exe'):
                if exe.is_file():
                    ferramenta_info = self._analisar_executavel(exe)
                    if ferramenta_info:
                        ferramentas.append(ferramenta_info)
            
            # Ordenar por nome
            ferramentas.sort(key=lambda x: x['nome'].lower())
            
            return ferramentas
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("tool_detector", f"Erro ao detectar ferramentas: {str(e)}")
            return []
    
    def verificar_status_ferramenta(self, nome_ferramenta: str) -> Dict[str, Any]:
        """
        Verifica o status detalhado de uma ferramenta específica
        
        Args:
            nome_ferramenta (str): Nome da ferramenta
        
        Returns:
            Dict[str, Any]: Status detalhado da ferramenta
        """
        try:
            # Buscar ferramenta no diretório
            ferramenta_path = None
            
            # Verificar se é um diretório
            dir_path = self.tools_dir / nome_ferramenta
            if dir_path.exists() and dir_path.is_dir():
                ferramenta_path = dir_path
            
            # Verificar se é um script Python
            script_path = self.tools_dir / f"{nome_ferramenta}.py"
            if script_path.exists() and script_path.is_file():
                ferramenta_path = script_path
            
            # Verificar se é um executável
            exe_path = self.tools_dir / f"{nome_ferramenta}.exe"
            if exe_path.exists() and exe_path.is_file():
                ferramenta_path = exe_path
            
            if not ferramenta_path:
                return {
                    'nome': nome_ferramenta,
                    'status': 'Não encontrada',
                    'instalada': False,
                    'funcional': False,
                    'erro': 'Ferramenta não encontrada no diretório tools/'
                }
            
            # Analisar ferramenta encontrada
            if ferramenta_path.is_dir():
                return self._analisar_ferramenta(ferramenta_path)
            elif ferramenta_path.suffix == '.py':
                return self._analisar_script_ferramenta(ferramenta_path)
            elif ferramenta_path.suffix == '.exe':
                return self._analisar_executavel(ferramenta_path)
            else:
                return {
                    'nome': nome_ferramenta,
                    'status': 'Tipo desconhecido',
                    'instalada': True,
                    'funcional': False,
                    'caminho': str(ferramenta_path)
                }
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("tool_detector", f"Erro ao verificar ferramenta {nome_ferramenta}: {str(e)}")
            
            return {
                'nome': nome_ferramenta,
                'status': 'Erro na verificação',
                'instalada': False,
                'funcional': False,
                'erro': str(e)
            }
    
    def verificar_dependencias_sistema(self) -> Dict[str, Any]:
        """
        Verifica dependências do sistema necessárias para as ferramentas
        
        Returns:
            Dict[str, Any]: Status das dependências
        """
        dependencias = {
            'python': self._verificar_python(),
            'git': self._verificar_git(),
            'curl': self._verificar_curl(),
            'wget': self._verificar_wget(),
            'nmap': self._verificar_nmap(),
            'golang': self._verificar_golang(),
            'nodejs': self._verificar_nodejs()
        }
        
        return dependencias
    
    def _analisar_ferramenta(self, ferramenta_dir: Path) -> Dict[str, Any]:
        """
        Analisa uma ferramenta em diretório
        
        Args:
            ferramenta_dir (Path): Diretório da ferramenta
        
        Returns:
            Dict[str, Any]: Informações da ferramenta
        """
        try:
            nome = ferramenta_dir.name
            
            # Verificar arquivos principais
            arquivos_principais = [
                ferramenta_dir / f"{nome}.py",
                ferramenta_dir / "main.py",
                ferramenta_dir / f"{nome}.exe",
                ferramenta_dir / f"{nome}",
                ferramenta_dir / "run.py",
                ferramenta_dir / "install.py"
            ]
            
            arquivo_principal = None
            for arquivo in arquivos_principais:
                if arquivo.exists():
                    arquivo_principal = arquivo
                    break
            
            # Verificar se tem requirements.txt ou setup.py
            tem_requirements = (ferramenta_dir / "requirements.txt").exists()
            tem_setup = (ferramenta_dir / "setup.py").exists()
            tem_makefile = (ferramenta_dir / "Makefile").exists()
            tem_dockerfile = (ferramenta_dir / "Dockerfile").exists()
            
            # Verificar README
            readme_files = list(ferramenta_dir.glob("README*"))
            tem_readme = len(readme_files) > 0
            
            # Tentar determinar o tipo da ferramenta
            tipo = self._determinar_tipo_ferramenta(ferramenta_dir)
            
            # Verificar se está funcional
            funcional = self._testar_funcionalidade_ferramenta(arquivo_principal, tipo)
            
            return {
                'nome': nome,
                'tipo': tipo,
                'status': 'Instalada' if arquivo_principal else 'Incompleta',
                'instalada': arquivo_principal is not None,
                'funcional': funcional,
                'caminho': str(ferramenta_dir),
                'arquivo_principal': str(arquivo_principal) if arquivo_principal else None,
                'tem_requirements': tem_requirements,
                'tem_setup': tem_setup,
                'tem_makefile': tem_makefile,
                'tem_dockerfile': tem_dockerfile,
                'tem_readme': tem_readme,
                'tamanho': self._calcular_tamanho_diretorio(ferramenta_dir),
                'ultima_modificacao': self._obter_ultima_modificacao(ferramenta_dir)
            }
            
        except Exception as e:
            return {
                'nome': ferramenta_dir.name,
                'status': 'Erro na análise',
                'instalada': False,
                'funcional': False,
                'erro': str(e)
            }
    
    def _analisar_script_ferramenta(self, script_path: Path) -> Dict[str, Any]:
        """
        Analisa um script de ferramenta
        
        Args:
            script_path (Path): Caminho do script
        
        Returns:
            Dict[str, Any]: Informações da ferramenta
        """
        try:
            nome = script_path.stem
            
            # Verificar se o script é executável
            funcional = self._testar_script_python(script_path)
            
            # Ler informações do script
            info_script = self._extrair_info_script(script_path)
            
            return {
                'nome': nome,
                'tipo': 'Script Python',
                'status': 'Instalada',
                'instalada': True,
                'funcional': funcional,
                'caminho': str(script_path),
                'arquivo_principal': str(script_path),
                'tamanho': script_path.stat().st_size,
                'ultima_modificacao': script_path.stat().st_mtime,
                'descricao': info_script.get('descricao', ''),
                'versao': info_script.get('versao', ''),
                'autor': info_script.get('autor', '')
            }
            
        except Exception as e:
            return {
                'nome': script_path.stem,
                'status': 'Erro na análise',
                'instalada': False,
                'funcional': False,
                'erro': str(e)
            }
    
    def _analisar_executavel(self, exe_path: Path) -> Dict[str, Any]:
        """
        Analisa um executável
        
        Args:
            exe_path (Path): Caminho do executável
        
        Returns:
            Dict[str, Any]: Informações da ferramenta
        """
        try:
            nome = exe_path.stem
            
            # Verificar se o executável funciona
            funcional = self._testar_executavel(exe_path)
            
            return {
                'nome': nome,
                'tipo': 'Executável',
                'status': 'Instalada',
                'instalada': True,
                'funcional': funcional,
                'caminho': str(exe_path),
                'arquivo_principal': str(exe_path),
                'tamanho': exe_path.stat().st_size,
                'ultima_modificacao': exe_path.stat().st_mtime
            }
            
        except Exception as e:
            return {
                'nome': exe_path.stem,
                'status': 'Erro na análise',
                'instalada': False,
                'funcional': False,
                'erro': str(e)
            }
    
    def _determinar_tipo_ferramenta(self, ferramenta_dir: Path) -> str:
        """
        Determina o tipo da ferramenta baseado nos arquivos
        
        Args:
            ferramenta_dir (Path): Diretório da ferramenta
        
        Returns:
            str: Tipo da ferramenta
        """
        # Verificar arquivos Python
        if list(ferramenta_dir.glob("*.py")):
            return "Python"
        
        # Verificar arquivos Go
        if list(ferramenta_dir.glob("*.go")) or (ferramenta_dir / "go.mod").exists():
            return "Go"
        
        # Verificar arquivos JavaScript/Node.js
        if (ferramenta_dir / "package.json").exists() or list(ferramenta_dir.glob("*.js")):
            return "Node.js"
        
        # Verificar arquivos C/C++
        if list(ferramenta_dir.glob("*.c")) or list(ferramenta_dir.glob("*.cpp")):
            return "C/C++"
        
        # Verificar Dockerfile
        if (ferramenta_dir / "Dockerfile").exists():
            return "Docker"
        
        # Verificar executáveis
        if list(ferramenta_dir.glob("*.exe")) or list(ferramenta_dir.glob("*")):
            return "Executável"
        
        return "Desconhecido"
    
    def _testar_funcionalidade_ferramenta(self, arquivo_principal: Optional[Path], tipo: str) -> bool:
        """
        Testa se a ferramenta está funcional
        
        Args:
            arquivo_principal (Optional[Path]): Arquivo principal da ferramenta
            tipo (str): Tipo da ferramenta
        
        Returns:
            bool: True se funcional
        """
        if not arquivo_principal or not arquivo_principal.exists():
            return False
        
        try:
            if tipo == "Python" and arquivo_principal.suffix == ".py":
                return self._testar_script_python(arquivo_principal)
            elif tipo == "Executável" and arquivo_principal.suffix == ".exe":
                return self._testar_executavel(arquivo_principal)
            else:
                # Para outros tipos, assumir que está funcional se o arquivo existe
                return True
                
        except Exception:
            return False
    
    def _testar_script_python(self, script_path: Path) -> bool:
        """
        Testa se um script Python está funcional
        
        Args:
            script_path (Path): Caminho do script
        
        Returns:
            bool: True se funcional
        """
        try:
            # Tentar compilar o script para verificar sintaxe
            with open(script_path, 'r', encoding='utf-8') as f:
                codigo = f.read()
            
            compile(codigo, str(script_path), 'exec')
            return True
            
        except Exception:
            return False
    
    def _testar_executavel(self, exe_path: Path) -> bool:
        """
        Testa se um executável está funcional
        
        Args:
            exe_path (Path): Caminho do executável
        
        Returns:
            bool: True se funcional
        """
        try:
            # Tentar executar com --help ou -h para verificar se funciona
            result = subprocess.run(
                [str(exe_path), "--help"],
                capture_output=True,
                timeout=5,
                text=True
            )
            return result.returncode == 0 or result.returncode == 1  # Alguns programas retornam 1 para --help
            
        except Exception:
            try:
                # Tentar com -h
                result = subprocess.run(
                    [str(exe_path), "-h"],
                    capture_output=True,
                    timeout=5,
                    text=True
                )
                return result.returncode == 0 or result.returncode == 1
                
            except Exception:
                return False
    
    def _extrair_info_script(self, script_path: Path) -> Dict[str, str]:
        """
        Extrai informações de um script Python
        
        Args:
            script_path (Path): Caminho do script
        
        Returns:
            Dict[str, str]: Informações extraídas
        """
        info = {
            'descricao': '',
            'versao': '',
            'autor': ''
        }
        
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                linhas = f.readlines()[:50]  # Ler apenas as primeiras 50 linhas
            
            for linha in linhas:
                linha = linha.strip()
                
                # Procurar por docstring ou comentários
                if '"""' in linha or "'''" in linha:
                    info['descricao'] = linha.replace('"""', '').replace("'''", '').strip()
                elif linha.startswith('#') and 'description' in linha.lower():
                    info['descricao'] = linha.replace('#', '').strip()
                elif '__version__' in linha:
                    info['versao'] = linha.split('=')[-1].strip().replace('"', '').replace("'", '')
                elif '__author__' in linha:
                    info['autor'] = linha.split('=')[-1].strip().replace('"', '').replace("'", '')
            
        except Exception:
            pass
        
        return info
    
    def _calcular_tamanho_diretorio(self, diretorio: Path) -> int:
        """
        Calcula o tamanho total de um diretório
        
        Args:
            diretorio (Path): Diretório para calcular
        
        Returns:
            int: Tamanho em bytes
        """
        try:
            total = 0
            for arquivo in diretorio.rglob('*'):
                if arquivo.is_file():
                    total += arquivo.stat().st_size
            return total
            
        except Exception:
            return 0
    
    def _obter_ultima_modificacao(self, diretorio: Path) -> float:
        """
        Obtém a data da última modificação do diretório
        
        Args:
            diretorio (Path): Diretório para verificar
        
        Returns:
            float: Timestamp da última modificação
        """
        try:
            ultima_mod = diretorio.stat().st_mtime
            
            # Verificar arquivos dentro do diretório
            for arquivo in diretorio.rglob('*'):
                if arquivo.is_file():
                    mod_time = arquivo.stat().st_mtime
                    if mod_time > ultima_mod:
                        ultima_mod = mod_time
            
            return ultima_mod
            
        except Exception:
            return 0.0
    
    def _verificar_python(self) -> Dict[str, Any]:
        """
        Verifica se Python está instalado
        
        Returns:
            Dict[str, Any]: Status do Python
        """
        try:
            result = subprocess.run(['python', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                versao = result.stdout.strip()
                return {'instalado': True, 'versao': versao, 'comando': 'python'}
            else:
                # Tentar python3
                result = subprocess.run(['python3', '--version'], capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    versao = result.stdout.strip()
                    return {'instalado': True, 'versao': versao, 'comando': 'python3'}
                
        except Exception:
            pass
        
        return {'instalado': False, 'erro': 'Python não encontrado'}
    
    def _verificar_git(self) -> Dict[str, Any]:
        """
        Verifica se Git está instalado
        
        Returns:
            Dict[str, Any]: Status do Git
        """
        try:
            result = subprocess.run(['git', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                versao = result.stdout.strip()
                return {'instalado': True, 'versao': versao}
                
        except Exception:
            pass
        
        return {'instalado': False, 'erro': 'Git não encontrado'}
    
    def _verificar_curl(self) -> Dict[str, Any]:
        """
        Verifica se curl está instalado
        
        Returns:
            Dict[str, Any]: Status do curl
        """
        try:
            result = subprocess.run(['curl', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                versao = result.stdout.split('\n')[0]
                return {'instalado': True, 'versao': versao}
                
        except Exception:
            pass
        
        return {'instalado': False, 'erro': 'curl não encontrado'}
    
    def _verificar_wget(self) -> Dict[str, Any]:
        """
        Verifica se wget está instalado
        
        Returns:
            Dict[str, Any]: Status do wget
        """
        try:
            result = subprocess.run(['wget', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                versao = result.stdout.split('\n')[0]
                return {'instalado': True, 'versao': versao}
                
        except Exception:
            pass
        
        return {'instalado': False, 'erro': 'wget não encontrado'}
    
    def _verificar_nmap(self) -> Dict[str, Any]:
        """
        Verifica se nmap está instalado
        
        Returns:
            Dict[str, Any]: Status do nmap
        """
        try:
            result = subprocess.run(['nmap', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                versao = result.stdout.split('\n')[0]
                return {'instalado': True, 'versao': versao}
                
        except Exception:
            pass
        
        return {'instalado': False, 'erro': 'nmap não encontrado'}
    
    def _verificar_golang(self) -> Dict[str, Any]:
        """
        Verifica se Go está instalado
        
        Returns:
            Dict[str, Any]: Status do Go
        """
        try:
            result = subprocess.run(['go', 'version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                versao = result.stdout.strip()
                return {'instalado': True, 'versao': versao}
                
        except Exception:
            pass
        
        return {'instalado': False, 'erro': 'Go não encontrado'}
    
    def _verificar_nodejs(self) -> Dict[str, Any]:
        """
        Verifica se Node.js está instalado
        
        Returns:
            Dict[str, Any]: Status do Node.js
        """
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                versao = result.stdout.strip()
                return {'instalado': True, 'versao': versao}
                
        except Exception:
            pass
        
        return {'instalado': False, 'erro': 'Node.js não encontrado'}