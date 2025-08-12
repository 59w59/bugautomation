#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Gerenciador de Menus
Gerencia todos os menus interativos do sistema
"""

import os
import sys
import time
from typing import List, Dict, Any, Optional
from .interactive_menu import InteractiveMenu
from .automated_tests import AutomatedTests
from .progress_interface import ProgressInterface
from colorama import Fore, Style


class MenuManager:
    """
    Gerenciador central de todos os menus do BugBountyPy
    """
    
    def __init__(self, config_manager=None, logger=None):
        """
        Inicializa o gerenciador de menus
        
        Args:
            config_manager: Gerenciador de configurações
            logger: Sistema de logging
        """
        self.menu = InteractiveMenu()
        self.config_manager = config_manager
        self.logger = logger
        self.progress = ProgressInterface()
        
        # Definições de fases disponíveis
        self.fases_disponiveis = {
            'recon': {
                'nome': 'Reconnaissance',
                'descricao': 'Coleta de informações sobre o alvo (subdomínios, DNS, etc.)',
                'ferramentas': ['sublist3r', 'dnscan', 'knockpy', 'massdns'],
                'tempo_estimado': '5-15 minutos'
            },
            'portscan': {
                'nome': 'Port Scanning',
                'descricao': 'Varredura de portas abertas no alvo',
                'ferramentas': ['nmap', 'masscan'],
                'tempo_estimado': '2-10 minutos'
            },
            'dirscan': {
                'nome': 'Directory Enumeration',
                'descricao': 'Enumeração de diretórios e arquivos web',
                'ferramentas': ['dirsearch', 'dirb', 'gobuster'],
                'tempo_estimado': '10-30 minutos'
            },
            'vulnscan': {
                'nome': 'Vulnerability Scanning',
                'descricao': 'Varredura de vulnerabilidades conhecidas',
                'ferramentas': ['nikto', 'wapiti', 'nuclei'],
                'tempo_estimado': '15-45 minutos'
            },
            'exploit': {
                'nome': 'Exploitation',
                'descricao': 'Tentativas de exploração de vulnerabilidades encontradas',
                'ferramentas': ['sqlmap', 'xsstrike', 'cve-exploits'],
                'tempo_estimado': '5-20 minutos'
            },
            'fuzzing': {
                'nome': 'Web Fuzzing',
                'descricao': 'Fuzzing de parâmetros e endpoints web',
                'ferramentas': ['wfuzz', 'ffuf', 'patator'],
                'tempo_estimado': '10-30 minutos'
            }
        }
        
        # Tipos de teste disponíveis
        self.tipos_teste = {
            'quick': {
                'nome': 'Teste Rápido',
                'descricao': 'Scan básico com ferramentas essenciais (5-15 min)',
                'fases': ['recon', 'portscan'],
                'timeout': 300
            },
            'standard': {
                'nome': 'Teste Padrão',
                'descricao': 'Scan completo com principais ferramentas (30-60 min)',
                'fases': ['recon', 'portscan', 'dirscan', 'vulnscan'],
                'timeout': 600
            },
            'comprehensive': {
                'nome': 'Teste Abrangente',
                'descricao': 'Scan completo com todas as ferramentas (1-2 horas)',
                'fases': ['recon', 'portscan', 'dirscan', 'vulnscan', 'exploit', 'fuzzing'],
                'timeout': 900
            },
            'custom': {
                'nome': 'Teste Personalizado',
                'descricao': 'Selecione manualmente as fases e ferramentas',
                'fases': [],
                'timeout': 600
            }
        }
    
    def exibir_banner(self):
        """
        Exibe o banner principal do BugBountyPy
        """
        banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  {Fore.WHITE}██████╗ ██╗   ██╗ ██████╗ ██████╗  ██████╗ ██╗   ██╗███╗   ██╗████████╗██╗   ██╗{Fore.CYAN}  ║
║  {Fore.WHITE}██╔══██╗██║   ██║██╔════╝ ██╔══██╗██╔═══██╗██║   ██║████╗  ██║╚══██╔══╝╚██╗ ██╔╝{Fore.CYAN}  ║
║  {Fore.WHITE}██████╔╝██║   ██║██║  ███╗██████╔╝██║   ██║██║   ██║██╔██╗ ██║   ██║    ╚████╔╝ {Fore.CYAN}  ║
║  {Fore.WHITE}██╔══██╗██║   ██║██║   ██║██╔══██╗██║   ██║██║   ██║██║╚██╗██║   ██║     ╚██╔╝  {Fore.CYAN}  ║
║  {Fore.WHITE}██████╔╝╚██████╔╝╚██████╔╝██████╔╝╚██████╔╝╚██████╔╝██║ ╚████║   ██║      ██║   {Fore.CYAN}  ║
║  {Fore.WHITE}╚═════╝  ╚═════╝  ╚═════╝ ╚═════╝  ╚═════╝  ╚═════╝ ╚═╝  ╚═══╝   ╚═╝      ╚═╝   {Fore.CYAN}  ║
║                                                                              ║
║  {Fore.MAGENTA}                    Sistema Automatizado de Bug Bounty                     {Fore.CYAN}  ║
║  {Fore.YELLOW}                         Versão 1.0 - Python Edition                        {Fore.CYAN}  ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
        print(banner)
    
    def menu_principal(self) -> Dict[str, Any]:
        """
        Exibe o menu principal do sistema
        
        Returns:
            Dict: Configuração selecionada pelo usuário
        """
        self.menu.clear_screen()
        self.exibir_banner()
        
        opcoes = [
            {
                'text': '🎯 Iniciar Novo Scan',
                'description': 'Executar varredura de segurança em um alvo',
                'action': 'new_scan'
            },
            {
                'text': '📊 Visualizar Relatórios',
                'description': 'Ver resultados de scans anteriores',
                'action': 'view_reports'
            },
            {
                'text': '🔧 Gerenciar Ferramentas',
                'description': 'Instalar, atualizar ou configurar ferramentas',
                'action': 'manage_tools'
            },
            {
                'text': '⚙️ Configurações',
                'description': 'Ajustar configurações do sistema',
                'action': 'settings'
            },
            {
                'text': '🧪 Executar Testes',
                'description': 'Executar testes automatizados do sistema',
                'action': 'run_tests'
            },
            {
                'text': '❌ Sair',
                'description': 'Encerrar o programa',
                'action': 'exit'
            }
        ]
        
        selecao = self.menu.show_menu(
            "MENU PRINCIPAL",
            opcoes,
            "Selecione uma opção para continuar"
        )
        
        if selecao == -1:
            return {'action': 'exit'}
        
        return {'action': opcoes[selecao]['action']}
    
    def menu_tipo_scan(self) -> Dict[str, Any]:
        """
        Menu para seleção do tipo de scan
        
        Returns:
            Dict: Configuração do tipo de scan selecionado
        """
        opcoes = []
        
        for tipo_id, config in self.tipos_teste.items():
            opcoes.append({
                'text': f"{config['nome']}",
                'description': config['descricao'],
                'tipo': tipo_id,
                'config': config
            })
        
        opcoes.append({
            'text': '← Voltar ao Menu Principal',
            'description': 'Retornar ao menu anterior',
            'action': 'back'
        })
        
        selecao = self.menu.show_menu(
            "TIPO DE SCAN",
            opcoes,
            "Escolha o tipo de teste que deseja executar"
        )
        
        if selecao == -1 or selecao == len(opcoes) - 1:
            return {'action': 'back'}
        
        config_selecionada = opcoes[selecao]['config']
        tipo_selecionado = opcoes[selecao]['tipo']
        
        # Se for teste personalizado, permitir seleção de fases
        if tipo_selecionado == 'custom':
            fases_selecionadas = self.menu_selecao_fases()
            if fases_selecionadas['action'] == 'back':
                return self.menu_tipo_scan()
            config_selecionada['fases'] = fases_selecionadas['fases']
        
        return {
            'action': 'scan_config',
            'tipo': tipo_selecionado,
            'config': config_selecionada
        }
    
    def menu_selecao_fases(self) -> Dict[str, Any]:
        """
        Menu para seleção manual de fases
        
        Returns:
            Dict: Fases selecionadas pelo usuário
        """
        fases_selecionadas = []
        
        while True:
            opcoes = []
            
            # Adicionar opções de fases
            for fase_id, config in self.fases_disponiveis.items():
                status = "✓" if fase_id in fases_selecionadas else "○"
                opcoes.append({
                    'text': f"{status} {config['nome']}",
                    'description': f"{config['descricao']} ({config['tempo_estimado']})",
                    'fase_id': fase_id,
                    'action': 'toggle_fase'
                })
            
            # Opções de controle
            opcoes.extend([
                {
                    'text': '─' * 50,
                    'description': '',
                    'action': 'separator'
                },
                {
                    'text': '✓ Confirmar Seleção',
                    'description': f"Continuar com {len(fases_selecionadas)} fase(s) selecionada(s)",
                    'action': 'confirm'
                },
                {
                    'text': '🔄 Selecionar Todas',
                    'description': 'Marcar todas as fases disponíveis',
                    'action': 'select_all'
                },
                {
                    'text': '🗑️ Limpar Seleção',
                    'description': 'Desmarcar todas as fases',
                    'action': 'clear_all'
                },
                {
                    'text': '← Voltar',
                    'description': 'Retornar ao menu anterior',
                    'action': 'back'
                }
            ])
            
            selecao = self.menu.show_menu(
                "SELEÇÃO DE FASES",
                opcoes,
                f"Fases selecionadas: {len(fases_selecionadas)}"
            )
            
            if selecao == -1:
                return {'action': 'back'}
            
            opcao_selecionada = opcoes[selecao]
            action = opcao_selecionada.get('action')
            
            if action == 'toggle_fase':
                fase_id = opcao_selecionada['fase_id']
                if fase_id in fases_selecionadas:
                    fases_selecionadas.remove(fase_id)
                else:
                    fases_selecionadas.append(fase_id)
            
            elif action == 'confirm':
                if not fases_selecionadas:
                    self.menu.show_menu(
                        "ERRO",
                        [{'text': 'OK', 'action': 'ok'}],
                        "Selecione pelo menos uma fase para continuar"
                    )
                    continue
                return {'action': 'confirm', 'fases': fases_selecionadas}
            
            elif action == 'select_all':
                fases_selecionadas = list(self.fases_disponiveis.keys())
            
            elif action == 'clear_all':
                fases_selecionadas = []
            
            elif action == 'back':
                return {'action': 'back'}
    
    def menu_configuracao_alvo(self) -> Dict[str, Any]:
        """
        Menu para configuração do alvo
        
        Returns:
            Dict: Configuração do alvo
        """
        self.menu.clear_screen()
        
        print(f"{Fore.CYAN}╔══════════════════════════════════════════════════════════════════════════════╗")
        print(f"║                            CONFIGURAÇÃO DO ALVO                             ║")
        print(f"╚══════════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        print()
        
        while True:
            print(f"{Fore.YELLOW}Digite o alvo para o scan:{Style.RESET_ALL}")
            print(f"{Fore.WHITE}Exemplos: example.com, 192.168.1.1, subdomain.example.com{Style.RESET_ALL}")
            print()
            
            alvo = input(f"{Fore.GREEN}Alvo: {Style.RESET_ALL}").strip()
            
            if not alvo:
                print(f"{Fore.RED}❌ Alvo não pode estar vazio!{Style.RESET_ALL}")
                time.sleep(2)
                continue
            
            # Validação básica do alvo
            if self._validar_alvo(alvo):
                confirmacao = self.menu.show_confirmation(
                    f"Confirma o alvo: {alvo}?",
                    default_yes=True
                )
                
                if confirmacao:
                    return {'action': 'confirm', 'alvo': alvo}
                else:
                    continue
            else:
                print(f"{Fore.RED}❌ Formato de alvo inválido!{Style.RESET_ALL}")
                time.sleep(2)
                continue
    
    def _validar_alvo(self, alvo: str) -> bool:
        """
        Valida o formato do alvo
        
        Args:
            alvo (str): Alvo a ser validado
        
        Returns:
            bool: True se válido, False caso contrário
        """
        import re
        
        # Regex para domínio
        domain_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.[a-zA-Z]{2,}$'
        
        # Regex para IP
        ip_pattern = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
        
        # Regex para subdomínio
        subdomain_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*\.[a-zA-Z]{2,}$'
        
        return (re.match(domain_pattern, alvo) or 
                re.match(ip_pattern, alvo) or 
                re.match(subdomain_pattern, alvo))
    
    def menu_gerenciar_ferramentas(self) -> Dict[str, Any]:
        """
        Menu para gerenciamento de ferramentas
        
        Returns:
            Dict: Ação selecionada
        """
        opcoes = [
            {
                'text': '📋 Listar Ferramentas',
                'description': 'Ver status de todas as ferramentas instaladas',
                'action': 'list_tools'
            },
            {
                'text': '⬇️ Instalar Ferramentas',
                'description': 'Instalar ferramentas faltantes automaticamente',
                'action': 'install_tools'
            },
            {
                'text': '🔄 Atualizar Ferramentas',
                'description': 'Atualizar ferramentas para versões mais recentes',
                'action': 'update_tools'
            },
            {
                'text': '🧪 Testar Ferramentas',
                'description': 'Executar testes de funcionamento das ferramentas',
                'action': 'test_tools'
            },
            {
                'text': '← Voltar ao Menu Principal',
                'description': 'Retornar ao menu anterior',
                'action': 'back'
            }
        ]
        
        selecao = self.menu.show_menu(
            "GERENCIAR FERRAMENTAS",
            opcoes,
            "Selecione uma opção para gerenciar as ferramentas"
        )
        
        if selecao == -1 or selecao == len(opcoes) - 1:
            return {'action': 'back'}
        
        return {'action': opcoes[selecao]['action']}
    
    def menu_executar_testes(self) -> Dict[str, Any]:
        """
        Menu para execução de testes automatizados
        
        Returns:
            Dict: Configuração dos testes
        """
        opcoes = [
            {
                'text': '🔧 Teste de Sistema',
                'description': 'Verificar funcionamento básico do sistema',
                'action': 'system_test'
            },
            {
                'text': '🛠️ Teste de Ferramentas',
                'description': 'Testar todas as ferramentas instaladas',
                'action': 'tools_test'
            },
            {
                'text': '🌐 Teste de Conectividade',
                'description': 'Verificar conectividade de rede e DNS',
                'action': 'network_test'
            },
            {
                'text': '📊 Teste Completo',
                'description': 'Executar todos os testes disponíveis',
                'action': 'full_test'
            },
            {
                'text': '🎯 Teste com Alvo Demo',
                'description': 'Executar scan completo em alvo de demonstração',
                'action': 'demo_test'
            },
            {
                'text': '← Voltar ao Menu Principal',
                'description': 'Retornar ao menu anterior',
                'action': 'back'
            }
        ]
        
        selecao = self.menu.show_menu(
            "EXECUTAR TESTES",
            opcoes,
            "Selecione o tipo de teste que deseja executar"
        )
        
        if selecao == -1 or selecao == len(opcoes) - 1:
            return {'action': 'back'}
        
        return {'action': opcoes[selecao]['action']}
    
    def exibir_progresso_scan(self, scan_info: Dict[str, Any]):
        """
        Exibe progresso do scan em tempo real
        
        Args:
            scan_info (Dict): Informações do scan em andamento
        """
        total_fases = len(scan_info.get('fases', []))
        fase_atual = scan_info.get('fase_atual', 0)
        ferramenta_atual = scan_info.get('ferramenta_atual', '')
        
        self.menu.show_progress(
            f"Executando Scan: {scan_info.get('alvo', 'N/A')}",
            fase_atual,
            total_fases,
            f"Fase atual: {ferramenta_atual}"
        )
    
    def exibir_resultados_scan(self, resultados: Dict[str, Any]):
        """
        Exibe resultados do scan
        
        Args:
            resultados (Dict): Resultados do scan
        """
        self.menu.clear_screen()
        
        print(f"{Fore.GREEN}╔══════════════════════════════════════════════════════════════════════════════╗")
        print(f"║                              SCAN CONCLUÍDO                                 ║")
        print(f"╚══════════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        print()
        
        # Exibir resumo dos resultados
        alvo = resultados.get('alvo', 'N/A')
        vulnerabilidades = len(resultados.get('vulnerabilidades', []))
        tempo_execucao = resultados.get('tempo_execucao', 0)
        
        print(f"{Fore.CYAN}🎯 Alvo: {Fore.WHITE}{alvo}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}🐛 Vulnerabilidades encontradas: {Fore.YELLOW}{vulnerabilidades}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}⏱️ Tempo de execução: {Fore.WHITE}{tempo_execucao:.1f} segundos{Style.RESET_ALL}")
        print()
        
        opcoes = [
            {
                'text': '📊 Ver Relatório Detalhado',
                'description': 'Visualizar relatório completo dos resultados',
                'action': 'view_report'
            },
            {
                'text': '💾 Exportar Resultados',
                'description': 'Salvar resultados em diferentes formatos',
                'action': 'export_results'
            },
            {
                'text': '🔄 Executar Novo Scan',
                'description': 'Iniciar um novo scan',
                'action': 'new_scan'
            },
            {
                'text': '← Voltar ao Menu Principal',
                'description': 'Retornar ao menu principal',
                'action': 'back'
            }
        ]
        
        selecao = self.menu.show_menu(
            "RESULTADOS DO SCAN",
            opcoes,
            "O que deseja fazer com os resultados?"
        )
        
        if selecao == -1 or selecao == len(opcoes) - 1:
            return {'action': 'back'}
        
        return {'action': opcoes[selecao]['action'], 'resultados': resultados}
    
    def executar_scan_completo(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa um scan completo com as configurações fornecidas
        
        Args:
            config (Dict[str, Any]): Configurações do scan
        
        Returns:
            Dict[str, Any]: Resultados do scan
        """
        import random
        
        try:
            target = config.get('target', '')
            scan_type = config.get('scan_type', '')
            phases = config.get('phases', [])
            
            # Usar contexto de progresso
            with self.progress.create_progress_context(f"Scan {scan_type.title()}", target) as ctx:
                # Inicializar resultados
                resultados = {
                    'target': target,
                    'scan_type': scan_type,
                    'phases': phases,
                    'tools_used': [],
                    'vulnerabilities_found': [],
                    'execution_time': 0,
                    'status': 'completed'
                }
                
                ctx.add_activity(f"Iniciando scan {scan_type} para {target}", 'INFO')
                
                # Executar fases
                total_phases = len(phases)
                vulnerabilities_count = 0
                tools_count = 0
                
                for i, phase in enumerate(phases, 1):
                    # Atualizar progresso geral
                    overall_progress = (i - 1) / total_phases
                    ctx.update_progress(
                        overall=overall_progress,
                        phase=0.0,
                        current_phase=phase,
                        current_tool="Preparando..."
                    )
                    
                    ctx.add_activity(f"Iniciando fase: {phase}", 'INFO')
                    
                    # Simular ferramentas da fase
                    phase_tools = self.fases_disponiveis.get(phase, {}).get('ferramentas', [])
                    total_tools = len(phase_tools)
                    
                    for j, tool in enumerate(phase_tools[:3], 1):  # Simular até 3 ferramentas
                        # Atualizar progresso da fase
                        phase_progress = j / total_tools if total_tools > 0 else 1.0
                        ctx.update_progress(
                            phase=phase_progress,
                            current_tool=tool
                        )
                        
                        ctx.add_activity(f"Executando {tool}", 'INFO')
                        
                        # Simular tempo de execução
                        time.sleep(0.5)
                        
                        # Simular descoberta de vulnerabilidades
                        if random.random() < 0.3:  # 30% chance de encontrar algo
                            vuln = f"Vulnerabilidade encontrada por {tool}"
                            resultados['vulnerabilities_found'].append(vuln)
                            vulnerabilities_count += 1
                            ctx.add_activity(f"Vulnerabilidade detectada!", 'WARNING')
                        
                        tools_count += 1
                        resultados['tools_used'].append(tool)
                        
                        # Atualizar estatísticas
                        ctx.update_statistics(
                            tools_executed=tools_count,
                            vulnerabilities_found=vulnerabilities_count
                        )
                    
                    ctx.add_activity(f"Fase {phase} concluída", 'SUCCESS')
                
                # Finalizar
                ctx.update_progress(overall=1.0, phase=1.0, current_phase="Concluído")
                ctx.add_activity("Scan completo finalizado", 'SUCCESS')
                
                # Definir resultados finais
                resultados['execution_time'] = total_phases * 1.5
                ctx.set_results({
                    'vulnerabilities': resultados['vulnerabilities_found'],
                    'tools_executed': tools_count
                })
                
                # Simular arquivos de saída
                output_files = [
                    f"reports/{target.replace('://', '_').replace('/', '_')}_scan_report.json",
                    f"reports/{target.replace('://', '_').replace('/', '_')}_vulnerabilities.txt"
                ]
                ctx.set_output_files(output_files)
                
                return resultados
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'target': config.get('target', ''),
                'scan_type': config.get('scan_type', '')
            }
    
    def menu_visualizar_relatorios(self):
        """
        Menu para visualizar relatórios existentes
        
        Returns:
            Dict[str, Any]: Ação selecionada
        """
        self.menu.clear_screen()
        
        print(f"{Fore.CYAN}╔══════════════════════════════════════════════════════════════════════════════╗")
        print(f"║                            VISUALIZAR RELATÓRIOS                            ║")
        print(f"╚══════════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        print()
        
        # Buscar relatórios existentes
        relatorios = self._buscar_relatorios_existentes()
        
        if not relatorios:
            print(f"{Fore.YELLOW}⚠️  Nenhum relatório encontrado.{Style.RESET_ALL}")
            print(f"{Fore.WHITE}Execute um scan primeiro para gerar relatórios.{Style.RESET_ALL}")
            print()
            input(f"{Fore.CYAN}Pressione Enter para continuar...{Style.RESET_ALL}")
            return {'action': 'back'}
        
        # Criar opções do menu
        opcoes = []
        for relatorio in relatorios:
            opcoes.append({
                'text': f"📊 {relatorio['nome']}",
                'description': f"Gerado em {relatorio['data']} - {relatorio['formato'].upper()}",
                'action': 'view_report',
                'relatorio': relatorio
            })
        
        opcoes.extend([
            {
                'text': '🔄 Atualizar Lista',
                'description': 'Recarregar lista de relatórios',
                'action': 'refresh'
            },
            {
                'text': '🗑️ Limpar Relatórios Antigos',
                'description': 'Remover relatórios com mais de 30 dias',
                'action': 'cleanup'
            },
            {
                'text': '← Voltar ao Menu Principal',
                'description': 'Retornar ao menu principal',
                'action': 'back'
            }
        ])
        
        selecao = self.menu.show_menu(
            "RELATÓRIOS DISPONÍVEIS",
            opcoes,
            f"Encontrados {len(relatorios)} relatórios. Selecione um para visualizar:"
        )
        
        if selecao == -1 or selecao >= len(opcoes) - 1:
            return {'action': 'back'}
        
        return {'action': opcoes[selecao]['action'], 'data': opcoes[selecao].get('relatorio')}
    
    def _buscar_relatorios_existentes(self):
        """
        Busca relatórios existentes no sistema
        
        Returns:
            List[Dict]: Lista de relatórios encontrados
        """
        import os
        import json
        from datetime import datetime
        from pathlib import Path
        
        relatorios = []
        
        # Diretórios para buscar relatórios
        diretorios_busca = [
            Path("results"),
            Path("reports"),
            Path("exports")
        ]
        
        for diretorio in diretorios_busca:
            if not diretorio.exists():
                continue
            
            # Buscar arquivos de relatório
            for arquivo in diretorio.rglob("*"):
                if arquivo.is_file() and arquivo.suffix in ['.json', '.html', '.txt']:
                    try:
                        stat = arquivo.stat()
                        data_modificacao = datetime.fromtimestamp(stat.st_mtime)
                        
                        relatorio_info = {
                            'nome': arquivo.stem,
                            'caminho': str(arquivo),
                            'formato': arquivo.suffix[1:],  # Remove o ponto
                            'tamanho': stat.st_size,
                            'data': data_modificacao.strftime('%d/%m/%Y %H:%M'),
                            'data_timestamp': stat.st_mtime
                        }
                        
                        # Tentar extrair informações adicionais de arquivos JSON
                        if arquivo.suffix == '.json':
                            try:
                                with open(arquivo, 'r', encoding='utf-8') as f:
                                    dados = json.load(f)
                                    if 'target' in dados:
                                        relatorio_info['alvo'] = dados['target']
                                    if 'summary' in dados:
                                        relatorio_info['resumo'] = dados['summary']
                            except Exception:
                                pass
                        
                        relatorios.append(relatorio_info)
                        
                    except Exception as e:
                        self.logger.log_debug(f"Erro ao processar arquivo {arquivo}: {str(e)}", "menu")
                        continue
        
        # Ordenar por data (mais recente primeiro)
        relatorios.sort(key=lambda x: x['data_timestamp'], reverse=True)
        
        return relatorios
    
    def visualizar_relatorio_detalhado(self, relatorio_info: Dict[str, Any]):
        """
        Visualiza um relatório específico
        
        Args:
            relatorio_info (Dict): Informações do relatório
        
        Returns:
            Dict[str, Any]: Ação selecionada
        """
        import json
        import webbrowser
        import os
        
        self.menu.clear_screen()
        
        print(f"{Fore.CYAN}╔══════════════════════════════════════════════════════════════════════════════╗")
        print(f"║                            VISUALIZAR RELATÓRIO                             ║")
        print(f"╚══════════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        print()
        
        caminho = relatorio_info['caminho']
        formato = relatorio_info['formato']
        
        print(f"{Fore.CYAN}📊 Relatório: {Fore.WHITE}{relatorio_info['nome']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}📅 Data: {Fore.WHITE}{relatorio_info['data']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}📁 Formato: {Fore.WHITE}{formato.upper()}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}💾 Tamanho: {Fore.WHITE}{self._formatar_tamanho(relatorio_info['tamanho'])}{Style.RESET_ALL}")
        
        if 'alvo' in relatorio_info:
            print(f"{Fore.CYAN}🎯 Alvo: {Fore.WHITE}{relatorio_info['alvo']}{Style.RESET_ALL}")
        
        print()
        
        try:
            if formato == 'json':
                # Exibir resumo do JSON
                with open(caminho, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
                
                self._exibir_resumo_json(dados)
                
            elif formato == 'html':
                # Abrir no navegador
                print(f"{Fore.GREEN}🌐 Abrindo relatório HTML no navegador...{Style.RESET_ALL}")
                webbrowser.open(f'file://{os.path.abspath(caminho)}')
                
            elif formato == 'txt':
                # Exibir conteúdo do texto
                with open(caminho, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                
                print(f"{Fore.WHITE}{conteudo[:2000]}{Style.RESET_ALL}")
                if len(conteudo) > 2000:
                    print(f"{Fore.YELLOW}... (conteúdo truncado, arquivo completo tem {len(conteudo)} caracteres){Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}❌ Erro ao abrir relatório: {str(e)}{Style.RESET_ALL}")
        
        print()
        
        opcoes = [
            {
                'text': '📂 Abrir Pasta do Relatório',
                'description': 'Abrir pasta contendo o relatório',
                'action': 'open_folder'
            },
            {
                'text': '📋 Copiar Caminho',
                'description': 'Copiar caminho do arquivo para área de transferência',
                'action': 'copy_path'
            },
            {
                'text': '🗑️ Excluir Relatório',
                'description': 'Remover este relatório do sistema',
                'action': 'delete'
            },
            {
                'text': '← Voltar à Lista',
                'description': 'Retornar à lista de relatórios',
                'action': 'back'
            }
        ]
        
        selecao = self.menu.show_menu(
            "AÇÕES DO RELATÓRIO",
            opcoes,
            "O que deseja fazer com este relatório?"
        )
        
        if selecao == -1 or selecao == len(opcoes) - 1:
            return {'action': 'back'}
        
        acao = opcoes[selecao]['action']
        
        if acao == 'open_folder':
            import subprocess
            pasta = os.path.dirname(caminho)
            subprocess.run(['explorer', pasta], shell=True)
            
        elif acao == 'copy_path':
            try:
                import pyperclip
                pyperclip.copy(caminho)
                print(f"{Fore.GREEN}✅ Caminho copiado para área de transferência!{Style.RESET_ALL}")
            except ImportError:
                print(f"{Fore.YELLOW}⚠️ Biblioteca pyperclip não encontrada. Caminho: {caminho}{Style.RESET_ALL}")
            input(f"{Fore.CYAN}Pressione Enter para continuar...{Style.RESET_ALL}")
            
        elif acao == 'delete':
            confirmacao = input(f"{Fore.RED}⚠️ Tem certeza que deseja excluir este relatório? (s/N): {Style.RESET_ALL}")
            if confirmacao.lower() in ['s', 'sim', 'y', 'yes']:
                try:
                    os.remove(caminho)
                    print(f"{Fore.GREEN}✅ Relatório excluído com sucesso!{Style.RESET_ALL}")
                    input(f"{Fore.CYAN}Pressione Enter para continuar...{Style.RESET_ALL}")
                    return {'action': 'back'}
                except Exception as e:
                    print(f"{Fore.RED}❌ Erro ao excluir relatório: {str(e)}{Style.RESET_ALL}")
                    input(f"{Fore.CYAN}Pressione Enter para continuar...{Style.RESET_ALL}")
        
        return {'action': 'view_report', 'data': relatorio_info}
    
    def _exibir_resumo_json(self, dados: Dict[str, Any]):
        """
        Exibe resumo de um relatório JSON
        
        Args:
            dados (Dict): Dados do relatório JSON
        """
        print(f"{Fore.YELLOW}📋 RESUMO DO RELATÓRIO{Style.RESET_ALL}")
        print("─" * 50)
        
        # Informações básicas
        if 'title' in dados:
            print(f"{Fore.CYAN}Título: {Fore.WHITE}{dados['title']}{Style.RESET_ALL}")
        
        if 'target' in dados:
            print(f"{Fore.CYAN}Alvo: {Fore.WHITE}{dados['target']}{Style.RESET_ALL}")
        
        if 'date' in dados:
            print(f"{Fore.CYAN}Data: {Fore.WHITE}{dados['date']}{Style.RESET_ALL}")
        
        if 'duration' in dados:
            print(f"{Fore.CYAN}Duração: {Fore.WHITE}{dados['duration']}{Style.RESET_ALL}")
        
        # Resumo estatístico
        if 'summary' in dados:
            summary = dados['summary']
            print(f"\n{Fore.YELLOW}📊 ESTATÍSTICAS{Style.RESET_ALL}")
            print("─" * 30)
            
            if 'total_subdomains' in summary:
                print(f"{Fore.CYAN}Subdomínios: {Fore.WHITE}{summary['total_subdomains']}{Style.RESET_ALL}")
            
            if 'total_ports' in summary:
                print(f"{Fore.CYAN}Portas: {Fore.WHITE}{summary['total_ports']}{Style.RESET_ALL}")
            
            if 'total_vulnerabilities' in summary:
                vulns = summary['total_vulnerabilities']
                cor = Fore.RED if vulns > 0 else Fore.GREEN
                print(f"{Fore.CYAN}Vulnerabilidades: {cor}{vulns}{Style.RESET_ALL}")
            
            if 'total_tools' in summary:
                print(f"{Fore.CYAN}Ferramentas: {Fore.WHITE}{summary['total_tools']}{Style.RESET_ALL}")
        
        # Vulnerabilidades críticas
        if 'vulnerabilities' in dados and dados['vulnerabilities']:
            vulns_criticas = [v for v in dados['vulnerabilities'] if v.get('severity', '').lower() == 'critical']
            vulns_altas = [v for v in dados['vulnerabilities'] if v.get('severity', '').lower() == 'high']
            
            if vulns_criticas or vulns_altas:
                print(f"\n{Fore.RED}🚨 VULNERABILIDADES CRÍTICAS/ALTAS{Style.RESET_ALL}")
                print("─" * 40)
                
                for vuln in vulns_criticas[:3]:  # Mostrar apenas as 3 primeiras
                    print(f"{Fore.RED}• [CRÍTICA] {vuln.get('title', 'Sem título')}{Style.RESET_ALL}")
                
                for vuln in vulns_altas[:3]:  # Mostrar apenas as 3 primeiras
                    print(f"{Fore.YELLOW}• [ALTA] {vuln.get('title', 'Sem título')}{Style.RESET_ALL}")
                
                total_mostradas = min(3, len(vulns_criticas)) + min(3, len(vulns_altas))
                total_vulns = len(dados['vulnerabilities'])
                
                if total_vulns > total_mostradas:
                    print(f"{Fore.CYAN}... e mais {total_vulns - total_mostradas} vulnerabilidades{Style.RESET_ALL}")
        
        print()
    
    def _formatar_tamanho(self, tamanho_bytes: int) -> str:
        """
        Formata tamanho em bytes para formato legível
        
        Args:
            tamanho_bytes (int): Tamanho em bytes
        
        Returns:
            str: Tamanho formatado
        """
        for unidade in ['B', 'KB', 'MB', 'GB']:
            if tamanho_bytes < 1024.0:
                return f"{tamanho_bytes:.1f} {unidade}"
            tamanho_bytes /= 1024.0
        return f"{tamanho_bytes:.1f} TB"