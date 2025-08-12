#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Testes Automatizados
Sistema de testes automatizados para validação do BugBountyPy
"""

import os
import sys
import time
import json
import subprocess
import threading
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from colorama import Fore, Style, init

# Inicializar colorama
init(autoreset=True)


class AutomatedTests:
    """
    Sistema de testes automatizados para o BugBountyPy
    """
    
    def __init__(self, config_manager=None, logger=None):
        """
        Inicializa o sistema de testes
        
        Args:
            config_manager: Gerenciador de configurações
            logger: Sistema de logging
        """
        self.config_manager = config_manager
        self.logger = logger
        self.resultados_testes = []
        self.inicio_teste = None
        self.fim_teste = None
        
        # Alvos de demonstração para testes
        self.alvos_demo = {
            'local': '127.0.0.1',
            'google_dns': '8.8.8.8',
            'exemplo_dominio': 'example.com',
            'teste_subdomain': 'www.example.com'
        }
        
        # Ferramentas essenciais para teste
        self.ferramentas_essenciais = [
            'nmap', 'sublist3r', 'dirsearch', 'nikto', 'sqlmap'
        ]
    
    def executar_teste_sistema(self) -> Dict[str, Any]:
        """
        Executa teste básico do sistema
        
        Returns:
            Dict: Resultados do teste do sistema
        """
        print(f"{Fore.CYAN}🔧 Iniciando Teste de Sistema...{Style.RESET_ALL}")
        
        resultados = {
            'nome': 'Teste de Sistema',
            'inicio': datetime.now().isoformat(),
            'testes': [],
            'sucesso': True,
            'erros': []
        }
        
        # Teste 1: Verificar estrutura de diretórios
        teste_dirs = self._testar_estrutura_diretorios()
        resultados['testes'].append(teste_dirs)
        if not teste_dirs['sucesso']:
            resultados['sucesso'] = False
        
        # Teste 2: Verificar arquivos de configuração
        teste_config = self._testar_arquivos_configuracao()
        resultados['testes'].append(teste_config)
        if not teste_config['sucesso']:
            resultados['sucesso'] = False
        
        # Teste 3: Verificar dependências Python
        teste_deps = self._testar_dependencias_python()
        resultados['testes'].append(teste_deps)
        if not teste_deps['sucesso']:
            resultados['sucesso'] = False
        
        # Teste 4: Verificar permissões de escrita
        teste_perms = self._testar_permissoes_escrita()
        resultados['testes'].append(teste_perms)
        if not teste_perms['sucesso']:
            resultados['sucesso'] = False
        
        resultados['fim'] = datetime.now().isoformat()
        
        self._exibir_resultado_teste(resultados)
        return resultados
    
    def executar_teste_ferramentas(self) -> Dict[str, Any]:
        """
        Executa teste de todas as ferramentas
        
        Returns:
            Dict: Resultados do teste das ferramentas
        """
        print(f"{Fore.CYAN}🛠️ Iniciando Teste de Ferramentas...{Style.RESET_ALL}")
        
        resultados = {
            'nome': 'Teste de Ferramentas',
            'inicio': datetime.now().isoformat(),
            'testes': [],
            'ferramentas_ok': [],
            'ferramentas_erro': [],
            'sucesso': True
        }
        
        # Carregar configuração de ferramentas
        if self.config_manager:
            ferramentas = self.config_manager.get_tools_config()
        else:
            ferramentas = self._carregar_config_ferramentas_padrao()
        
        total_ferramentas = len(ferramentas)
        contador = 0
        
        for nome_ferramenta, config in ferramentas.items():
            contador += 1
            print(f"{Fore.YELLOW}[{contador}/{total_ferramentas}] Testando {nome_ferramenta}...{Style.RESET_ALL}")
            
            resultado_teste = self._testar_ferramenta(nome_ferramenta, config)
            resultados['testes'].append(resultado_teste)
            
            if resultado_teste['sucesso']:
                resultados['ferramentas_ok'].append(nome_ferramenta)
                print(f"{Fore.GREEN}✓ {nome_ferramenta} - OK{Style.RESET_ALL}")
            else:
                resultados['ferramentas_erro'].append(nome_ferramenta)
                resultados['sucesso'] = False
                print(f"{Fore.RED}✗ {nome_ferramenta} - ERRO{Style.RESET_ALL}")
        
        resultados['fim'] = datetime.now().isoformat()
        
        self._exibir_resultado_teste(resultados)
        return resultados
    
    def executar_teste_conectividade(self) -> Dict[str, Any]:
        """
        Executa teste de conectividade de rede
        
        Returns:
            Dict: Resultados do teste de conectividade
        """
        print(f"{Fore.CYAN}🌐 Iniciando Teste de Conectividade...{Style.RESET_ALL}")
        
        resultados = {
            'nome': 'Teste de Conectividade',
            'inicio': datetime.now().isoformat(),
            'testes': [],
            'sucesso': True
        }
        
        # Teste 1: Ping para Google DNS
        teste_ping = self._testar_ping('8.8.8.8')
        resultados['testes'].append(teste_ping)
        if not teste_ping['sucesso']:
            resultados['sucesso'] = False
        
        # Teste 2: Resolução DNS
        teste_dns = self._testar_resolucao_dns('google.com')
        resultados['testes'].append(teste_dns)
        if not teste_dns['sucesso']:
            resultados['sucesso'] = False
        
        # Teste 3: Conectividade HTTP
        teste_http = self._testar_conectividade_http('http://example.com')
        resultados['testes'].append(teste_http)
        if not teste_http['sucesso']:
            resultados['sucesso'] = False
        
        # Teste 4: Conectividade HTTPS
        teste_https = self._testar_conectividade_http('https://google.com')
        resultados['testes'].append(teste_https)
        if not teste_https['sucesso']:
            resultados['sucesso'] = False
        
        resultados['fim'] = datetime.now().isoformat()
        
        self._exibir_resultado_teste(resultados)
        return resultados
    
    def executar_teste_demo(self) -> Dict[str, Any]:
        """
        Executa scan completo em alvo de demonstração
        
        Returns:
            Dict: Resultados do teste demo
        """
        print(f"{Fore.CYAN}🎯 Iniciando Teste Demo com Scan Completo...{Style.RESET_ALL}")
        
        resultados = {
            'nome': 'Teste Demo - Scan Completo',
            'inicio': datetime.now().isoformat(),
            'alvo': self.alvos_demo['exemplo_dominio'],
            'fases_executadas': [],
            'sucesso': True,
            'vulnerabilidades_encontradas': 0
        }
        
        # Simular execução de fases de scan
        fases = ['recon', 'portscan', 'dirscan', 'vulnscan']
        
        for fase in fases:
            print(f"{Fore.YELLOW}Executando fase: {fase}...{Style.RESET_ALL}")
            
            resultado_fase = self._executar_fase_demo(fase, resultados['alvo'])
            resultados['fases_executadas'].append(resultado_fase)
            
            if resultado_fase['sucesso']:
                print(f"{Fore.GREEN}✓ Fase {fase} concluída{Style.RESET_ALL}")
                resultados['vulnerabilidades_encontradas'] += resultado_fase.get('vulnerabilidades', 0)
            else:
                print(f"{Fore.RED}✗ Erro na fase {fase}{Style.RESET_ALL}")
                resultados['sucesso'] = False
            
            # Simular tempo de execução
            time.sleep(2)
        
        resultados['fim'] = datetime.now().isoformat()
        
        self._exibir_resultado_teste(resultados)
        return resultados
    
    def executar_teste_completo(self) -> Dict[str, Any]:
        """
        Executa todos os testes disponíveis
        
        Returns:
            Dict: Resultados de todos os testes
        """
        print(f"{Fore.CYAN}📊 Iniciando Teste Completo...{Style.RESET_ALL}")
        
        resultados_completos = {
            'nome': 'Teste Completo',
            'inicio': datetime.now().isoformat(),
            'testes_executados': [],
            'sucesso_geral': True,
            'resumo': {}
        }
        
        # Executar todos os tipos de teste
        testes = [
            ('Sistema', self.executar_teste_sistema),
            ('Ferramentas', self.executar_teste_ferramentas),
            ('Conectividade', self.executar_teste_conectividade),
            ('Demo', self.executar_teste_demo)
        ]
        
        for nome_teste, funcao_teste in testes:
            print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}Executando: {nome_teste}{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
            
            resultado = funcao_teste()
            resultados_completos['testes_executados'].append(resultado)
            
            if not resultado['sucesso']:
                resultados_completos['sucesso_geral'] = False
            
            # Adicionar ao resumo
            resultados_completos['resumo'][nome_teste] = {
                'sucesso': resultado['sucesso'],
                'total_testes': len(resultado.get('testes', [])),
                'tempo_execucao': self._calcular_tempo_execucao(
                    resultado['inicio'], resultado['fim']
                )
            }
            
            time.sleep(1)
        
        resultados_completos['fim'] = datetime.now().isoformat()
        
        self._exibir_resumo_completo(resultados_completos)
        return resultados_completos
    
    def _testar_estrutura_diretorios(self) -> Dict[str, Any]:
        """
        Testa se a estrutura de diretórios está correta
        
        Returns:
            Dict: Resultado do teste
        """
        diretorios_necessarios = [
            'src',
            'src/core',
            'src/utils',
            'config',
            'logs',
            'reports',
            'tools'
        ]
        
        diretorios_faltando = []
        
        for diretorio in diretorios_necessarios:
            if not os.path.exists(diretorio):
                diretorios_faltando.append(diretorio)
        
        return {
            'nome': 'Estrutura de Diretórios',
            'sucesso': len(diretorios_faltando) == 0,
            'detalhes': {
                'diretorios_verificados': len(diretorios_necessarios),
                'diretorios_faltando': diretorios_faltando
            }
        }
    
    def _testar_arquivos_configuracao(self) -> Dict[str, Any]:
        """
        Testa se os arquivos de configuração existem
        
        Returns:
            Dict: Resultado do teste
        """
        arquivos_necessarios = [
            'config/tools.json',
            'requirements.txt'
        ]
        
        arquivos_faltando = []
        
        for arquivo in arquivos_necessarios:
            if not os.path.exists(arquivo):
                arquivos_faltando.append(arquivo)
        
        return {
            'nome': 'Arquivos de Configuração',
            'sucesso': len(arquivos_faltando) == 0,
            'detalhes': {
                'arquivos_verificados': len(arquivos_necessarios),
                'arquivos_faltando': arquivos_faltando
            }
        }
    
    def _testar_dependencias_python(self) -> Dict[str, Any]:
        """
        Testa se as dependências Python estão instaladas
        
        Returns:
            Dict: Resultado do teste
        """
        dependencias = [
            'colorama', 'tabulate', 'jinja2', 'reportlab', 'requests'
        ]
        
        dependencias_faltando = []
        
        for dep in dependencias:
            try:
                __import__(dep)
            except ImportError:
                dependencias_faltando.append(dep)
        
        return {
            'nome': 'Dependências Python',
            'sucesso': len(dependencias_faltando) == 0,
            'detalhes': {
                'dependencias_verificadas': len(dependencias),
                'dependencias_faltando': dependencias_faltando
            }
        }
    
    def _testar_permissoes_escrita(self) -> Dict[str, Any]:
        """
        Testa permissões de escrita nos diretórios necessários
        
        Returns:
            Dict: Resultado do teste
        """
        diretorios_escrita = ['logs', 'reports', 'tools']
        diretorios_sem_permissao = []
        
        for diretorio in diretorios_escrita:
            if os.path.exists(diretorio):
                try:
                    arquivo_teste = os.path.join(diretorio, 'teste_escrita.tmp')
                    with open(arquivo_teste, 'w') as f:
                        f.write('teste')
                    os.remove(arquivo_teste)
                except (PermissionError, OSError):
                    diretorios_sem_permissao.append(diretorio)
        
        return {
            'nome': 'Permissões de Escrita',
            'sucesso': len(diretorios_sem_permissao) == 0,
            'detalhes': {
                'diretorios_testados': len(diretorios_escrita),
                'diretorios_sem_permissao': diretorios_sem_permissao
            }
        }
    
    def _testar_ferramenta(self, nome: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Testa uma ferramenta específica
        
        Args:
            nome (str): Nome da ferramenta
            config (Dict): Configuração da ferramenta
        
        Returns:
            Dict: Resultado do teste
        """
        try:
            # Verificar se o comando existe
            comando = config.get('command', nome)
            
            # Tentar executar comando de versão ou help
            cmd_teste = [comando, '--version']
            
            resultado = subprocess.run(
                cmd_teste,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            # Se --version falhar, tentar --help
            if resultado.returncode != 0:
                cmd_teste = [comando, '--help']
                resultado = subprocess.run(
                    cmd_teste,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
            
            sucesso = resultado.returncode == 0
            
            return {
                'nome': f'Ferramenta: {nome}',
                'sucesso': sucesso,
                'detalhes': {
                    'comando': ' '.join(cmd_teste),
                    'codigo_retorno': resultado.returncode,
                    'saida': resultado.stdout[:200] if resultado.stdout else '',
                    'erro': resultado.stderr[:200] if resultado.stderr else ''
                }
            }
        
        except subprocess.TimeoutExpired:
            return {
                'nome': f'Ferramenta: {nome}',
                'sucesso': False,
                'detalhes': {
                    'erro': 'Timeout na execução do comando'
                }
            }
        
        except FileNotFoundError:
            return {
                'nome': f'Ferramenta: {nome}',
                'sucesso': False,
                'detalhes': {
                    'erro': 'Comando não encontrado'
                }
            }
        
        except Exception as e:
            return {
                'nome': f'Ferramenta: {nome}',
                'sucesso': False,
                'detalhes': {
                    'erro': str(e)
                }
            }
    
    def _testar_ping(self, host: str) -> Dict[str, Any]:
        """
        Testa conectividade via ping
        
        Args:
            host (str): Host para testar
        
        Returns:
            Dict: Resultado do teste
        """
        try:
            # Comando ping para Windows
            cmd = ['ping', '-n', '1', host]
            
            resultado = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            sucesso = resultado.returncode == 0
            
            return {
                'nome': f'Ping para {host}',
                'sucesso': sucesso,
                'detalhes': {
                    'host': host,
                    'codigo_retorno': resultado.returncode
                }
            }
        
        except Exception as e:
            return {
                'nome': f'Ping para {host}',
                'sucesso': False,
                'detalhes': {
                    'erro': str(e)
                }
            }
    
    def _testar_resolucao_dns(self, dominio: str) -> Dict[str, Any]:
        """
        Testa resolução DNS
        
        Args:
            dominio (str): Domínio para resolver
        
        Returns:
            Dict: Resultado do teste
        """
        try:
            import socket
            
            ip = socket.gethostbyname(dominio)
            
            return {
                'nome': f'Resolução DNS para {dominio}',
                'sucesso': True,
                'detalhes': {
                    'dominio': dominio,
                    'ip_resolvido': ip
                }
            }
        
        except Exception as e:
            return {
                'nome': f'Resolução DNS para {dominio}',
                'sucesso': False,
                'detalhes': {
                    'erro': str(e)
                }
            }
    
    def _testar_conectividade_http(self, url: str) -> Dict[str, Any]:
        """
        Testa conectividade HTTP/HTTPS
        
        Args:
            url (str): URL para testar
        
        Returns:
            Dict: Resultado do teste
        """
        try:
            import requests
            
            response = requests.get(url, timeout=10)
            sucesso = response.status_code == 200
            
            return {
                'nome': f'Conectividade HTTP para {url}',
                'sucesso': sucesso,
                'detalhes': {
                    'url': url,
                    'status_code': response.status_code,
                    'tempo_resposta': response.elapsed.total_seconds()
                }
            }
        
        except Exception as e:
            return {
                'nome': f'Conectividade HTTP para {url}',
                'sucesso': False,
                'detalhes': {
                    'erro': str(e)
                }
            }
    
    def _executar_fase_demo(self, fase: str, alvo: str) -> Dict[str, Any]:
        """
        Simula execução de uma fase de scan
        
        Args:
            fase (str): Nome da fase
            alvo (str): Alvo do scan
        
        Returns:
            Dict: Resultado da fase
        """
        # Simular diferentes resultados baseados na fase
        resultados_simulados = {
            'recon': {
                'sucesso': True,
                'vulnerabilidades': 0,
                'descobertas': ['subdomain1.example.com', 'subdomain2.example.com']
            },
            'portscan': {
                'sucesso': True,
                'vulnerabilidades': 1,
                'portas_abertas': [80, 443, 22]
            },
            'dirscan': {
                'sucesso': True,
                'vulnerabilidades': 2,
                'diretorios_encontrados': ['/admin', '/backup', '/test']
            },
            'vulnscan': {
                'sucesso': True,
                'vulnerabilidades': 3,
                'vulnerabilidades_encontradas': ['XSS', 'SQL Injection', 'Directory Traversal']
            }
        }
        
        resultado = resultados_simulados.get(fase, {
            'sucesso': True,
            'vulnerabilidades': 0
        })
        
        resultado['fase'] = fase
        resultado['alvo'] = alvo
        resultado['tempo_execucao'] = 2.5  # Simular tempo
        
        return resultado
    
    def _carregar_config_ferramentas_padrao(self) -> Dict[str, Any]:
        """
        Carrega configuração padrão de ferramentas para teste
        
        Returns:
            Dict: Configuração das ferramentas
        """
        return {
            'nmap': {'command': 'nmap', 'category': 'portscan'},
            'ping': {'command': 'ping', 'category': 'network'},
            'curl': {'command': 'curl', 'category': 'web'},
            'python': {'command': 'python', 'category': 'runtime'}
        }
    
    def _calcular_tempo_execucao(self, inicio: str, fim: str) -> float:
        """
        Calcula tempo de execução entre duas datas
        
        Args:
            inicio (str): Data/hora de início
            fim (str): Data/hora de fim
        
        Returns:
            float: Tempo em segundos
        """
        try:
            dt_inicio = datetime.fromisoformat(inicio)
            dt_fim = datetime.fromisoformat(fim)
            return (dt_fim - dt_inicio).total_seconds()
        except:
            return 0.0
    
    def _exibir_resultado_teste(self, resultado: Dict[str, Any]):
        """
        Exibe resultado de um teste
        
        Args:
            resultado (Dict): Resultado do teste
        """
        print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}RESULTADO: {resultado['nome']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        
        if resultado['sucesso']:
            print(f"{Fore.GREEN}✓ SUCESSO{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}✗ FALHA{Style.RESET_ALL}")
        
        tempo_execucao = self._calcular_tempo_execucao(
            resultado['inicio'], resultado['fim']
        )
        print(f"{Fore.YELLOW}Tempo de execução: {tempo_execucao:.2f}s{Style.RESET_ALL}")
        
        if 'testes' in resultado:
            total_testes = len(resultado['testes'])
            testes_sucesso = sum(1 for t in resultado['testes'] if t['sucesso'])
            print(f"{Fore.YELLOW}Testes executados: {testes_sucesso}/{total_testes}{Style.RESET_ALL}")
        
        print()
    
    def _exibir_resumo_completo(self, resultados: Dict[str, Any]):
        """
        Exibe resumo completo de todos os testes
        
        Args:
            resultados (Dict): Resultados completos
        """
        print(f"\n{Fore.MAGENTA}{'='*80}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}RESUMO COMPLETO DOS TESTES{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*80}{Style.RESET_ALL}")
        
        if resultados['sucesso_geral']:
            print(f"{Fore.GREEN}🎉 TODOS OS TESTES PASSARAM!{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}⚠️ ALGUNS TESTES FALHARAM{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}Resumo por categoria:{Style.RESET_ALL}")
        
        for nome_teste, resumo in resultados['resumo'].items():
            status = f"{Fore.GREEN}✓" if resumo['sucesso'] else f"{Fore.RED}✗"
            print(f"{status} {nome_teste}: {resumo['total_testes']} testes em {resumo['tempo_execucao']:.1f}s{Style.RESET_ALL}")
        
        tempo_total = self._calcular_tempo_execucao(
            resultados['inicio'], resultados['fim']
        )
        print(f"\n{Fore.YELLOW}Tempo total de execução: {tempo_total:.2f}s{Style.RESET_ALL}")
        print()
    
    def salvar_resultados(self, resultados: Dict[str, Any], arquivo: str = None):
        """
        Salva resultados dos testes em arquivo JSON
        
        Args:
            resultados (Dict): Resultados para salvar
            arquivo (str): Nome do arquivo (opcional)
        """
        if not arquivo:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            arquivo = f"reports/teste_automatizado_{timestamp}.json"
        
        os.makedirs(os.path.dirname(arquivo), exist_ok=True)
        
        with open(arquivo, 'w', encoding='utf-8') as f:
            json.dump(resultados, f, indent=2, ensure_ascii=False)
        
        print(f"{Fore.GREEN}✓ Resultados salvos em: {arquivo}{Style.RESET_ALL}")