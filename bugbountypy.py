#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Sistema Automatizado de Bug Bounty
Sistema principal para execução de testes de segurança automatizados
"""

import os
import sys
import argparse
import time
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Adicionar diretório src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from core.engine import BugBountyEngine
from core.config_manager import ConfigManager
from utils.logger import BugBountyLogger
from utils.cli_interface import CLIInterface
from utils.menu_manager import MenuManager
from utils.automated_tests import AutomatedTests


class BugBountyPy:
    """
    Classe principal do sistema BugBountyPy
    Gerencia a execução completa do framework de bug bounty
    """
    
    def __init__(self):
        """Inicializa o sistema BugBountyPy"""
        self.config_manager = ConfigManager()
        self.logger = None
        self.engine = None
        self.scan_id = None
        self.cli = None
        self.menu_manager = None
        self.automated_tests = None
        
    def inicializar_sistema(self):
        """
        Inicializa todos os componentes do sistema
        """
        try:
            # Configurar logging
            self.logger = BugBountyLogger()
            self.logger.log_system("Iniciando BugBountyPy...", "info")
            
            # Carregar configurações
            self.config_manager.carregar_configuracao()
            
            # Inicializar engine principal
            self.engine = BugBountyEngine(self.config_manager, self.logger)
            
            self.logger.log_system("Sistema inicializado com sucesso", "info")
            return True
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("system_init", f"Erro ao inicializar sistema: {str(e)}", exception=e)
            else:
                print(f"Erro crítico na inicialização: {str(e)}")
            return False
    
    def executar_scan(self, alvo, fases_selecionadas, opcoes):
        """
        Executa um scan completo no alvo especificado
        
        Args:
            alvo (str): Domínio ou IP alvo
            fases_selecionadas (list): Lista de fases para executar
            opcoes (dict): Opções adicionais de configuração
        
        Returns:
            bool: True se o scan foi executado com sucesso
        """
        try:
            # Validar alvo
            # if not validar_alvo(alvo):  # Função não implementada
            #     self.logger.error(f"Alvo inválido: {alvo}")
            #     return False
            if not alvo:
                self.logger.log_error("invalid_target", f"Alvo inválido: {alvo}")
                return False
            
            # Gerar ID único para o scan
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.scan_id = f"scan_{timestamp}"
            
            self.logger.log_system(f"Iniciando scan {self.scan_id} para alvo: {alvo}", "info")
            
            # Executar scan através do engine
            resultado = self.engine.executar_scan_completo(
                scan_id=self.scan_id,
                alvo=alvo,
                fases=fases_selecionadas,
                opcoes=opcoes
            )
            
            if resultado:
                self.logger.log_system(f"Scan {self.scan_id} concluído com sucesso", "info")
                return True
            else:
                self.logger.log_error("scan_execution", f"Falha na execução do scan {self.scan_id}")
                return False
                
        except Exception as e:
            self.logger.log_error("scan_execution", f"Erro durante execução do scan: {str(e)}", exception=e)
            return False
    
    def listar_ferramentas_disponiveis(self):
        """
        Lista todas as ferramentas disponíveis no sistema
        """
        try:
            ferramentas = self.config_manager.obter_ferramentas_disponiveis()
            
            print("\n=== FERRAMENTAS DISPONÍVEIS ===")
            for categoria, categoria_info in ferramentas.items():
                print(f"\n[{categoria.upper()}]")
                # Verificar se a categoria tem 'tools' ou se é a estrutura antiga
                if isinstance(categoria_info, dict) and 'tools' in categoria_info:
                    tools = categoria_info['tools']
                    for nome, info in tools.items():
                        status = "✓ Instalada" if info.get('installed', False) else "✗ Não instalada"
                        print(f"  {nome}: {status}")
                else:
                    # Estrutura antiga - categoria_info é diretamente as ferramentas
                    for nome, info in categoria_info.items():
                        status = "✓ Instalada" if info.get('installed', False) else "✗ Não instalada"
                        print(f"  {nome}: {status}")
            
            return True
            
        except Exception as e:
            self.logger.log_error("list_tools", f"Erro ao listar ferramentas: {str(e)}", exception=e)
            return False
    
    def verificar_dependencias(self):
        """
        Verifica se todas as dependências estão instaladas
        """
        try:
            dependencias_faltando = self.config_manager.verificar_dependencias()
            
            if not dependencias_faltando:
                print("✓ Todas as dependências estão instaladas")
                return True
            else:
                print("\n⚠ Dependências faltando:")
                for dep in dependencias_faltando:
                    print(f"  - {dep}")
                print("\nExecute o script de instalação para resolver")
                return False
                
        except Exception as e:
            self.logger.log_error("check_deps", f"Erro ao verificar dependências: {str(e)}", exception=e)
            return False
    
    def executar_modo_interativo(self):
        """
        Executa o sistema em modo interativo com menu
        """
        try:
            # Inicializar componentes de interface
            self.cli = CLIInterface()
            self.menu_manager = MenuManager()
            self.automated_tests = AutomatedTests()
            
            # Configurar menu manager com dependências
            self.menu_manager.config_manager = self.config_manager
            self.menu_manager.logger = self.logger
            
            # Exibir menu principal
            while True:
                resultado = self.menu_manager.menu_principal()
                
                if resultado['action'] == 'exit':
                    self.cli.print_success("Saindo do BugBountyPy...")
                    break
                elif resultado['action'] == 'new_scan':
                    self._processar_novo_scan()
                elif resultado['action'] == 'view_reports':
                    self._visualizar_relatorios()
                elif resultado['action'] == 'manage_tools':
                    self._gerenciar_ferramentas(self.engine)
                elif resultado['action'] == 'settings':
                    self._configuracoes()
                elif resultado['action'] == 'run_tests':
                    self._executar_testes()
                
        except KeyboardInterrupt:
            self.cli.print_warning("\nOperação cancelada pelo usuário")
        except Exception as e:
            self.logger.log_error("interactive_mode", f"Erro no modo interativo: {str(e)}", exception=e)
            print(f"❌ Erro no modo interativo: {str(e)}")
    
    def _processar_novo_scan(self):
        """
        Processa a criação de um novo scan
        """
        try:
            # Configurar tipo de scan
            config_tipo = self.menu_manager.menu_tipo_scan()
            
            if config_tipo and config_tipo.get('action') == 'scan_config':
                # Configurar alvo
                config_alvo = self.menu_manager.menu_configuracao_alvo()
                
                if config_alvo and config_alvo.get('action') == 'confirm':
                    # Preparar configuração completa
                    config_completa = {
                        'target': config_alvo['alvo'],
                        'scan_type': config_tipo['tipo'],
                        'phases': config_tipo['config']['fases']
                    }
                    
                    # Executar scan configurado
                    self._executar_scan_configurado(config_completa)
                
        except Exception as e:
            self.logger.log_error("new_scan", f"Erro ao processar novo scan: {str(e)}", exception=e)
            self.cli.print_error(f"Erro ao processar novo scan: {str(e)}")
    
    def _executar_scan_configurado(self, config: Dict[str, Any]):
        """
        Executa um scan com as configurações fornecidas
        
        Args:
            config (Dict[str, Any]): Configurações do scan
        """
        try:
            # Usar o menu manager para executar o scan com interface de progresso
            resultados = self.menu_manager.executar_scan_completo(config)
            
            if resultados.get('status') == 'completed':
                self.cli.print_success("Scan concluído com sucesso!")
                
                # Exibir resumo dos resultados
                self._exibir_resumo_resultados(resultados)
            else:
                self.cli.print_error(f"Falha no scan: {resultados.get('error', 'Erro desconhecido')}")
                
        except Exception as e:
            self.logger.log_error("scan_execution", f"Erro na execução do scan: {str(e)}", exception=e)
            self.cli.print_error(f"Erro na execução do scan: {str(e)}")
    
    def _exibir_resumo_resultados(self, resultados: Dict[str, Any]):
        """
        Exibe resumo dos resultados do scan
        
        Args:
            resultados (Dict[str, Any]): Resultados do scan
        """
        print("\n" + "="*60)
        print("RESUMO DOS RESULTADOS")
        print("="*60)
        
        print(f"Alvo: {resultados.get('target', 'N/A')}")
        print(f"Tipo de Scan: {resultados.get('scan_type', 'N/A')}")
        print(f"Fases Executadas: {', '.join(resultados.get('phases', []))}")
        print(f"Ferramentas Utilizadas: {len(resultados.get('tools_used', []))}")
        print(f"Vulnerabilidades Encontradas: {len(resultados.get('vulnerabilities_found', []))}")
        print(f"Tempo de Execução: {resultados.get('execution_time', 0):.1f} segundos")
        
        if resultados.get('vulnerabilities_found'):
            print("\nVulnerabilidades:")
            for i, vuln in enumerate(resultados['vulnerabilities_found'][:5], 1):
                print(f"  {i}. {vuln}")
            
            if len(resultados['vulnerabilities_found']) > 5:
                print(f"  ... e mais {len(resultados['vulnerabilities_found']) - 5} vulnerabilidades")
        
        print("="*60)
    
    def _visualizar_relatorios(self):
        """
        Visualiza relatórios existentes usando o menu_manager
        """
        try:
            while True:
                resultado = self.menu_manager.menu_visualizar_relatorios()
                
                if resultado['action'] == 'back':
                    break
                elif resultado['action'] == 'view_report':
                    relatorio_info = resultado.get('data')
                    if relatorio_info:
                        self._processar_visualizacao_relatorio(relatorio_info)
                elif resultado['action'] == 'refresh':
                    # Atualizar lista será feito automaticamente na próxima iteração
                    continue
                elif resultado['action'] == 'cleanup':
                    self._limpar_relatorios_antigos()
                
        except Exception as e:
            self.logger.log_error("view_reports", f"Erro ao visualizar relatórios: {str(e)}", exception=e)
            self.cli.print_error(f"Erro ao visualizar relatórios: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _processar_visualizacao_relatorio(self, relatorio_info: Dict[str, Any]):
        """
        Processa a visualização de um relatório específico
        
        Args:
            relatorio_info (Dict): Informações do relatório
        """
        try:
            while True:
                resultado = self.menu_manager.visualizar_relatorio_detalhado(relatorio_info)
                
                if resultado['action'] == 'back':
                    break
                elif resultado['action'] == 'view_report':
                    # Continuar visualizando o mesmo relatório
                    continue
                
        except Exception as e:
            self.logger.log_error("view_report_details", f"Erro ao visualizar detalhes do relatório: {str(e)}", exception=e)
            self.cli.print_error(f"Erro ao visualizar detalhes: {str(e)}")
    
    def _limpar_relatorios_antigos(self):
        """
        Remove relatórios com mais de 30 dias
        """
        try:
            import os
            from datetime import datetime, timedelta
            from pathlib import Path
            
            # Confirmar ação
            confirmacao = input(f"\n⚠️ Tem certeza que deseja remover relatórios com mais de 30 dias? (s/N): ")
            if confirmacao.lower() not in ['s', 'sim', 'y', 'yes']:
                return
            
            # Data limite (30 dias atrás)
            data_limite = datetime.now() - timedelta(days=30)
            
            # Diretórios para limpar
            diretorios_limpeza = [
                Path("results"),
                Path("reports"),
                Path("exports")
            ]
            
            arquivos_removidos = 0
            
            for diretorio in diretorios_limpeza:
                if not diretorio.exists():
                    continue
                
                for arquivo in diretorio.rglob("*"):
                    if arquivo.is_file():
                        try:
                            stat = arquivo.stat()
                            data_modificacao = datetime.fromtimestamp(stat.st_mtime)
                            
                            if data_modificacao < data_limite:
                                os.remove(arquivo)
                                arquivos_removidos += 1
                                self.logger.log_system(f"Arquivo removido: {arquivo}", "info")
                                
                        except Exception as e:
                            self.logger.log_debug(f"Erro ao remover arquivo {arquivo}: {str(e)}", "cleanup")
                            continue
            
            print(f"\n✅ Limpeza concluída! {arquivos_removidos} arquivos removidos.")
            input("Pressione Enter para continuar...")
            
        except Exception as e:
            self.logger.log_error("cleanup_reports", f"Erro na limpeza de relatórios: {str(e)}", exception=e)
            print(f"❌ Erro na limpeza: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _visualizar_detalhes_relatorio(self, report_viewer, relatorios):
        """
        Visualiza detalhes de um relatório específico
        
        Args:
            report_viewer: Instância do ReportViewer
            relatorios: Lista de relatórios disponíveis
        """
        try:
            print("\n📋 Digite o número do relatório para ver detalhes:")
            escolha = input("Número: ").strip()
            
            if not escolha.isdigit():
                print("❌ Número inválido!")
                input("Pressione Enter para continuar...")
                return
            
            indice = int(escolha) - 1
            if indice < 0 or indice >= len(relatorios):
                print("❌ Número fora do intervalo!")
                input("Pressione Enter para continuar...")
                return
            
            relatorio = relatorios[indice]
            scan_id = relatorio.get('scan_id')
            
            # Obter detalhes completos
            detalhes = report_viewer.obter_detalhes_relatorio(scan_id)
            
            if not detalhes:
                print("❌ Erro ao obter detalhes do relatório!")
                input("Pressione Enter para continuar...")
                return
            
            self._exibir_relatorio_detalhado(detalhes)
            
        except Exception as e:
            print(f"❌ Erro ao visualizar detalhes: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _filtrar_relatorios(self, report_viewer):
        """
        Filtra relatórios baseado em critérios
        
        Args:
            report_viewer: Instância do ReportViewer
        """
        try:
            print("\n🔍 FILTRAR RELATÓRIOS")
            print("="*40)
            
            filtros = {}
            
            # Filtro por alvo
            target = input("Filtrar por alvo (deixe vazio para ignorar): ").strip()
            if target:
                filtros['target'] = target
            
            # Filtro por status
            print("\nStatus disponíveis: Concluído, Incompleto, Sem metadata")
            status = input("Filtrar por status (deixe vazio para ignorar): ").strip()
            if status:
                filtros['status'] = status
            
            # Filtro por dias
            dias = input("Mostrar apenas dos últimos X dias (deixe vazio para ignorar): ").strip()
            if dias and dias.isdigit():
                filtros['dias'] = dias
            
            # Aplicar filtros
            relatorios = report_viewer.listar_relatorios()
            relatorios_filtrados = report_viewer.filtrar_relatorios(relatorios, filtros)
            
            print(f"\n📊 Encontrados {len(relatorios_filtrados)} relatórios com os filtros aplicados.")
            
            if relatorios_filtrados:
                # Exibir resultados filtrados
                headers = ["#", "Scan ID", "Alvo", "Data", "Status"]
                rows = []
                
                for i, rel in enumerate(relatorios_filtrados, 1):
                    rows.append([
                        str(i),
                        rel.get('scan_id', 'N/A')[:20],
                        rel.get('target', 'N/A')[:20],
                        rel.get('data_scan', 'N/A')[:16],
                        rel.get('status', 'N/A')[:15]
                    ])
                
                self.cli.print_table(headers, rows)
            
            input("\nPressione Enter para continuar...")
            
        except Exception as e:
            print(f"❌ Erro ao filtrar relatórios: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _exportar_relatorio(self, report_viewer, relatorios):
        """
        Exporta um relatório em formato específico
        
        Args:
            report_viewer: Instância do ReportViewer
            relatorios: Lista de relatórios disponíveis
        """
        try:
            print("\n📤 EXPORTAR RELATÓRIO")
            print("="*30)
            
            # Escolher relatório
            print("Digite o número do relatório para exportar:")
            escolha = input("Número: ").strip()
            
            if not escolha.isdigit():
                print("❌ Número inválido!")
                input("Pressione Enter para continuar...")
                return
            
            indice = int(escolha) - 1
            if indice < 0 or indice >= len(relatorios):
                print("❌ Número fora do intervalo!")
                input("Pressione Enter para continuar...")
                return
            
            relatorio = relatorios[indice]
            scan_id = relatorio.get('scan_id')
            
            # Escolher formato
            print("\nFormatos disponíveis:")
            print("1. JSON")
            print("2. TXT")
            print("3. CSV")
            
            formato_escolha = input("\nEscolha o formato (1-3): ").strip()
            
            formatos = {'1': 'json', '2': 'txt', '3': 'csv'}
            formato = formatos.get(formato_escolha)
            
            if not formato:
                print("❌ Formato inválido!")
                input("Pressione Enter para continuar...")
                return
            
            # Exportar
            print(f"\n📤 Exportando relatório {scan_id} em formato {formato.upper()}...")
            arquivo_exportado = report_viewer.exportar_relatorio(scan_id, formato)
            
            if arquivo_exportado:
                print(f"✅ Relatório exportado com sucesso!")
                print(f"📁 Arquivo: {arquivo_exportado}")
            else:
                print("❌ Erro ao exportar relatório!")
            
            input("\nPressione Enter para continuar...")
            
        except Exception as e:
            print(f"❌ Erro ao exportar relatório: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _exibir_relatorio_detalhado(self, detalhes: Dict[str, Any]):
        """
        Exibe detalhes completos de um relatório
        
        Args:
            detalhes (Dict[str, Any]): Detalhes do relatório
        """
        try:
            self.cli.clear_screen()
            
            metadata = detalhes.get('metadata', {})
            stats = detalhes.get('estatisticas', {})
            
            print("\n" + "="*80)
            print(f"📊 RELATÓRIO DETALHADO - {metadata.get('scan_id', 'N/A')}")
            print("="*80)
            
            # Informações básicas
            print(f"\n🎯 INFORMAÇÕES BÁSICAS:")
            print(f"  Alvo: {metadata.get('target', 'N/A')}")
            print(f"  Data de Início: {self._formatar_data_iso(metadata.get('started_at', ''))}")
            print(f"  Data de Conclusão: {self._formatar_data_iso(metadata.get('completed_at', ''))}")
            print(f"  Fases Executadas: {', '.join(metadata.get('phases_requested', []))}")
            print(f"  Timeout Configurado: {metadata.get('options', {}).get('timeout', 'N/A')}s")
            print(f"  Formato de Saída: {metadata.get('options', {}).get('output_format', 'N/A')}")
            
            # Estatísticas
            print(f"\n📊 ESTATÍSTICAS:")
            print(f"  Total de Vulnerabilidades: {stats.get('total_vulnerabilidades', 0)}")
            print(f"  Total de Ferramentas: {stats.get('total_ferramentas', 0)}")
            print(f"  Tamanho Total: {self._formatar_tamanho(stats.get('tamanho_total', 0))}")
            
            # Vulnerabilidades por fase
            vulns_por_fase = stats.get('vulnerabilidades_por_fase', {})
            if vulns_por_fase:
                print(f"\n🔍 VULNERABILIDADES POR FASE:")
                for fase, count in vulns_por_fase.items():
                    print(f"  {fase}: {count} vulnerabilidades")
            
            # Ferramentas por fase
            tools_por_fase = stats.get('ferramentas_por_fase', {})
            if tools_por_fase:
                print(f"\n🔧 FERRAMENTAS POR FASE:")
                for fase, count in tools_por_fase.items():
                    print(f"  {fase}: {count} ferramentas")
            
            # Tempo por fase
            tempo_por_fase = stats.get('tempo_por_fase', {})
            if tempo_por_fase:
                print(f"\n⏱️ TEMPO POR FASE:")
                for fase, tempo in tempo_por_fase.items():
                    print(f"  {fase}: {tempo:.2f}s")
            
            # Arquivos gerados
            arquivos_logs = detalhes.get('arquivos_logs', [])
            arquivos_resultados = detalhes.get('arquivos_resultados', [])
            relatorios_html = detalhes.get('relatorios_html', [])
            
            print(f"\n📁 ARQUIVOS GERADOS:")
            print(f"  Logs: {len(arquivos_logs)} arquivos")
            print(f"  Resultados: {len(arquivos_resultados)} arquivos")
            print(f"  Relatórios HTML: {len(relatorios_html)} arquivos")
            
            # Resultados detalhados por fase
            phase_results = metadata.get('phase_results', {})
            if phase_results:
                print(f"\n🔍 RESULTADOS DETALHADOS POR FASE:")
                print("-" * 60)
                
                for phase_name, phase_data in phase_results.items():
                    print(f"\n[{phase_name.upper()}]")
                    if isinstance(phase_data, dict):
                        print(f"  Tempo de Execução: {phase_data.get('execution_time', 0):.2f}s")
                        
                        tools_executed = phase_data.get('tools_executed', [])
                        print(f"  Ferramentas Executadas ({len(tools_executed)}):")
                        for tool in tools_executed[:5]:  # Mostrar apenas as primeiras 5
                            print(f"    - {tool}")
                        if len(tools_executed) > 5:
                            print(f"    ... e mais {len(tools_executed) - 5} ferramentas")
                        
                        vulnerabilities = phase_data.get('vulnerabilities_found', [])
                        if vulnerabilities:
                            print(f"  Vulnerabilidades Encontradas ({len(vulnerabilities)}):")
                            for vuln in vulnerabilities[:3]:  # Mostrar apenas as primeiras 3
                                print(f"    - {vuln}")
                            if len(vulnerabilities) > 3:
                                print(f"    ... e mais {len(vulnerabilities) - 3} vulnerabilidades")
            
            print("\n" + "="*80)
            
            # Opções adicionais
            print("\n🔧 OPÇÕES ADICIONAIS:")
            print("  [E] Estatísticas Avançadas")
            print("  [G] Gerar Relatório de Estatísticas")
            print("  [V] Voltar")
            
            opcao = input("\nEscolha uma opção (ou Enter para voltar): ").strip().upper()
            
            if opcao == 'E':
                self._exibir_estatisticas_avancadas_relatorio(metadata)
            elif opcao == 'G':
                self._gerar_relatorio_estatisticas_detalhadas(metadata)
            
        except Exception as e:
            print(f"❌ Erro ao exibir detalhes: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _formatar_data_iso(self, data_str: str) -> str:
        """
        Formata string de data ISO para exibição
        
        Args:
            data_str (str): String de data ISO
        
        Returns:
            str: Data formatada
        """
        try:
            if not data_str:
                return 'N/A'
            
            from datetime import datetime
            
            # Tentar parsear diferentes formatos
            for fmt in ['%Y-%m-%dT%H:%M:%S.%f', '%Y-%m-%dT%H:%M:%S']:
                try:
                    dt = datetime.strptime(data_str, fmt)
                    return dt.strftime('%d/%m/%Y %H:%M:%S')
                except ValueError:
                    continue
            
            return data_str
            
        except Exception:
            return 'N/A'
    
    def _formatar_tamanho(self, tamanho: int) -> str:
        """
        Formata tamanho em bytes para exibição
        
        Args:
            tamanho (int): Tamanho em bytes
        
        Returns:
            str: Tamanho formatado
        """
        try:
            if tamanho > 1024*1024*1024:
                return f"{tamanho/(1024*1024*1024):.1f}GB"
            elif tamanho > 1024*1024:
                return f"{tamanho/(1024*1024):.1f}MB"
            elif tamanho > 1024:
                return f"{tamanho/1024:.1f}KB"
            else:
                return f"{tamanho}B"
        except Exception:
            return "N/A"
    
    def _gerenciar_ferramentas(self, engine):
        """
        Gerencia as ferramentas do sistema
        
        Args:
            engine: Instância do BugBountyEngine
        """
        try:
            resultado = self.menu_manager.menu_gerenciar_ferramentas()
            
            if resultado.get('action') == 'list_tools':
                self._listar_ferramentas()
            elif resultado.get('action') == 'install_tools':
                self._instalar_ferramentas(engine)
            elif resultado.get('action') == 'update_tools':
                self._atualizar_ferramentas(engine)
            elif resultado.get('action') == 'test_tools':
                self._testar_ferramentas(engine)
                
        except Exception as e:
            self.logger.log_error("manage_tools", f"Erro ao gerenciar ferramentas: {str(e)}", exception=e)
            self.cli.print_error(f"Erro ao gerenciar ferramentas: {str(e)}")
    
    def _listar_ferramentas(self):
        """
        Lista todas as ferramentas disponíveis
        """
        try:
            from src.tools.tool_detector import ToolDetector
            
            # Inicializar detector de ferramentas
            tool_detector = ToolDetector(logger=self.logger)
            
            self.cli.clear_screen()
            self.cli.print_section_header("🔧 FERRAMENTAS INSTALADAS")
            
            # Detectar ferramentas
            print("\n🔍 Detectando ferramentas instaladas...")
            ferramentas = tool_detector.detectar_ferramentas_instaladas()
            
            if not ferramentas:
                print("\n❌ Nenhuma ferramenta encontrada no diretório tools/.")
                print("\n💡 Dicas:")
                print("- Instale ferramentas no diretório 'tools/'")
                print("- Verifique se os arquivos têm as permissões corretas")
                print("- Execute o instalador de ferramentas")
            else:
                # Exibir estatísticas
                total = len(ferramentas)
                funcionais = len([f for f in ferramentas if f.get('funcional', False)])
                instaladas = len([f for f in ferramentas if f.get('instalada', False)])
                
                print(f"\n📊 ESTATÍSTICAS:")
                print(f"Total de ferramentas: {total}")
                print(f"Instaladas: {instaladas}")
                print(f"Funcionais: {funcionais}")
                print(f"Com problemas: {total - funcionais}")
                
                # Exibir tabela de ferramentas
                print("\n🔧 LISTA DE FERRAMENTAS:")
                print("="*90)
                
                headers = ["Nome", "Tipo", "Status", "Funcional", "Tamanho", "Última Mod."]
                rows = []
                
                for ferramenta in ferramentas:
                    # Formatar tamanho
                    tamanho = ferramenta.get('tamanho', 0)
                    if tamanho > 1024*1024:
                        tamanho_str = f"{tamanho/(1024*1024):.1f}MB"
                    elif tamanho > 1024:
                        tamanho_str = f"{tamanho/1024:.1f}KB"
                    else:
                        tamanho_str = f"{tamanho}B"
                    
                    # Formatar data
                    import datetime
                    ultima_mod = ferramenta.get('ultima_modificacao', 0)
                    if ultima_mod:
                        data_mod = datetime.datetime.fromtimestamp(ultima_mod).strftime('%d/%m/%Y')
                    else:
                        data_mod = 'N/A'
                    
                    # Status com cores
                    status = ferramenta.get('status', 'Desconhecido')
                    funcional = "✅ Sim" if ferramenta.get('funcional', False) else "❌ Não"
                    
                    rows.append([
                        ferramenta.get('nome', 'N/A')[:15],
                        ferramenta.get('tipo', 'N/A')[:12],
                        status[:12],
                        funcional,
                        tamanho_str[:8],
                        data_mod
                    ])
                
                self.cli.print_table(headers, rows)
                
                # Menu de opções
                print("\n📋 OPÇÕES:")
                print("1. Ver detalhes de uma ferramenta")
                print("2. Verificar dependências do sistema")
                print("3. Testar ferramenta específica")
                print("4. Voltar")
                
                opcao = input("\nEscolha uma opção (1-4): ").strip()
                
                if opcao == "1":
                    self._ver_detalhes_ferramenta(tool_detector, ferramentas)
                elif opcao == "2":
                    self._verificar_dependencias_sistema(tool_detector)
                elif opcao == "3":
                    self._testar_ferramenta_especifica(tool_detector, ferramentas)
                elif opcao == "4":
                    return
                else:
                    print("\n❌ Opção inválida!")
            
            input("\nPressione Enter para continuar...")
             
        except Exception as e:
            self.logger.log_error("list_tools", f"Erro ao listar ferramentas: {str(e)}", exception=e)
            self.cli.print_error(f"Erro ao listar ferramentas: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _ver_detalhes_ferramenta(self, tool_detector, ferramentas):
        """
        Exibe detalhes de uma ferramenta específica
        
        Args:
            tool_detector: Instância do ToolDetector
            ferramentas: Lista de ferramentas disponíveis
        """
        try:
            print("\n🔧 Digite o nome da ferramenta para ver detalhes:")
            nome = input("Nome da ferramenta: ").strip()
            
            if not nome:
                print("❌ Nome inválido!")
                input("Pressione Enter para continuar...")
                return
            
            # Buscar ferramenta na lista
            ferramenta_encontrada = None
            for ferramenta in ferramentas:
                if ferramenta.get('nome', '').lower() == nome.lower():
                    ferramenta_encontrada = ferramenta
                    break
            
            if not ferramenta_encontrada:
                print(f"❌ Ferramenta '{nome}' não encontrada!")
                input("Pressione Enter para continuar...")
                return
            
            # Obter status detalhado
            status_detalhado = tool_detector.verificar_status_ferramenta(nome)
            
            self.cli.clear_screen()
            print("\n" + "="*70)
            print(f"🔧 DETALHES DA FERRAMENTA: {nome.upper()}")
            print("="*70)
            
            # Informações básicas
            print(f"\n📋 INFORMAÇÕES BÁSICAS:")
            print(f"  Nome: {ferramenta_encontrada.get('nome', 'N/A')}")
            print(f"  Tipo: {ferramenta_encontrada.get('tipo', 'N/A')}")
            print(f"  Status: {ferramenta_encontrada.get('status', 'N/A')}")
            print(f"  Instalada: {'✅ Sim' if ferramenta_encontrada.get('instalada', False) else '❌ Não'}")
            print(f"  Funcional: {'✅ Sim' if ferramenta_encontrada.get('funcional', False) else '❌ Não'}")
            
            # Localização
            print(f"\n📁 LOCALIZAÇÃO:")
            print(f"  Caminho: {ferramenta_encontrada.get('caminho', 'N/A')}")
            if ferramenta_encontrada.get('arquivo_principal'):
                print(f"  Arquivo Principal: {ferramenta_encontrada.get('arquivo_principal')}")
            
            # Tamanho e data
            print(f"\n📊 INFORMAÇÕES TÉCNICAS:")
            tamanho = ferramenta_encontrada.get('tamanho', 0)
            print(f"  Tamanho: {self._formatar_tamanho(tamanho)}")
            
            ultima_mod = ferramenta_encontrada.get('ultima_modificacao', 0)
            if ultima_mod:
                import datetime
                data_mod = datetime.datetime.fromtimestamp(ultima_mod).strftime('%d/%m/%Y %H:%M:%S')
                print(f"  Última Modificação: {data_mod}")
            
            # Dependências
            print(f"\n🔗 DEPENDÊNCIAS:")
            print(f"  Requirements.txt: {'✅ Sim' if ferramenta_encontrada.get('tem_requirements', False) else '❌ Não'}")
            print(f"  Setup.py: {'✅ Sim' if ferramenta_encontrada.get('tem_setup', False) else '❌ Não'}")
            print(f"  Makefile: {'✅ Sim' if ferramenta_encontrada.get('tem_makefile', False) else '❌ Não'}")
            print(f"  Dockerfile: {'✅ Sim' if ferramenta_encontrada.get('tem_dockerfile', False) else '❌ Não'}")
            print(f"  README: {'✅ Sim' if ferramenta_encontrada.get('tem_readme', False) else '❌ Não'}")
            
            # Informações adicionais do script
            if ferramenta_encontrada.get('descricao'):
                print(f"\n📝 DESCRIÇÃO:")
                print(f"  {ferramenta_encontrada.get('descricao')}")
            
            if ferramenta_encontrada.get('versao'):
                print(f"\n🏷️ VERSÃO: {ferramenta_encontrada.get('versao')}")
            
            if ferramenta_encontrada.get('autor'):
                print(f"\n👤 AUTOR: {ferramenta_encontrada.get('autor')}")
            
            # Erros
            if status_detalhado.get('erro'):
                print(f"\n❌ ERRO:")
                print(f"  {status_detalhado.get('erro')}")
            
            print("\n" + "="*70)
            input("\nPressione Enter para continuar...")
            
        except Exception as e:
            print(f"❌ Erro ao ver detalhes da ferramenta: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _verificar_dependencias_sistema(self, tool_detector):
        """
        Verifica dependências do sistema
        
        Args:
            tool_detector: Instância do ToolDetector
        """
        try:
            self.cli.clear_screen()
            print("\n🔍 VERIFICANDO DEPENDÊNCIAS DO SISTEMA...")
            
            dependencias = tool_detector.verificar_dependencias_sistema()
            
            print("\n" + "="*60)
            print("🔗 DEPENDÊNCIAS DO SISTEMA")
            print("="*60)
            
            # Contar dependências instaladas
            total = len(dependencias)
            instaladas = len([dep for dep in dependencias.values() if dep.get('instalado', False)])
            
            print(f"\n📊 RESUMO: {instaladas}/{total} dependências instaladas")
            
            # Exibir cada dependência
            for nome, info in dependencias.items():
                status_icon = "✅" if info.get('instalado', False) else "❌"
                print(f"\n{status_icon} {nome.upper()}:")
                
                if info.get('instalado', False):
                    print(f"  Status: Instalado")
                    if info.get('versao'):
                        print(f"  Versão: {info.get('versao')}")
                    if info.get('comando'):
                        print(f"  Comando: {info.get('comando')}")
                else:
                    print(f"  Status: Não instalado")
                    if info.get('erro'):
                        print(f"  Erro: {info.get('erro')}")
            
            # Recomendações
            nao_instaladas = [nome for nome, info in dependencias.items() if not info.get('instalado', False)]
            
            if nao_instaladas:
                print(f"\n💡 RECOMENDAÇÕES:")
                print(f"As seguintes dependências não estão instaladas:")
                for dep in nao_instaladas:
                    print(f"  - {dep}")
                print(f"\nInstale essas dependências para melhor funcionamento das ferramentas.")
            else:
                print(f"\n✅ Todas as dependências principais estão instaladas!")
            
            print("\n" + "="*60)
            input("\nPressione Enter para continuar...")
            
        except Exception as e:
            print(f"❌ Erro ao verificar dependências: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _testar_ferramenta_especifica(self, tool_detector, ferramentas):
        """
        Testa uma ferramenta específica
        
        Args:
            tool_detector: Instância do ToolDetector
            ferramentas: Lista de ferramentas disponíveis
        """
        try:
            print("\n🧪 Digite o nome da ferramenta para testar:")
            nome = input("Nome da ferramenta: ").strip()
            
            if not nome:
                print("❌ Nome inválido!")
                input("Pressione Enter para continuar...")
                return
            
            # Buscar ferramenta na lista
            ferramenta_encontrada = None
            for ferramenta in ferramentas:
                if ferramenta.get('nome', '').lower() == nome.lower():
                    ferramenta_encontrada = ferramenta
                    break
            
            if not ferramenta_encontrada:
                print(f"❌ Ferramenta '{nome}' não encontrada!")
                input("Pressione Enter para continuar...")
                return
            
            print(f"\n🧪 Testando ferramenta '{nome}'...")
            
            # Verificar status detalhado (isso já faz alguns testes)
            status = tool_detector.verificar_status_ferramenta(nome)
            
            print("\n" + "="*50)
            print(f"🧪 RESULTADO DO TESTE: {nome.upper()}")
            print("="*50)
            
            print(f"\n📋 Status: {status.get('status', 'Desconhecido')}")
            print(f"🔧 Instalada: {'✅ Sim' if status.get('instalada', False) else '❌ Não'}")
            print(f"⚡ Funcional: {'✅ Sim' if status.get('funcional', False) else '❌ Não'}")
            
            if status.get('erro'):
                print(f"\n❌ ERRO ENCONTRADO:")
                print(f"  {status.get('erro')}")
                print(f"\n💡 SUGESTÕES:")
                print(f"  - Verifique se a ferramenta está corretamente instalada")
                print(f"  - Verifique as dependências necessárias")
                print(f"  - Consulte a documentação da ferramenta")
            else:
                print(f"\n✅ A ferramenta passou nos testes básicos!")
                print(f"\n💡 PRÓXIMOS PASSOS:")
                print(f"  - Execute um scan de teste para validar completamente")
                print(f"  - Verifique se todas as funcionalidades estão operacionais")
            
            print("\n" + "="*50)
            input("\nPressione Enter para continuar...")
            
        except Exception as e:
            print(f"❌ Erro ao testar ferramenta: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _instalar_ferramentas(self, engine):
        """
        Instala ferramentas faltantes.
        
        Args:
            engine: Instância do BugBountyEngine
        """
        try:
            self.cli.print_section_header("INSTALAR FERRAMENTAS")
            
            from src.tools.tool_detector import ToolDetector
            tool_detector = ToolDetector(logger=self.logger)
            
            # Usar o ToolDetector para obter o status mais recente
            ferramentas_instaladas = tool_detector.detectar_ferramentas_instaladas()
            
            ferramentas_config = self.config_manager.obter_ferramentas_disponiveis()
            
            nao_instaladas = []
            for categoria, info_categoria in ferramentas_config.items():
                if isinstance(info_categoria, dict) and 'tools' in info_categoria:
                    for nome, info_ferramenta in info_categoria.get('tools', {}).items():
                        if not any(f['nome'].lower() == nome.lower() for f in ferramentas_instaladas):
                            info_ferramenta['nome'] = nome
                            info_ferramenta['tipo'] = info_ferramenta.get('type', 'N/A')
                            nao_instaladas.append(info_ferramenta)

            if not nao_instaladas:
                self.cli.print_success("Todas as ferramentas já estão instaladas!")
                input("\nPressione Enter para continuar...")
                return

            opcoes = []
            for f in nao_instaladas:
                opcoes.append({
                    'text': f"{f['nome']} ({f.get('tipo', 'N/A')})",
                    'description': f.get('description', 'Sem descrição'),
                    'tool_name': f['nome']
                })
            
            opcoes.append({'text': 'Instalar todas as ferramentas acima', 'description': '', 'tool_name': 'all'})
            opcoes.append({'text': '← Voltar', 'description': '', 'tool_name': 'back'})

            selecao = self.menu_manager.menu_generico(
                "FERRAMENTAS PARA INSTALAR",
                opcoes,
                "Selecione uma ferramenta para instalar ou escolha 'Instalar todas'."
            )

            if selecao == 'back' or selecao is None:
                return

            ferramentas_para_instalar = []
            if selecao == 'all':
                ferramentas_para_instalar = [f['nome'] for f in nao_instaladas]
            else:
                ferramentas_para_instalar.append(selecao)

            for nome_ferramenta in ferramentas_para_instalar:
                self.cli.print_section_header(f"Instalando {nome_ferramenta}...")
                
                resultado = engine.tool_manager.instalar_ferramenta(nome_ferramenta)
                
                if resultado.get("sucesso"):
                    self.cli.print_success(f"  -> {resultado.get('mensagem')}")
                else:
                    self.cli.print_error(f"  -> Falha na instalação: {resultado.get('erro')}")
            
            self.cli.print_success("\nProcesso de instalação concluído.")
            input("Pressione Enter para continuar...")

        except Exception as e:
            self.logger.log_error("install_tools", f"Erro ao instalar ferramentas: {str(e)}", exception=e)
            self.cli.print_error(f"Ocorreu um erro inesperado: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _atualizar_ferramentas(self, engine):
        """
        Atualiza ferramentas existentes.
        
        Args:
            engine: Instância do BugBountyEngine
        """
        try:
            self.cli.print_section_header("ATUALIZAR FERRAMENTAS")
            
            from src.tools.tool_detector import ToolDetector
            tool_detector = ToolDetector(logger=self.logger)
            
            ferramentas = tool_detector.detectar_ferramentas_instaladas()
            
            if not ferramentas:
                self.cli.print_warning("Nenhuma ferramenta instalada para atualizar.")
                input("\nPressione Enter para continuar...")
                return

            opcoes = []
            for f in ferramentas:
                opcoes.append({
                    'text': f"{f['nome']} ({f.get('tipo', 'N/A')})",
                    'description': f"Caminho: {f.get('caminho', 'N/A')}",
                    'tool_name': f['nome']
                })
            
            opcoes.append({'text': 'Atualizar todas as ferramentas acima', 'description': '', 'tool_name': 'all'})
            opcoes.append({'text': '← Voltar', 'description': '', 'tool_name': 'back'})

            selecao = self.menu_manager.menu_generico(
                "FERRAMENTAS PARA ATUALIZAR",
                opcoes,
                "Selecione uma ferramenta para atualizar ou escolha 'Atualizar todas'."
            )

            if selecao == 'back' or selecao is None:
                return

            ferramentas_para_atualizar = []
            if selecao == 'all':
                ferramentas_para_atualizar = [f['nome'] for f in ferramentas]
            else:
                ferramentas_para_atualizar.append(selecao)

            for nome_ferramenta in ferramentas_para_atualizar:
                self.cli.print_section_header(f"Atualizando {nome_ferramenta}...")
                
                resultado = engine.tool_manager.atualizar_ferramenta(nome_ferramenta)
                
                if resultado.get("sucesso"):
                    self.cli.print_success(f"  -> {resultado.get('mensagem')}")
                else:
                    self.cli.print_error(f"  -> Falha na atualização: {resultado.get('erro')}")
            
            self.cli.print_success("\nProcesso de atualização concluído.")
            input("Pressione Enter para continuar...")

        except Exception as e:
            self.logger.log_error("update_tools", f"Erro ao atualizar ferramentas: {str(e)}", exception=e)
            self.cli.print_error(f"Ocorreu um erro inesperado: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _testar_ferramentas(self, engine):
        """
        Testa o funcionamento das ferramentas instaladas.
        
        Args:
            engine: Instância do BugBountyEngine
        """
        try:
            self.cli.print_section_header("TESTAR FERRAMENTAS")

            from src.tools.tool_detector import ToolDetector
            tool_detector = ToolDetector(logger=self.logger)
            
            ferramentas = tool_detector.detectar_ferramentas_instaladas()
            
            if not ferramentas:
                self.cli.print_warning("Nenhuma ferramenta instalada para testar.")
                input("\nPressione Enter para continuar...")
                return

            self.cli.print_info("Iniciando teste de todas as ferramentas instaladas...")
            
            resultados_teste = {}
            
            for ferramenta in ferramentas:
                nome_ferramenta = ferramenta['nome']
                self.cli.print_info(f"  Testando {nome_ferramenta}...")

                resultado = engine.tool_manager.testar_ferramenta(nome_ferramenta)
                resultados_teste[nome_ferramenta] = resultado

            self.cli.clear_screen()
            self.cli.print_section_header("RESULTADOS DO TESTE DE FERRAMENTAS")

            sucedidas = 0
            falhas = 0

            for nome, res in resultados_teste.items():
                if res.get('sucesso'):
                    print(f"  ✅ {nome}: SUCESSO")
                    sucedidas += 1
                else:
                    print(f"  ❌ {nome}: FALHA")
                    falhas += 1
            
            print("\n" + "="*50)
            for nome, res in resultados_teste.items():
                if not res.get('sucesso'):
                    print(f"\nDetalhes da falha para {nome}:")
                    print(f"  Erro: {res.get('erro')}")
                    if res.get('detalhes'):
                        print(f"  Detalhes: {res.get('detalhes')}")
            
            print("\n" + "="*50)
            self.cli.print_info(f"Resumo: {sucedidas} sucesso(s), {falhas} falha(s).")
            input("Pressione Enter para continuar...")

        except Exception as e:
            self.logger.log_error("test_tools", f"Erro ao testar ferramentas: {str(e)}", exception=e)
            self.cli.print_error(f"Ocorreu um erro inesperado: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _configuracoes(self):
        """
        Gerencia configurações do sistema
        """
        try:
            # Implementação básica para configurações
            print("\n⚙️ CONFIGURAÇÕES DO SISTEMA")
            print("="*50)
            print("Funcionalidade em desenvolvimento...")
            print("Em breve você poderá configurar:")
            print("- Timeouts de ferramentas")
            print("- Diretórios de saída")
            print("- Configurações de proxy")
            print("- Preferências de relatório")
            input("\nPressione Enter para continuar...")
                
        except Exception as e:
            self.logger.log_error("settings", f"Erro nas configurações: {str(e)}", exception=e)
            self.cli.print_error(f"Erro nas configurações: {str(e)}")
    
    def _executar_testes(self):
        """
        Executa testes automatizados do sistema
        """
        try:
            resultado = self.menu_manager.menu_executar_testes()
            
            if resultado.get('action') == 'system_test':
                resultados = self.automated_tests.executar_teste_sistema()
                self._exibir_resultados_testes(resultados)
            elif resultado.get('action') == 'tools_test':
                resultados = self.automated_tests.executar_teste_ferramentas()
                self._exibir_resultados_testes(resultados)
            elif resultado.get('action') == 'network_test':
                print("\n🌐 Teste de conectividade em desenvolvimento...")
                input("Pressione Enter para continuar...")
            elif resultado.get('action') == 'demo_test':
                resultados = self.automated_tests.executar_teste_demo()
                self._exibir_resultados_testes(resultados)
            elif resultado.get('action') == 'full_test':
                resultados = self.automated_tests.executar_teste_completo()
                self._exibir_resultados_testes(resultados)
                
        except Exception as e:
            self.logger.log_error("automated_tests", f"Erro nos testes automatizados: {str(e)}", exception=e)
            self.cli.print_error(f"Erro nos testes automatizados: {str(e)}")
    
    def _exibir_resultados_testes(self, resultados: Dict[str, Any]):
        """
        Exibe os resultados dos testes de forma formatada
        
        Args:
            resultados (Dict[str, Any]): Resultados dos testes
        """
        try:
            print("\n" + "="*60)
            print(f"RESULTADOS DO TESTE: {resultados.get('nome', 'Teste')}")  
            print("="*60)
            
            if resultados.get('sucesso', False):
                print("✅ Status: SUCESSO")
            else:
                print("❌ Status: FALHA")
            
            print(f"⏱️ Tempo de execução: {resultados.get('tempo_execucao', 'N/A')}")
            
            if 'testes' in resultados:
                print(f"📊 Testes executados: {len(resultados['testes'])}")
            
            if 'erros' in resultados and resultados['erros']:
                print("\n❌ Erros encontrados:")
                for erro in resultados['erros'][:5]:  # Mostrar apenas os primeiros 5
                    print(f"  - {erro}")
            
            print("="*60)
            input("\nPressione Enter para continuar...")
            
        except Exception as e:
            print(f"Erro ao exibir resultados: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _gerar_relatorio_estatisticas_detalhadas(self, metadata: Dict[str, Any]):
        """
        Gera relatório de estatísticas detalhadas
        
        Args:
            metadata (Dict[str, Any]): Metadados do relatório
        """
        try:
            from src.reports.report_generator import ReportGenerator
            
            print("\n📊 Gerando relatório de estatísticas detalhadas...")
            
            report_gen = ReportGenerator()
            scan_results = metadata.get('results', {})
            target = metadata.get('target', 'unknown')
            
            if scan_results:
                relatorio_path = report_gen.gerar_relatorio_estatisticas(
                    scan_results, target, metadata
                )
                print(f"✅ Relatório de estatísticas gerado: {relatorio_path}")
                
                # Perguntar se quer abrir o arquivo
                abrir = input("\nDeseja abrir o relatório? (s/n): ").strip().lower()
                if abrir == 's':
                    import os
                    try:
                        os.startfile(relatorio_path)
                    except Exception:
                        print(f"📁 Arquivo salvo em: {relatorio_path}")
            else:
                print("❌ Não há dados suficientes para gerar estatísticas detalhadas")
                
        except Exception as e:
            print(f"❌ Erro ao gerar relatório de estatísticas: {str(e)}")
            input("Pressione Enter para continuar...")
    
    def _exibir_estatisticas_avancadas_relatorio(self, metadata: Dict[str, Any]):
        """
        Exibe estatísticas avançadas de um relatório
        
        Args:
            metadata (Dict[str, Any]): Metadados do relatório
        """
        try:
            from src.reports.report_generator import ReportGenerator
            
            report_gen = ReportGenerator()
            scan_results = metadata.get('results', {})
            
            if scan_results:
                stats_avancadas = report_gen.gerar_estatisticas_avancadas(scan_results, metadata)
                
                print("\n" + "="*80)
                print("📊 ESTATÍSTICAS AVANÇADAS")
                print("="*80)
                
                # Resumo geral
                resumo = stats_avancadas.get('resumo_geral', {})
                print(f"\n📈 RESUMO GERAL:")
                print("-" * 60)
                print(f"  Total de Vulnerabilidades: {resumo.get('total_vulnerabilidades', 0)}")
                print(f"  Total de Ferramentas: {resumo.get('total_ferramentas', 0)}")
                print(f"  Tempo Total de Execução: {resumo.get('tempo_total_execucao', 0):.2f}s")
                print(f"  Taxa de Sucesso das Ferramentas: {resumo.get('taxa_sucesso_ferramentas', 0):.1f}%")
                
                # Vulnerabilidades por severidade
                vulns_sev = stats_avancadas.get('vulnerabilidades_por_severidade', {})
                if any(vulns_sev.values()):
                    print(f"\n🚨 VULNERABILIDADES POR SEVERIDADE:")
                    print("-" * 60)
                    print(f"  🔴 Críticas: {vulns_sev.get('critical', 0)}")
                    print(f"  🟠 Altas: {vulns_sev.get('high', 0)}")
                    print(f"  🟡 Médias: {vulns_sev.get('medium', 0)}")
                    print(f"  🟢 Baixas: {vulns_sev.get('low', 0)}")
                    print(f"  ℹ️  Informativas: {vulns_sev.get('info', 0)}")
                
                # Performance das ferramentas
                ferramentas_perf = stats_avancadas.get('ferramentas_performance', {})
                if ferramentas_perf:
                    print(f"\n⚡ PERFORMANCE DAS FERRAMENTAS:")
                    print("-" * 60)
                    for tool_name, perf in list(ferramentas_perf.items())[:10]:  # Top 10
                        status_icon = "✅" if perf.get('sucesso') else "❌"
                        print(f"  {status_icon} {tool_name}: {perf.get('tempo_execucao', 0):.2f}s ({perf.get('status', 'unknown')})")
                
                # Performance por fase
                fases_perf = stats_avancadas.get('fases_performance', {})
                if fases_perf:
                    print(f"\n🔄 PERFORMANCE POR FASE:")
                    print("-" * 60)
                    for phase_name, perf in fases_perf.items():
                        print(f"  [{phase_name.upper()}]")
                        print(f"    Tempo: {perf.get('tempo_execucao', 0):.2f}s")
                        print(f"    Ferramentas: {perf.get('ferramentas_executadas', 0)}")
                        print(f"    Vulnerabilidades: {perf.get('vulnerabilidades_encontradas', 0)}")
                        print(f"    Eficiência: {perf.get('eficiencia', 0):.3f} vulns/s")
                        print()
                
                print("\n" + "="*80)
                
                # Opções adicionais
                print("\n🔧 OPÇÕES:")
                print("  [G] Gerar relatório de estatísticas completo")
                print("  [V] Voltar")
                
                opcao = input("\nEscolha uma opção: ").strip().upper()
                
                if opcao == 'G':
                    self._gerar_relatorio_estatisticas_detalhadas(metadata)
            else:
                print("❌ Não há dados suficientes para gerar estatísticas avançadas")
                input("Pressione Enter para continuar...")
                
        except Exception as e:
            print(f"❌ Erro ao exibir estatísticas avançadas: {str(e)}")
            input("Pressione Enter para continuar...")


def criar_parser_argumentos():
    """
    Cria e configura o parser de argumentos da linha de comando
    
    Returns:
        argparse.ArgumentParser: Parser configurado
    """
    parser = argparse.ArgumentParser(
        description="BugBountyPy - Sistema Automatizado de Bug Bounty",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python bugbountypy.py -t example.com --fases recon,portscan
  python bugbountypy.py -t 192.168.1.1 --fases all --timeout 600
  python bugbountypy.py --listar-ferramentas
  python bugbountypy.py --verificar-deps
        """
    )
    
    # Argumentos principais
    parser.add_argument(
        "-t", "--target",
        help="Alvo para o scan (domínio ou IP)",
        type=str
    )
    
    parser.add_argument(
        "--fases",
        help="Fases para executar (separadas por vírgula, 'all' ou 'webscan')",
        type=str,
        default="all"
    )
    
    parser.add_argument(
        "--webscan",
        help="Executa scan web robusto e completo",
        action="store_true"
    )
    
    parser.add_argument(
        "--timeout",
        help="Timeout em segundos para cada ferramenta (padrão: 300)",
        type=int,
        default=300
    )
    
    parser.add_argument(
        "--output-format",
        help="Formato de saída do relatório",
        choices=["json", "xml", "pdf"],
        default="json"
    )
    
    # Argumentos de informação
    parser.add_argument(
        "--listar-ferramentas",
        help="Lista todas as ferramentas disponíveis",
        action="store_true"
    )
    
    parser.add_argument(
        "--verificar-deps",
        help="Verifica dependências do sistema",
        action="store_true"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        help="Modo verboso",
        action="store_true"
    )
    
    parser.add_argument(
        "--scan-profundo",
        help="Ativa scan profundo (mais agressivo)",
        action="store_true"
    )
    
    parser.add_argument(
        "--sem-subdominio",
        help="Desativa detecção de subdomínios (mais rápido)",
        action="store_true"
    )
    
    return parser


def main():
    """
    Função principal do programa
    """
    # Exibir banner
    # exibir_banner()  # Função não implementada
    print("\n" + "="*60)
    print("           BugBountyPy - Sistema de Bug Bounty")
    print("="*60 + "\n")
    
    # Parse dos argumentos
    parser = criar_parser_argumentos()
    args = parser.parse_args()
    
    # Inicializar sistema
    bugbounty = BugBountyPy()
    
    if not bugbounty.inicializar_sistema():
        print("❌ Falha na inicialização do sistema")
        sys.exit(1)
    
    # Verificar se deve usar modo interativo
    usar_modo_interativo = (
        not any([
            args.target, args.listar_ferramentas, args.verificar_deps
        ])
    )
    
    # Processar comandos
    try:
        if usar_modo_interativo:
            # Modo interativo
            bugbounty.executar_modo_interativo()
            
        elif args.listar_ferramentas:
            bugbounty.listar_ferramentas_disponiveis()
            
        elif args.verificar_deps:
            bugbounty.verificar_dependencias()
            
        elif args.target:
            # Verificar se é web scan específico
            if args.webscan or args.fases.lower() == "webscan":
                fases = ["webscan"]
            elif args.fases.lower() == "all":
                fases = ["recon", "portscan", "dirscan", "vulnscan", "exploit"]
            else:
                fases = [fase.strip() for fase in args.fases.split(",")]
            
            # Opções de execução
            opcoes = {
                "timeout": args.timeout,
                "output_format": args.output_format,
                "verbose": args.verbose,
                "scan_profundo": args.scan_profundo if hasattr(args, 'scan_profundo') else False,
                "deteccao_subdominio": not args.sem_subdominio if hasattr(args, 'sem_subdominio') else True,
                "gerar_relatorio_html": True,
                "gerar_relatorio_txt": True
            }
            
            # Executar scan
            sucesso = bugbounty.executar_scan(args.target, fases, opcoes)
            
            if sucesso:
                print(f"\n✅ Scan concluído com sucesso!")
                print(f"📁 Resultados salvos em: results/{bugbounty.scan_id}/")
            else:
                print("❌ Falha na execução do scan")
                sys.exit(1)
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n\n⚠ Scan interrompido pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Erro inesperado: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()