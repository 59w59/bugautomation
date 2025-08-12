#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Visualizador de Relatórios
Sistema para visualização e gerenciamento de relatórios de scans
"""

import os
import json
import glob
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from colorama import Fore, Style


class ReportViewer:
    """
    Gerenciador de visualização de relatórios do BugBountyPy
    """
    
    def __init__(self, results_dir: str = "results", logger=None):
        """
        Inicializa o visualizador de relatórios
        
        Args:
            results_dir (str): Diretório onde estão os resultados
            logger: Sistema de logging
        """
        self.results_dir = Path(results_dir)
        self.logger = logger
        
        # Criar diretório de resultados se não existir
        self.results_dir.mkdir(exist_ok=True)
    
    def listar_relatorios(self) -> List[Dict[str, Any]]:
        """
        Lista todos os relatórios disponíveis
        
        Returns:
            List[Dict[str, Any]]: Lista de relatórios com metadados
        """
        try:
            relatorios = []
            
            # Buscar por diretórios de scan
            scan_dirs = [d for d in self.results_dir.iterdir() if d.is_dir() and d.name.startswith('scan_')]
            
            for scan_dir in sorted(scan_dirs, key=lambda x: x.name, reverse=True):
                metadata_file = scan_dir / "scan_metadata.json"
                
                if metadata_file.exists():
                    try:
                        with open(metadata_file, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                        
                        # Calcular estatísticas do relatório
                        stats = self._calcular_estatisticas_relatorio(scan_dir, metadata)
                        
                        relatorio = {
                            'scan_id': metadata.get('scan_id', scan_dir.name),
                            'target': metadata.get('target', 'N/A'),
                            'data_scan': self._formatar_data(metadata.get('started_at')),
                            'fases': metadata.get('phases_requested', []),
                            'status': 'Concluído' if metadata.get('completed_at') else 'Incompleto',
                            'diretorio': str(scan_dir),
                            'tempo_execucao': self._calcular_tempo_total(metadata),
                            'vulnerabilidades': stats['vulnerabilidades'],
                            'ferramentas_executadas': stats['ferramentas'],
                            'arquivos_gerados': stats['arquivos']
                        }
                        
                        relatorios.append(relatorio)
                        
                    except Exception as e:
                        if self.logger:
                            self.logger.log_error("report_viewer", f"Erro ao processar metadata {metadata_file}: {str(e)}")
                        continue
                else:
                    # Relatório sem metadata - criar entrada básica
                    relatorio = {
                        'scan_id': scan_dir.name,
                        'target': 'N/A',
                        'data_scan': 'N/A',
                        'fases': [],
                        'status': 'Sem metadata',
                        'diretorio': str(scan_dir),
                        'tempo_execucao': 'N/A',
                        'vulnerabilidades': 0,
                        'ferramentas_executadas': 0,
                        'arquivos_gerados': len(list(scan_dir.rglob('*.*')))
                    }
                    
                    relatorios.append(relatorio)
            
            return relatorios
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("report_viewer", f"Erro ao listar relatórios: {str(e)}")
            return []
    
    def obter_detalhes_relatorio(self, scan_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtém detalhes completos de um relatório específico
        
        Args:
            scan_id (str): ID do scan
        
        Returns:
            Optional[Dict[str, Any]]: Detalhes do relatório ou None se não encontrado
        """
        try:
            scan_dir = self.results_dir / scan_id
            
            if not scan_dir.exists():
                return None
            
            metadata_file = scan_dir / "scan_metadata.json"
            
            if not metadata_file.exists():
                return {
                    'scan_id': scan_id,
                    'erro': 'Arquivo de metadata não encontrado',
                    'diretorio': str(scan_dir)
                }
            
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            # Coletar informações detalhadas
            detalhes = {
                'metadata': metadata,
                'arquivos_logs': self._listar_arquivos_logs(scan_dir),
                'arquivos_resultados': self._listar_arquivos_resultados(scan_dir),
                'relatorios_html': self._listar_relatorios_html(scan_dir),
                'estatisticas': self._calcular_estatisticas_detalhadas(scan_dir, metadata)
            }
            
            return detalhes
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("report_viewer", f"Erro ao obter detalhes do relatório {scan_id}: {str(e)}")
            return None
    
    def filtrar_relatorios(self, relatorios: List[Dict[str, Any]], filtros: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Filtra relatórios baseado em critérios
        
        Args:
            relatorios (List[Dict[str, Any]]): Lista de relatórios
            filtros (Dict[str, Any]): Critérios de filtro
        
        Returns:
            List[Dict[str, Any]]: Relatórios filtrados
        """
        try:
            relatorios_filtrados = relatorios.copy()
            
            # Filtro por alvo
            if filtros.get('target'):
                target_filter = filtros['target'].lower()
                relatorios_filtrados = [
                    r for r in relatorios_filtrados 
                    if target_filter in r.get('target', '').lower()
                ]
            
            # Filtro por status
            if filtros.get('status'):
                status_filter = filtros['status']
                relatorios_filtrados = [
                    r for r in relatorios_filtrados 
                    if r.get('status') == status_filter
                ]
            
            # Filtro por data (últimos N dias)
            if filtros.get('dias'):
                dias = int(filtros['dias'])
                data_limite = datetime.now().timestamp() - (dias * 24 * 60 * 60)
                
                relatorios_filtrados = [
                    r for r in relatorios_filtrados 
                    if self._data_scan_timestamp(r.get('data_scan', '')) >= data_limite
                ]
            
            # Filtro por fase
            if filtros.get('fase'):
                fase_filter = filtros['fase']
                relatorios_filtrados = [
                    r for r in relatorios_filtrados 
                    if fase_filter in r.get('fases', [])
                ]
            
            return relatorios_filtrados
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("report_viewer", f"Erro ao filtrar relatórios: {str(e)}")
            return relatorios
    
    def exportar_relatorio(self, scan_id: str, formato: str = 'json') -> Optional[str]:
        """
        Exporta um relatório em formato específico
        
        Args:
            scan_id (str): ID do scan
            formato (str): Formato de exportação (json, txt, csv)
        
        Returns:
            Optional[str]: Caminho do arquivo exportado ou None se erro
        """
        try:
            detalhes = self.obter_detalhes_relatorio(scan_id)
            
            if not detalhes:
                return None
            
            # Criar diretório de exportação
            export_dir = Path("exports")
            export_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if formato.lower() == 'json':
                arquivo_export = export_dir / f"{scan_id}_export_{timestamp}.json"
                with open(arquivo_export, 'w', encoding='utf-8') as f:
                    json.dump(detalhes, f, indent=2, ensure_ascii=False, default=str)
            
            elif formato.lower() == 'txt':
                arquivo_export = export_dir / f"{scan_id}_export_{timestamp}.txt"
                with open(arquivo_export, 'w', encoding='utf-8') as f:
                    self._escrever_relatorio_texto(f, detalhes)
            
            elif formato.lower() == 'csv':
                arquivo_export = export_dir / f"{scan_id}_export_{timestamp}.csv"
                self._exportar_csv(arquivo_export, detalhes)
            
            else:
                return None
            
            return str(arquivo_export)
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("report_viewer", f"Erro ao exportar relatório {scan_id}: {str(e)}")
            return None
    
    def _calcular_estatisticas_relatorio(self, scan_dir: Path, metadata: Dict[str, Any]) -> Dict[str, int]:
        """
        Calcula estatísticas básicas do relatório
        
        Args:
            scan_dir (Path): Diretório do scan
            metadata (Dict[str, Any]): Metadados do scan
        
        Returns:
            Dict[str, int]: Estatísticas calculadas
        """
        stats = {
            'vulnerabilidades': 0,
            'ferramentas': 0,
            'arquivos': 0
        }
        
        try:
            # Contar vulnerabilidades dos resultados das fases
            phase_results = metadata.get('phase_results', {})
            for phase_data in phase_results.values():
                if isinstance(phase_data, dict):
                    vulns = phase_data.get('vulnerabilities_found', [])
                    if isinstance(vulns, list):
                        stats['vulnerabilidades'] += len(vulns)
                    
                    tools = phase_data.get('tools_executed', [])
                    if isinstance(tools, list):
                        stats['ferramentas'] += len(tools)
            
            # Contar arquivos gerados
            stats['arquivos'] = len(list(scan_dir.rglob('*.*')))
            
        except Exception:
            pass
        
        return stats
    
    def _calcular_estatisticas_detalhadas(self, scan_dir: Path, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calcula estatísticas detalhadas do relatório
        
        Args:
            scan_dir (Path): Diretório do scan
            metadata (Dict[str, Any]): Metadados do scan
        
        Returns:
            Dict[str, Any]: Estatísticas detalhadas
        """
        stats = {
            'total_vulnerabilidades': 0,
            'vulnerabilidades_por_fase': {},
            'total_ferramentas': 0,
            'ferramentas_por_fase': {},
            'tempo_por_fase': {},
            'arquivos_por_tipo': {},
            'tamanho_total': 0
        }
        
        try:
            # Analisar resultados por fase
            phase_results = metadata.get('phase_results', {})
            for phase_name, phase_data in phase_results.items():
                if isinstance(phase_data, dict):
                    # Vulnerabilidades
                    vulns = phase_data.get('vulnerabilities_found', [])
                    if isinstance(vulns, list):
                        stats['vulnerabilidades_por_fase'][phase_name] = len(vulns)
                        stats['total_vulnerabilidades'] += len(vulns)
                    
                    # Ferramentas
                    tools = phase_data.get('tools_executed', [])
                    if isinstance(tools, list):
                        stats['ferramentas_por_fase'][phase_name] = len(tools)
                        stats['total_ferramentas'] += len(tools)
                    
                    # Tempo de execução
                    exec_time = phase_data.get('execution_time', 0)
                    stats['tempo_por_fase'][phase_name] = exec_time
            
            # Analisar arquivos por tipo
            for arquivo in scan_dir.rglob('*.*'):
                if arquivo.is_file():
                    extensao = arquivo.suffix.lower() or 'sem_extensao'
                    stats['arquivos_por_tipo'][extensao] = stats['arquivos_por_tipo'].get(extensao, 0) + 1
                    stats['tamanho_total'] += arquivo.stat().st_size
            
        except Exception:
            pass
        
        return stats
    
    def _listar_arquivos_logs(self, scan_dir: Path) -> List[str]:
        """
        Lista arquivos de log do scan
        
        Args:
            scan_dir (Path): Diretório do scan
        
        Returns:
            List[str]: Lista de arquivos de log
        """
        logs_dir = scan_dir / "logs"
        if logs_dir.exists():
            return [str(f.relative_to(scan_dir)) for f in logs_dir.rglob('*.*') if f.is_file()]
        return []
    
    def _listar_arquivos_resultados(self, scan_dir: Path) -> List[str]:
        """
        Lista arquivos de resultados do scan
        
        Args:
            scan_dir (Path): Diretório do scan
        
        Returns:
            List[str]: Lista de arquivos de resultados
        """
        raw_output_dir = scan_dir / "raw_output"
        if raw_output_dir.exists():
            return [str(f.relative_to(scan_dir)) for f in raw_output_dir.rglob('*.*') if f.is_file()]
        return []
    
    def _listar_relatorios_html(self, scan_dir: Path) -> List[str]:
        """
        Lista relatórios HTML do scan
        
        Args:
            scan_dir (Path): Diretório do scan
        
        Returns:
            List[str]: Lista de relatórios HTML
        """
        reports_dir = scan_dir / "reports"
        if reports_dir.exists():
            return [str(f.relative_to(scan_dir)) for f in reports_dir.rglob('*.html') if f.is_file()]
        return []
    
    def _formatar_data(self, data_str: str) -> str:
        """
        Formata string de data para exibição
        
        Args:
            data_str (str): String de data ISO
        
        Returns:
            str: Data formatada
        """
        try:
            if not data_str:
                return 'N/A'
            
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
    
    def _calcular_tempo_total(self, metadata: Dict[str, Any]) -> str:
        """
        Calcula tempo total de execução do scan
        
        Args:
            metadata (Dict[str, Any]): Metadados do scan
        
        Returns:
            str: Tempo formatado
        """
        try:
            started = metadata.get('started_at')
            completed = metadata.get('completed_at')
            
            if not started or not completed:
                return 'N/A'
            
            # Parsear datas
            for fmt in ['%Y-%m-%dT%H:%M:%S.%f', '%Y-%m-%dT%H:%M:%S']:
                try:
                    start_dt = datetime.strptime(started, fmt)
                    end_dt = datetime.strptime(completed, fmt)
                    
                    duration = end_dt - start_dt
                    total_seconds = duration.total_seconds()
                    
                    if total_seconds < 60:
                        return f"{total_seconds:.1f}s"
                    elif total_seconds < 3600:
                        return f"{total_seconds/60:.1f}m"
                    else:
                        return f"{total_seconds/3600:.1f}h"
                        
                except ValueError:
                    continue
            
            return 'N/A'
            
        except Exception:
            return 'N/A'
    
    def _data_scan_timestamp(self, data_str: str) -> float:
        """
        Converte string de data para timestamp
        
        Args:
            data_str (str): String de data
        
        Returns:
            float: Timestamp
        """
        try:
            if not data_str or data_str == 'N/A':
                return 0.0
            
            # Tentar parsear formato brasileiro
            dt = datetime.strptime(data_str, '%d/%m/%Y %H:%M:%S')
            return dt.timestamp()
            
        except Exception:
            return 0.0
    
    def _escrever_relatorio_texto(self, arquivo, detalhes: Dict[str, Any]):
        """
        Escreve relatório em formato texto
        
        Args:
            arquivo: Arquivo aberto para escrita
            detalhes (Dict[str, Any]): Detalhes do relatório
        """
        metadata = detalhes.get('metadata', {})
        stats = detalhes.get('estatisticas', {})
        
        arquivo.write("=" * 60 + "\n")
        arquivo.write("RELATÓRIO DE SCAN - BUGBOUNTYPY\n")
        arquivo.write("=" * 60 + "\n\n")
        
        arquivo.write(f"Scan ID: {metadata.get('scan_id', 'N/A')}\n")
        arquivo.write(f"Alvo: {metadata.get('target', 'N/A')}\n")
        arquivo.write(f"Data de Início: {self._formatar_data(metadata.get('started_at', ''))}\n")
        arquivo.write(f"Data de Conclusão: {self._formatar_data(metadata.get('completed_at', ''))}\n")
        arquivo.write(f"Fases Executadas: {', '.join(metadata.get('phases_requested', []))}\n")
        arquivo.write(f"Tempo Total: {self._calcular_tempo_total(metadata)}\n\n")
        
        arquivo.write("ESTATÍSTICAS:\n")
        arquivo.write("-" * 20 + "\n")
        arquivo.write(f"Total de Vulnerabilidades: {stats.get('total_vulnerabilidades', 0)}\n")
        arquivo.write(f"Total de Ferramentas: {stats.get('total_ferramentas', 0)}\n")
        arquivo.write(f"Tamanho Total: {stats.get('tamanho_total', 0)} bytes\n\n")
        
        # Resultados por fase
        phase_results = metadata.get('phase_results', {})
        if phase_results:
            arquivo.write("RESULTADOS POR FASE:\n")
            arquivo.write("-" * 30 + "\n")
            
            for phase_name, phase_data in phase_results.items():
                arquivo.write(f"\n[{phase_name.upper()}]\n")
                if isinstance(phase_data, dict):
                    arquivo.write(f"  Tempo de Execução: {phase_data.get('execution_time', 0):.2f}s\n")
                    arquivo.write(f"  Ferramentas: {len(phase_data.get('tools_executed', []))}\n")
                    arquivo.write(f"  Vulnerabilidades: {len(phase_data.get('vulnerabilities_found', []))}\n")
        
        arquivo.write("\n" + "=" * 60 + "\n")
    
    def _exportar_csv(self, arquivo_path: Path, detalhes: Dict[str, Any]):
        """
        Exporta relatório em formato CSV
        
        Args:
            arquivo_path (Path): Caminho do arquivo CSV
            detalhes (Dict[str, Any]): Detalhes do relatório
        """
        import csv
        
        metadata = detalhes.get('metadata', {})
        stats = detalhes.get('estatisticas', {})
        
        with open(arquivo_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Cabeçalho
            writer.writerow(['Campo', 'Valor'])
            
            # Dados básicos
            writer.writerow(['Scan ID', metadata.get('scan_id', 'N/A')])
            writer.writerow(['Alvo', metadata.get('target', 'N/A')])
            writer.writerow(['Data Início', self._formatar_data(metadata.get('started_at', ''))])
            writer.writerow(['Data Conclusão', self._formatar_data(metadata.get('completed_at', ''))])
            writer.writerow(['Fases', ', '.join(metadata.get('phases_requested', []))])
            writer.writerow(['Tempo Total', self._calcular_tempo_total(metadata)])
            
            # Estatísticas
            writer.writerow(['Total Vulnerabilidades', stats.get('total_vulnerabilidades', 0)])
            writer.writerow(['Total Ferramentas', stats.get('total_ferramentas', 0)])
            writer.writerow(['Tamanho Total (bytes)', stats.get('tamanho_total', 0)])