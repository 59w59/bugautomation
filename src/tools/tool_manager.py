#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Gerenciador de Ferramentas
Gerencia a execução de ferramentas externas via subprocess
"""

import os
import subprocess
import threading
import time
import signal
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

from tools.output_parsers import OutputParserFactory


class ToolManager:
    """
    Gerenciador de ferramentas do BugBountyPy
    Executa ferramentas externas e processa suas saídas
    """
    
    def __init__(self, config_manager, logger):
        """
        Inicializa o gerenciador de ferramentas
        
        Args:
            config_manager: Gerenciador de configurações
            logger: Logger do sistema
        """
        self.config_manager = config_manager
        self.logger = logger
        self.output_parser_factory = OutputParserFactory()
        self.processos_ativos = {}
        self.lock = threading.Lock()
    
    def executar_ferramenta(self, nome_ferramenta, alvo, resultado_dir, opcoes):
        """
        Executa uma ferramenta específica
        
        Args:
            nome_ferramenta (str): Nome da ferramenta
            alvo (str): Alvo para o scan
            resultado_dir (Path): Diretório para salvar resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            dict: Resultado da execução da ferramenta
        """
        try:
            # Encontrar configuração da ferramenta
            config_ferramenta = self._encontrar_config_ferramenta(nome_ferramenta)
            
            if not config_ferramenta:
                self.logger.log_error("tool_config", f"Ferramenta {nome_ferramenta} não encontrada na configuração", tool_name=nome_ferramenta)
                return {"sucesso": False, "erro": "Ferramenta não configurada"}
            
            # Verificar se a ferramenta está instalada
            if not config_ferramenta.get("installed", False):
                self.logger.log_system(f"Ferramenta {nome_ferramenta} não está instalada", "warning", tool=nome_ferramenta)
                return {"sucesso": False, "erro": "Ferramenta não instalada"}
            
            # Preparar comando
            comando = self._preparar_comando(config_ferramenta, alvo, resultado_dir, opcoes)
            
            if not comando:
                return {"sucesso": False, "erro": "Falha ao preparar comando"}
            
            self.logger.log_system(f"Executando {nome_ferramenta}: {' '.join(comando)}", "info", tool=nome_ferramenta)
            
            # Executar ferramenta
            resultado_execucao = self._executar_comando(
                comando, 
                config_ferramenta, 
                nome_ferramenta,
                resultado_dir
            )
            
            if resultado_execucao["sucesso"]:
                # Processar saída da ferramenta
                resultado_processado = self._processar_saida_ferramenta(
                    nome_ferramenta,
                    config_ferramenta,
                    resultado_execucao["arquivo_saida"],
                    resultado_execucao["stdout"]
                )
                
                resultado_execucao.update(resultado_processado)
            
            return resultado_execucao
            
        except Exception as e:
            self.logger.log_error("tool_execution", f"Erro ao executar ferramenta {nome_ferramenta}: {str(e)}", tool_name=nome_ferramenta, exception=e)
            return {"sucesso": False, "erro": str(e)}
    
    def _encontrar_config_ferramenta(self, nome_ferramenta):
        """
        Encontra a configuração de uma ferramenta em todas as categorias
        
        Args:
            nome_ferramenta (str): Nome da ferramenta
        
        Returns:
            dict: Configuração da ferramenta ou None
        """
        ferramentas = self.config_manager.obter_ferramentas_disponiveis()
        
        for categoria, tools in ferramentas.items():
            if nome_ferramenta in tools:
                config = tools[nome_ferramenta].copy()
                config["categoria"] = categoria
                return config
        
        return None
    
    def _preparar_comando(self, config_ferramenta, alvo, resultado_dir, opcoes):
        """
        Prepara o comando para execução da ferramenta
        
        Args:
            config_ferramenta (dict): Configuração da ferramenta
            alvo (str): Alvo para o scan
            resultado_dir (Path): Diretório de resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            list: Comando preparado ou None em caso de erro
        """
        try:
            # Obter template do comando
            comando_template = config_ferramenta.get("command", "")
            
            if not comando_template:
                self.logger.log_error("command_template", "Template de comando não encontrado")
                return None
            
            # Preparar arquivo de saída
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_ferramenta = Path(config_ferramenta.get("path", "")).stem
            arquivo_saida = resultado_dir / "raw_output" / f"{nome_ferramenta}_{timestamp}.txt"
            
            # Obter wordlist se necessário
            wordlist = self._obter_wordlist_para_ferramenta(config_ferramenta)
            
            # Substituir placeholders no comando
            comando_formatado = comando_template.format(
                target=alvo,
                output_file=str(arquivo_saida),
                wordlist=wordlist if wordlist else ""
            )
            
            # Dividir comando em lista
            comando_lista = comando_formatado.split()
            
            # Ajustar caminho da ferramenta
            caminho_ferramenta = config_ferramenta.get("path", "")
            
            if caminho_ferramenta and not os.path.isabs(caminho_ferramenta):
                # Caminho relativo - ajustar para o diretório do projeto
                caminho_ferramenta = os.path.abspath(caminho_ferramenta)
            
            # Substituir primeiro elemento com caminho completo se necessário
            if caminho_ferramenta and os.path.exists(caminho_ferramenta):
                if os.path.isdir(caminho_ferramenta):
                    # É um diretório - procurar executável
                    executavel = self._encontrar_executavel(caminho_ferramenta, comando_lista[0])
                    if executavel:
                        comando_lista[0] = executavel
                else:
                    # É um arquivo executável
                    comando_lista[0] = caminho_ferramenta
            
            return comando_lista
            
        except Exception as e:
            self.logger.log_error("command_preparation", f"Erro ao preparar comando: {str(e)}", exception=e)
            return None
    
    def _obter_wordlist_para_ferramenta(self, config_ferramenta):
        """
        Obtém a wordlist apropriada para a ferramenta
        
        Args:
            config_ferramenta (dict): Configuração da ferramenta
        
        Returns:
            str: Caminho para a wordlist ou None
        """
        categoria = config_ferramenta.get("categoria", "")
        
        # Mapear categoria para tipo de wordlist
        mapeamento_wordlist = {
            "subdomain_enumeration": "subdomain_enumeration",
            "directory_enumeration": "directory_enumeration",
            "vulnerability_scanning": "directory_enumeration"  # Usar wordlist de diretórios para fuzzing
        }
        
        tipo_wordlist = mapeamento_wordlist.get(categoria)
        
        if tipo_wordlist:
            return self.config_manager.obter_wordlist_path(tipo_wordlist)
        
        return None
    
    def _encontrar_executavel(self, diretorio, nome_executavel):
        """
        Encontra o executável em um diretório
        
        Args:
            diretorio (str): Diretório para procurar
            nome_executavel (str): Nome do executável
        
        Returns:
            str: Caminho completo do executável ou None
        """
        # Extensões possíveis para executáveis
        extensoes = ["", ".py", ".sh", ".exe", ".bat"]
        
        for ext in extensoes:
            caminho_completo = os.path.join(diretorio, nome_executavel + ext)
            if os.path.exists(caminho_completo):
                return caminho_completo
        
        return None
    
    def _executar_comando(self, comando, config_ferramenta, nome_ferramenta, resultado_dir):
        """
        Executa o comando da ferramenta
        
        Args:
            comando (list): Comando para executar
            config_ferramenta (dict): Configuração da ferramenta
            nome_ferramenta (str): Nome da ferramenta
            resultado_dir (Path): Diretório de resultados
        
        Returns:
            dict: Resultado da execução
        """
        try:
            timeout = config_ferramenta.get("timeout", 300)
            
            # Preparar arquivos de log
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            arquivo_stdout = resultado_dir / "logs" / f"{nome_ferramenta}_{timestamp}_stdout.log"
            arquivo_stderr = resultado_dir / "logs" / f"{nome_ferramenta}_{timestamp}_stderr.log"
            arquivo_saida = resultado_dir / "raw_output" / f"{nome_ferramenta}_{timestamp}.txt"
            
            # Garantir que diretórios existam
            arquivo_stdout.parent.mkdir(exist_ok=True)
            arquivo_stderr.parent.mkdir(exist_ok=True)
            arquivo_saida.parent.mkdir(exist_ok=True)
            
            inicio = time.time()
            
            # Executar comando
            with open(arquivo_stdout, 'w', encoding='utf-8') as stdout_file, \
                 open(arquivo_stderr, 'w', encoding='utf-8') as stderr_file:
                
                processo = subprocess.Popen(
                    comando,
                    stdout=stdout_file,
                    stderr=stderr_file,
                    text=True,
                    cwd=os.path.dirname(comando[0]) if os.path.exists(comando[0]) else None
                )
                
                # Registrar processo ativo
                with self.lock:
                    self.processos_ativos[nome_ferramenta] = processo
                
                try:
                    # Aguardar conclusão com timeout
                    codigo_saida = processo.wait(timeout=timeout)
                    
                finally:
                    # Remover processo da lista de ativos
                    with self.lock:
                        self.processos_ativos.pop(nome_ferramenta, None)
            
            tempo_execucao = time.time() - inicio
            
            # Ler saídas
            stdout_content = ""
            stderr_content = ""
            
            if arquivo_stdout.exists():
                with open(arquivo_stdout, 'r', encoding='utf-8') as f:
                    stdout_content = f.read()
            
            if arquivo_stderr.exists():
                with open(arquivo_stderr, 'r', encoding='utf-8') as f:
                    stderr_content = f.read()
            
            # Determinar sucesso
            sucesso = codigo_saida == 0
            
            if not sucesso:
                self.logger.log_system(f"Ferramenta {nome_ferramenta} terminou com código {codigo_saida}", "warning", tool=nome_ferramenta)
            
            return {
                "sucesso": sucesso,
                "codigo_saida": codigo_saida,
                "tempo_execucao": tempo_execucao,
                "stdout": stdout_content,
                "stderr": stderr_content,
                "arquivo_stdout": str(arquivo_stdout),
                "arquivo_stderr": str(arquivo_stderr),
                "arquivo_saida": str(arquivo_saida)
            }
            
        except subprocess.TimeoutExpired:
            self.logger.log_error("tool_timeout", f"Timeout na execução de {nome_ferramenta}", tool_name=nome_ferramenta)
            
            # Terminar processo
            with self.lock:
                processo = self.processos_ativos.get(nome_ferramenta)
                if processo:
                    processo.terminate()
                    try:
                        processo.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        processo.kill()
                    self.processos_ativos.pop(nome_ferramenta, None)
            
            return {
                "sucesso": False,
                "erro": "Timeout na execução",
                "tempo_execucao": timeout
            }
            
        except Exception as e:
            self.logger.log_error("tool_execution", f"Erro na execução de {nome_ferramenta}: {str(e)}", tool_name=nome_ferramenta, exception=e)
            return {
                "sucesso": False,
                "erro": str(e),
                "tempo_execucao": 0
            }
    
    def _processar_saida_ferramenta(self, nome_ferramenta, config_ferramenta, arquivo_saida, stdout):
        """
        Processa a saída de uma ferramenta usando o parser apropriado
        
        Args:
            nome_ferramenta (str): Nome da ferramenta
            config_ferramenta (dict): Configuração da ferramenta
            arquivo_saida (str): Caminho do arquivo de saída
            stdout (str): Saída padrão da ferramenta
        
        Returns:
            dict: Dados processados da saída
        """
        try:
            parser_type = config_ferramenta.get("output_parser", "generic")
            
            # Obter parser apropriado
            parser = self.output_parser_factory.obter_parser(parser_type)
            
            if not parser:
                self.logger.log_system(f"Parser {parser_type} não encontrado, usando parser genérico", "warning")
                parser = self.output_parser_factory.obter_parser("generic")
            
            # Processar saída
            dados_processados = parser.processar(
                arquivo_saida=arquivo_saida,
                stdout=stdout,
                ferramenta=nome_ferramenta
            )
            
            return dados_processados
            
        except Exception as e:
            self.logger.log_error("output_processing", f"Erro ao processar saída de {nome_ferramenta}: {str(e)}", tool_name=nome_ferramenta, exception=e)
            return {"erro_processamento": str(e)}
    
    def parar_todas_ferramentas(self):
        """
        Para todas as ferramentas em execução
        """
        with self.lock:
            for nome_ferramenta, processo in self.processos_ativos.items():
                try:
                    self.logger.log_system(f"Parando ferramenta: {nome_ferramenta}", "info", tool=nome_ferramenta)
                    processo.terminate()
                    
                    # Aguardar término gracioso
                    try:
                        processo.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        # Forçar término
                        processo.kill()
                        processo.wait()
                    
                except Exception as e:
                    self.logger.log_error("tool_stop", f"Erro ao parar {nome_ferramenta}: {str(e)}", tool_name=nome_ferramenta, exception=e)
            
            self.processos_ativos.clear()
    
    def obter_status_ferramentas(self):
        """
        Obtém o status de todas as ferramentas em execução
        
        Returns:
            dict: Status das ferramentas ativas
        """
        with self.lock:
            status = {}
            for nome_ferramenta, processo in self.processos_ativos.items():
                status[nome_ferramenta] = {
                    "pid": processo.pid,
                    "rodando": processo.poll() is None
                }
            return status
    
    def verificar_ferramenta_instalada(self, nome_ferramenta):
        """
        Verifica se uma ferramenta está instalada e funcional
        
        Args:
            nome_ferramenta (str): Nome da ferramenta
        
        Returns:
            bool: True se a ferramenta está instalada e funcional
        """
        try:
            config_ferramenta = self._encontrar_config_ferramenta(nome_ferramenta)
            
            if not config_ferramenta:
                return False
            
            caminho = config_ferramenta.get("path", "")
            
            # Verificar se o caminho existe
            if os.path.exists(caminho):
                return True
            
            # Verificar se está no PATH do sistema
            if shutil.which(nome_ferramenta):
                return True
            
            return False
            
        except Exception as e:
            self.logger.log_error("installation_check", f"Erro ao verificar instalação de {nome_ferramenta}: {str(e)}", tool_name=nome_ferramenta, exception=e)
            return False

    def instalar_ferramenta(self, nome_ferramenta):
        """
        Instala uma ferramenta a partir de um repositório Git.
        """
        config_ferramenta = self._encontrar_config_ferramenta(nome_ferramenta)
        if not config_ferramenta:
            return {"sucesso": False, "erro": f"Ferramenta {nome_ferramenta} não encontrada."}

        repo_url = config_ferramenta.get("repository")
        if not repo_url:
            return {"sucesso": False, "erro": f"URL do repositório não definida para {nome_ferramenta}."}

        install_path = Path(config_ferramenta.get("path"))
        if install_path.exists():
            return {"sucesso": True, "mensagem": f"{nome_ferramenta} já parece estar instalado em {install_path}."}

        install_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            self.logger.log_system(f"Clonando {nome_ferramenta} de {repo_url}...", "info")
            subprocess.run(["git", "clone", repo_url, str(install_path)], check=True)
            
            # Instalar dependências se houver
            requirements_file = install_path / "requirements.txt"
            if requirements_file.exists():
                self.logger.log_system(f"Instalando dependências para {nome_ferramenta}...", "info")
                subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], check=True)

            self.logger.log_system(f"{nome_ferramenta} instalado com sucesso.", "info")
            return {"sucesso": True, "mensagem": f"{nome_ferramenta} instalado com sucesso."}
        except subprocess.CalledProcessError as e:
            self.logger.log_error("tool_installation", f"Falha ao instalar {nome_ferramenta}: {e}", tool_name=nome_ferramenta)
            return {"sucesso": False, "erro": f"Falha ao instalar {nome_ferramenta}."}
        except Exception as e:
            self.logger.log_error("tool_installation", f"Erro inesperado ao instalar {nome_ferramenta}: {e}", tool_name=nome_ferramenta)
            return {"sucesso": False, "erro": f"Erro inesperado: {e}"}

    def atualizar_ferramenta(self, nome_ferramenta):
        """
        Atualiza uma ferramenta a partir de seu repositório Git.
        """
        config_ferramenta = self._encontrar_config_ferramenta(nome_ferramenta)
        if not config_ferramenta:
            return {"sucesso": False, "erro": f"Ferramenta {nome_ferramenta} não encontrada."}

        tool_path = Path(config_ferramenta.get("path"))
        if not tool_path.exists() or not (tool_path / ".git").exists():
            return {"sucesso": False, "erro": f"{nome_ferramenta} não é um repositório Git válido."}

        try:
            self.logger.log_system(f"Atualizando {nome_ferramenta}...", "info")
            subprocess.run(["git", "-C", str(tool_path), "pull"], check=True)
            self.logger.log_system(f"{nome_ferramenta} atualizado com sucesso.", "info")
            return {"sucesso": True, "mensagem": f"{nome_ferramenta} atualizado com sucesso."}
        except subprocess.CalledProcessError as e:
            self.logger.log_error("tool_update", f"Falha ao atualizar {nome_ferramenta}: {e}", tool_name=nome_ferramenta)
            return {"sucesso": False, "erro": f"Falha ao atualizar {nome_ferramenta}."}

    def testar_ferramenta(self, nome_ferramenta):
        """
        Testa se uma ferramenta está funcionando executando um comando de ajuda.
        """
        config_ferramenta = self._encontrar_config_ferramenta(nome_ferramenta)
        if not config_ferramenta:
            return {"sucesso": False, "erro": f"Ferramenta {nome_ferramenta} não encontrada."}

        test_command = config_ferramenta.get("test_command")
        if not test_command:
            return {"sucesso": False, "erro": f"Comando de teste não definido para {nome_ferramenta}."}
        
        try:
            self.logger.log_system(f"Testando {nome_ferramenta}...", "info")
            # Usamos o caminho do executável da ferramenta que pode ser diferente do path
            executable_path = config_ferramenta.get("path")
            command_to_run = test_command.replace("{executable}", executable_path)
            
            result = subprocess.run(command_to_run.split(), check=True, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                self.logger.log_system(f"Teste de {nome_ferramenta} bem-sucedido.", "info")
                return {"sucesso": True, "mensagem": "Teste bem-sucedido.", "output": result.stdout}
            else:
                self.logger.log_error("tool_test", f"Teste de {nome_ferramenta} falhou com código {result.returncode}", tool_name=nome_ferramenta)
                return {"sucesso": False, "erro": f"Teste falhou com código {result.returncode}", "output": result.stderr}

        except FileNotFoundError:
            self.logger.log_error("tool_test", f"Executável da ferramenta {nome_ferramenta} não encontrado.", tool_name=nome_ferramenta)
            return {"sucesso": False, "erro": "Executável não encontrado."}
        except subprocess.TimeoutExpired:
            self.logger.log_error("tool_test", f"Timeout ao testar {nome_ferramenta}", tool_name=nome_ferramenta)
            return {"sucesso": False, "erro": "Timeout durante o teste."}
        except subprocess.CalledProcessError as e:
            self.logger.log_error("tool_test", f"Erro ao testar {nome_ferramenta}: {e.stderr}", tool_name=nome_ferramenta)
            return {"sucesso": False, "erro": f"Comando de teste falhou: {e.stderr}"}
        except Exception as e:
            self.logger.log_error("tool_test", f"Erro inesperado ao testar {nome_ferramenta}: {e}", tool_name=nome_ferramenta)
            return {"sucesso": False, "erro": f"Erro inesperado: {e}"}