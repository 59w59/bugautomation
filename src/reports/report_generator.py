#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Gerador de Relatórios
Gera relatórios detalhados dos resultados dos scans
"""

import os
import json
import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from jinja2 import Template, Environment, FileSystemLoader


class ReportGenerator:
    """
    Gerador de relatórios para o BugBountyPy
    """
    
    def __init__(self, config: Dict[str, Any], results_dir: str = "results"):
        """
        Inicializa o gerador de relatórios
        
        Args:
            config (Dict[str, Any]): Configurações do sistema
            results_dir (str): Diretório de resultados
        """
        self.config = config
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)
        
        # Configurações de relatório
        self.report_config = config.get('reporting', {})
        self.severity_colors = self.report_config.get('severity_levels', {
            'critical': '#FF0000',
            'high': '#FF6600',
            'medium': '#FFCC00',
            'low': '#00FF00',
            'info': '#0066FF'
        })
        
        # Templates de relatório
        self.templates_dir = Path(__file__).parent / "templates"
        self.templates_dir.mkdir(exist_ok=True)
        
        # Criar templates padrão se não existirem
        self._create_default_templates()
        
        # Configurar Jinja2
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=True
        )
    
    def _create_default_templates(self):
        """
        Cria templates padrão de relatório
        """
        # Template HTML principal
        html_template = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ report.title }} - BugBountyPy</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header .subtitle {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .summary-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            border-left: 4px solid #667eea;
        }
        
        .summary-card h3 {
            color: #667eea;
            margin-bottom: 10px;
        }
        
        .summary-card .number {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }
        
        .section {
            background: white;
            margin-bottom: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .section-header {
            background: #667eea;
            color: white;
            padding: 20px;
            font-size: 1.3em;
            font-weight: bold;
        }
        
        .section-content {
            padding: 20px;
        }
        
        .vulnerability {
            border: 1px solid #ddd;
            border-radius: 5px;
            margin-bottom: 15px;
            overflow: hidden;
        }
        
        .vulnerability-header {
            padding: 15px;
            font-weight: bold;
            cursor: pointer;
        }
        
        .vulnerability-content {
            padding: 15px;
            border-top: 1px solid #ddd;
            background: #f9f9f9;
        }
        
        .severity-critical { background-color: #ffebee; border-left: 4px solid #f44336; }
        .severity-high { background-color: #fff3e0; border-left: 4px solid #ff9800; }
        .severity-medium { background-color: #fffde7; border-left: 4px solid #ffeb3b; }
        .severity-low { background-color: #e8f5e8; border-left: 4px solid #4caf50; }
        .severity-info { background-color: #e3f2fd; border-left: 4px solid #2196f3; }
        
        .table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        
        .table th,
        .table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        
        .table th {
            background-color: #f5f5f5;
            font-weight: bold;
        }
        
        .table tr:hover {
            background-color: #f9f9f9;
        }
        
        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
            color: white;
        }
        
        .badge-critical { background-color: #f44336; }
        .badge-high { background-color: #ff9800; }
        .badge-medium { background-color: #ffeb3b; color: #333; }
        .badge-low { background-color: #4caf50; }
        .badge-info { background-color: #2196f3; }
        
        .footer {
            text-align: center;
            padding: 20px;
            color: #666;
            border-top: 1px solid #ddd;
            margin-top: 30px;
        }
        
        .code {
            background: #f4f4f4;
            padding: 10px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            overflow-x: auto;
        }
        
        .timeline {
            position: relative;
            padding-left: 30px;
        }
        
        .timeline::before {
            content: '';
            position: absolute;
            left: 15px;
            top: 0;
            bottom: 0;
            width: 2px;
            background: #667eea;
        }
        
        .timeline-item {
            position: relative;
            margin-bottom: 20px;
            background: white;
            padding: 15px;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .timeline-item::before {
            content: '';
            position: absolute;
            left: -22px;
            top: 20px;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>{{ report.title }}</h1>
            <div class="subtitle">{{ report.subtitle }}</div>
            <div style="margin-top: 15px; font-size: 0.9em;">
                <strong>Alvo:</strong> {{ report.target }} | 
                <strong>Data:</strong> {{ report.date }} | 
                <strong>Duração:</strong> {{ report.duration }}
            </div>
        </div>
        
        <!-- Resumo Executivo -->
        <div class="summary">
            <div class="summary-card">
                <h3>Subdomínios</h3>
                <div class="number">{{ report.summary.total_subdomains }}</div>
            </div>
            <div class="summary-card">
                <h3>Portas Abertas</h3>
                <div class="number">{{ report.summary.total_ports }}</div>
            </div>
            <div class="summary-card">
                <h3>Vulnerabilidades</h3>
                <div class="number">{{ report.summary.total_vulnerabilities }}</div>
            </div>
            <div class="summary-card">
                <h3>Ferramentas Usadas</h3>
                <div class="number">{{ report.summary.total_tools }}</div>
            </div>
        </div>
        
        <!-- Vulnerabilidades -->
        {% if report.vulnerabilities %}
        <div class="section">
            <div class="section-header">🐛 Vulnerabilidades Encontradas</div>
            <div class="section-content">
                {% for vuln in report.vulnerabilities %}
                <div class="vulnerability severity-{{ vuln.severity.lower() }}">
                    <div class="vulnerability-header">
                        <span class="badge badge-{{ vuln.severity.lower() }}">{{ vuln.severity.upper() }}</span>
                        {{ vuln.title }}
                    </div>
                    <div class="vulnerability-content">
                        <p><strong>Descrição:</strong> {{ vuln.description }}</p>
                        {% if vuln.url %}<p><strong>URL:</strong> <code>{{ vuln.url }}</code></p>{% endif %}
                        {% if vuln.tool %}<p><strong>Ferramenta:</strong> {{ vuln.tool }}</p>{% endif %}
                        {% if vuln.recommendation %}<p><strong>Recomendação:</strong> {{ vuln.recommendation }}</p>{% endif %}
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}
        
        <!-- Subdomínios -->
        {% if report.subdomains %}
        <div class="section">
            <div class="section-header">🎯 Subdomínios Descobertos</div>
            <div class="section-content">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Subdomínio</th>
                            <th>IP</th>
                            <th>Ferramenta</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for subdomain in report.subdomains %}
                        <tr>
                            <td><code>{{ subdomain.name }}</code></td>
                            <td>{{ subdomain.ip or 'N/A' }}</td>
                            <td>{{ subdomain.tool }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        {% endif %}
        
        <!-- Portas -->
        {% if report.ports %}
        <div class="section">
            <div class="section-header">🔑 Portas Abertas</div>
            <div class="section-content">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Porta</th>
                            <th>Protocolo</th>
                            <th>Serviço</th>
                            <th>Versão</th>
                            <th>Host</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for port in report.ports %}
                        <tr>
                            <td><strong>{{ port.number }}</strong></td>
                            <td>{{ port.protocol }}</td>
                            <td>{{ port.service or 'Desconhecido' }}</td>
                            <td>{{ port.version or 'N/A' }}</td>
                            <td><code>{{ port.host }}</code></td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        {% endif %}
        
        <!-- Timeline de Execução -->
        {% if report.timeline %}
        <div class="section">
            <div class="section-header">⏱️ Timeline de Execução</div>
            <div class="section-content">
                <div class="timeline">
                    {% for event in report.timeline %}
                    <div class="timeline-item">
                        <strong>{{ event.time }}</strong> - {{ event.description }}
                        {% if event.details %}<br><small>{{ event.details }}</small>{% endif %}
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>
        {% endif %}
        
        <!-- Ferramentas Utilizadas -->
        {% if report.tools_used %}
        <div class="section">
            <div class="section-header">⚙️ Ferramentas Utilizadas</div>
            <div class="section-content">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Ferramenta</th>
                            <th>Categoria</th>
                            <th>Status</th>
                            <th>Duração</th>
                            <th>Resultados</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for tool in report.tools_used %}
                        <tr>
                            <td><strong>{{ tool.name }}</strong></td>
                            <td>{{ tool.category }}</td>
                            <td>
                                {% if tool.status == 'completed' %}
                                    <span class="badge badge-low">Concluído</span>
                                {% elif tool.status == 'failed' %}
                                    <span class="badge badge-critical">Falhou</span>
                                {% else %}
                                    <span class="badge badge-medium">{{ tool.status }}</span>
                                {% endif %}
                            </td>
                            <td>{{ tool.duration }}s</td>
                            <td>{{ tool.results_count or 0 }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        {% endif %}
        
        <!-- Rodapé -->
        <div class="footer">
            <p>Relatório gerado por <strong>BugBountyPy v1.0</strong></p>
            <p>Sistema Automatizado de Bug Bounty | {{ report.generation_time }}</p>
        </div>
    </div>
</body>
</html>
        '''
        
        # Salvar template HTML
        html_template_path = self.templates_dir / "report.html"
        if not html_template_path.exists():
            with open(html_template_path, 'w', encoding='utf-8') as f:
                f.write(html_template)
    
    def generate_report(self, scan_results: Dict[str, Any], target: str, 
                       session_metadata: Dict[str, Any] = None) -> Dict[str, str]:
        """
        Gera relatório completo dos resultados
        
        Args:
            scan_results (Dict[str, Any]): Resultados do scan
            target (str): Alvo do scan
            session_metadata (Dict[str, Any]): Metadados da sessão
        
        Returns:
            Dict[str, str]: Caminhos dos relatórios gerados
        """
        # Processar dados para o relatório
        report_data = self._process_scan_results(scan_results, target, session_metadata)
        
        # Gerar relatórios em diferentes formatos
        generated_reports = {}
        
        # Relatório HTML
        if 'html' in self.report_config.get('export_formats', ['html']):
            html_path = self._generate_html_report(report_data)
            generated_reports['html'] = html_path
        
        # Relatório JSON
        if 'json' in self.report_config.get('export_formats', ['json']):
            json_path = self._generate_json_report(report_data)
            generated_reports['json'] = json_path
        
        # Relatório de texto
        if 'txt' in self.report_config.get('export_formats', []):
            txt_path = self._generate_text_report(report_data)
            generated_reports['txt'] = txt_path
        
        return generated_reports
    
    def _process_scan_results(self, scan_results: Dict[str, Any], target: str,
                             session_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Processa os resultados do scan para o formato do relatório
        """
        now = datetime.datetime.now()
        
        # Dados básicos do relatório
        report_data = {
            'title': f'Relatório de Bug Bounty - {target}',
            'subtitle': 'Análise Automatizada de Segurança',
            'target': target,
            'date': now.strftime('%d/%m/%Y %H:%M:%S'),
            'generation_time': now.strftime('%d/%m/%Y às %H:%M:%S'),
            'duration': 'N/A',
            'summary': {
                'total_subdomains': 0,
                'total_ports': 0,
                'total_vulnerabilities': 0,
                'total_tools': 0
            },
            'vulnerabilities': [],
            'subdomains': [],
            'ports': [],
            'timeline': [],
            'tools_used': []
        }
        
        # Processar metadados da sessão
        if session_metadata:
            if 'start_time' in session_metadata and 'end_time' in session_metadata:
                try:
                    start = datetime.datetime.fromisoformat(session_metadata['start_time'])
                    end = datetime.datetime.fromisoformat(session_metadata['end_time'])
                    duration = end - start
                    report_data['duration'] = str(duration).split('.')[0]  # Remove microsegundos
                except Exception:
                    pass
            
            # Atualizar contadores do resumo
            report_data['summary'].update({
                'total_subdomains': session_metadata.get('total_subdomains', 0),
                'total_ports': session_metadata.get('total_ports', 0),
                'total_vulnerabilities': session_metadata.get('total_vulnerabilities', 0),
                'total_tools': len(session_metadata.get('tools_executed', []))
            })
            
            # Processar ferramentas executadas
            for tool_exec in session_metadata.get('tools_executed', []):
                report_data['tools_used'].append({
                    'name': tool_exec.get('tool', 'Desconhecida'),
                    'category': 'N/A',
                    'status': tool_exec.get('status', 'unknown'),
                    'duration': tool_exec.get('duration', 0),
                    'results_count': 0
                })
        
        # Processar resultados por ferramenta
        for tool_name, results in scan_results.items():
            if not isinstance(results, dict):
                continue
            
            # Processar subdomínios
            if 'subdomains' in results:
                for subdomain in results['subdomains']:
                    report_data['subdomains'].append({
                        'name': subdomain,
                        'ip': results.get('ips', [None])[0] if 'ips' in results else None,
                        'tool': tool_name
                    })
            
            # Processar portas
            if 'ports' in results:
                for port in results['ports']:
                    port_parts = port.split('/')
                    port_number = port_parts[0] if port_parts else port
                    protocol = port_parts[1] if len(port_parts) > 1 else 'tcp'
                    
                    report_data['ports'].append({
                        'number': port_number,
                        'protocol': protocol,
                        'service': None,
                        'version': None,
                        'host': target
                    })
            
            # Processar serviços (do Nmap)
            if 'services' in results:
                for service in results['services']:
                    if isinstance(service, dict):
                        port_info = service.get('port', '').split('/')
                        port_number = port_info[0] if port_info else 'N/A'
                        protocol = port_info[1] if len(port_info) > 1 else 'tcp'
                        
                        report_data['ports'].append({
                            'number': port_number,
                            'protocol': protocol,
                            'service': service.get('name', 'Desconhecido'),
                            'version': service.get('version', 'N/A'),
                            'host': target
                        })
            
            # Processar vulnerabilidades
            if 'vulnerabilities' in results:
                for vuln in results['vulnerabilities']:
                    if isinstance(vuln, dict):
                        report_data['vulnerabilities'].append({
                            'title': vuln.get('type', 'Vulnerabilidade Detectada'),
                            'description': vuln.get('description', 'Sem descrição disponível'),
                            'severity': vuln.get('severity', 'info').lower(),
                            'url': vuln.get('url', ''),
                            'tool': tool_name,
                            'recommendation': self._get_recommendation(vuln.get('type', ''))
                        })
            
            # Processar exploits bem-sucedidos
            if 'exploit_successful' in results and results['exploit_successful']:
                report_data['vulnerabilities'].append({
                    'title': f'Exploit Bem-sucedido - {tool_name}',
                    'description': results.get('details', 'Exploit executado com sucesso'),
                    'severity': 'critical',
                    'url': target,
                    'tool': tool_name,
                    'recommendation': 'Aplicar patches de segurança imediatamente'
                })
        
        return report_data
    
    def _get_recommendation(self, vuln_type: str) -> str:
        """
        Retorna recomendação baseada no tipo de vulnerabilidade
        """
        recommendations = {
            'Directory/File Found': 'Verificar se o arquivo/diretório deve estar acessível publicamente',
            'SQL Injection': 'Implementar prepared statements e validação de entrada',
            'XSS': 'Implementar sanitização de entrada e Content Security Policy',
            'CSRF': 'Implementar tokens CSRF e verificação de origem',
            'Directory Traversal': 'Validar e sanitizar caminhos de arquivo',
            'Remote Code Execution': 'Aplicar patches de segurança imediatamente',
            'Authentication Bypass': 'Revisar mecanismos de autenticação e autorização'
        }
        
        return recommendations.get(vuln_type, 'Revisar e aplicar medidas de segurança apropriadas')
    
    def _generate_html_report(self, report_data: Dict[str, Any]) -> str:
        """
        Gera relatório em formato HTML
        """
        template = self.jinja_env.get_template('report.html')
        html_content = template.render(report=report_data)
        
        # Salvar arquivo HTML
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"bugbounty_report_{timestamp}.html"
        filepath = self.results_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(filepath)
    
    def gerar_relatorio_completo(self, scan_metadata: Dict[str, Any], resultado_dir: str, output_format: str = "json"):
        """
        Gera relatório completo baseado nos metadados do scan
        
        Args:
            scan_metadata (Dict[str, Any]): Metadados do scan
            resultado_dir (str): Diretório de resultados
            output_format (str): Formato de saída (json, html, txt)
        
        Returns:
            str: Caminho do relatório gerado
        """
        try:
            # Extrair informações dos metadados
            target = scan_metadata.get('target', 'N/A')
            scan_results = scan_metadata.get('results', {})
            
            # Gerar relatório usando o método existente
            generated_reports = self.generate_report(scan_results, target, scan_metadata)
            
            # Retornar o caminho do formato solicitado
            if output_format in generated_reports:
                return generated_reports[output_format]
            elif generated_reports:
                # Se o formato solicitado não existe, retornar o primeiro disponível
                return list(generated_reports.values())[0]
            else:
                # Se nenhum relatório foi gerado, criar um básico
                return self._generate_basic_report(scan_metadata, resultado_dir, output_format)
                
        except Exception as e:
            # Em caso de erro, criar um relatório de erro
            error_report = {
                'error': f'Erro ao gerar relatório: {str(e)}',
                'scan_metadata': scan_metadata,
                'timestamp': datetime.datetime.now().isoformat()
            }
            
            error_file = Path(resultado_dir) / f"error_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(error_file, 'w', encoding='utf-8') as f:
                json.dump(error_report, f, indent=2, ensure_ascii=False)
            
            return str(error_file)
    
    def _generate_basic_report(self, scan_metadata: Dict[str, Any], resultado_dir: str, output_format: str) -> str:
        """
        Gera um relatório básico quando não há dados suficientes
        
        Args:
            scan_metadata (Dict[str, Any]): Metadados do scan
            resultado_dir (str): Diretório de resultados
            output_format (str): Formato de saída
        
        Returns:
            str: Caminho do relatório gerado
        """
        basic_data = {
            'title': f'Relatório de Bug Bounty - {scan_metadata.get("target", "N/A")}',
            'subtitle': 'Análise Automatizada de Segurança',
            'target': scan_metadata.get('target', 'N/A'),
            'date': datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
            'summary': {
                'total_subdomains': 0,
                'total_ports': 0,
                'total_vulnerabilities': 0,
                'total_tools': 0
            },
            'vulnerabilities': [],
            'subdomains': [],
            'ports': [],
            'tools_used': []
        }
        
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"bugbounty_report_{timestamp}.{output_format}"
        filepath = Path(resultado_dir) / filename
        
        if output_format == 'json':
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(basic_data, f, indent=2, ensure_ascii=False)
        else:
            # Para outros formatos, salvar como texto
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"Relatório Básico - {basic_data['target']}\n")
                f.write(f"Data: {basic_data['date']}\n")
                f.write("Nenhum resultado encontrado.\n")
        
        return str(filepath)
    
    def _generate_json_report(self, report_data: Dict[str, Any]) -> str:
        """
        Gera relatório em formato JSON
        """
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"bugbounty_report_{timestamp}.json"
        filepath = self.results_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def _generate_text_report(self, report_data: Dict[str, Any]) -> str:
        """
        Gera relatório em formato texto
        """
        lines = []
        lines.append("=" * 80)
        lines.append(f"  {report_data['title']}")
        lines.append(f"  {report_data['subtitle']}")
        lines.append("=" * 80)
        lines.append(f"Alvo: {report_data['target']}")
        lines.append(f"Data: {report_data['date']}")
        lines.append(f"Duração: {report_data['duration']}")
        lines.append("")
        
        # Resumo
        lines.append("RESUMO EXECUTIVO")
        lines.append("-" * 40)
        lines.append(f"Subdomínios encontrados: {report_data['summary']['total_subdomains']}")
        lines.append(f"Portas abertas: {report_data['summary']['total_ports']}")
        lines.append(f"Vulnerabilidades: {report_data['summary']['total_vulnerabilities']}")
        lines.append(f"Ferramentas utilizadas: {report_data['summary']['total_tools']}")
        lines.append("")
        
        # Vulnerabilidades
        if report_data['vulnerabilities']:
            lines.append("VULNERABILIDADES ENCONTRADAS")
            lines.append("-" * 40)
            for i, vuln in enumerate(report_data['vulnerabilities'], 1):
                lines.append(f"{i}. {vuln['title']} [{vuln['severity'].upper()}]")
                lines.append(f"   Descrição: {vuln['description']}")
                lines.append(f"   Ferramenta: {vuln['tool']}")
                if vuln['url']:
                    lines.append(f"   URL: {vuln['url']}")
                lines.append(f"   Recomendação: {vuln['recommendation']}")
                lines.append("")
        
        # Subdomínios
        if report_data['subdomains']:
            lines.append("SUBDOMÍNIOS DESCOBERTOS")
            lines.append("-" * 40)
            for subdomain in report_data['subdomains']:
                ip_info = f" ({subdomain['ip']})" if subdomain['ip'] else ""
                lines.append(f"• {subdomain['name']}{ip_info} - {subdomain['tool']}")
            lines.append("")
        
        # Portas
        if report_data['ports']:
            lines.append("PORTAS ABERTAS")
            lines.append("-" * 40)
            for port in report_data['ports']:
                service_info = f" ({port['service']})" if port['service'] else ""
                lines.append(f"• {port['number']}/{port['protocol']}{service_info}")
            lines.append("")
        
        # Ferramentas
        if report_data['tools_used']:
            lines.append("FERRAMENTAS UTILIZADAS")
            lines.append("-" * 40)
            for tool in report_data['tools_used']:
                lines.append(f"• {tool['name']} - {tool['status']} ({tool['duration']}s)")
            lines.append("")
        
        lines.append("=" * 80)
        lines.append(f"Relatório gerado por BugBountyPy v1.0 em {report_data['generation_time']}")
        lines.append("=" * 80)
        
        # Salvar arquivo de texto
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"bugbounty_report_{timestamp}.txt"
        filepath = self.results_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        return str(filepath)
    
    def generate_summary_report(self, multiple_scans: List[Dict[str, Any]]) -> str:
        """
        Gera relatório resumido de múltiplos scans
        
        Args:
            multiple_scans (List[Dict[str, Any]]): Lista de resultados de scans
        
        Returns:
            str: Caminho do relatório gerado
        """
        summary_data = {
            'title': 'Relatório Consolidado de Bug Bounty',
            'total_scans': len(multiple_scans),
            'total_targets': len(set(scan.get('target', '') for scan in multiple_scans)),
            'total_vulnerabilities': sum(len(scan.get('vulnerabilities', [])) for scan in multiple_scans),
            'scans': multiple_scans
        }
        
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"consolidated_report_{timestamp}.json"
        filepath = self.results_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def gerar_estatisticas_avancadas(self, scan_results: Dict[str, Any], session_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Gera estatísticas avançadas do scan incluindo análise por severidade e performance
        
        Args:
            scan_results (Dict[str, Any]): Resultados do scan
            session_metadata (Dict[str, Any]): Metadados da sessão
        
        Returns:
            Dict[str, Any]: Estatísticas avançadas
        """
        stats = {
            'vulnerabilidades_por_severidade': {
                'critical': 0,
                'high': 0,
                'medium': 0,
                'low': 0,
                'info': 0
            },
            'ferramentas_performance': {},
            'fases_performance': {},
            'resumo_geral': {
                'total_vulnerabilidades': 0,
                'total_ferramentas': 0,
                'tempo_total_execucao': 0,
                'taxa_sucesso_ferramentas': 0
            }
        }
        
        # Analisar vulnerabilidades por severidade
        for tool_name, results in scan_results.items():
            if isinstance(results, dict) and 'vulnerabilities' in results:
                for vuln in results['vulnerabilities']:
                    if isinstance(vuln, dict):
                        severity = vuln.get('severity', 'info').lower()
                        if severity in stats['vulnerabilidades_por_severidade']:
                            stats['vulnerabilidades_por_severidade'][severity] += 1
                        stats['resumo_geral']['total_vulnerabilidades'] += 1
        
        # Analisar performance das ferramentas
        if session_metadata:
            tools_executed = session_metadata.get('tools_executed', [])
            stats['resumo_geral']['total_ferramentas'] = len(tools_executed)
            
            ferramentas_sucesso = 0
            for tool_exec in tools_executed:
                tool_name = tool_exec.get('tool', 'Desconhecida')
                duration = tool_exec.get('duration', 0)
                status = tool_exec.get('status', 'unknown')
                
                stats['ferramentas_performance'][tool_name] = {
                    'tempo_execucao': duration,
                    'status': status,
                    'sucesso': status == 'success'
                }
                
                if status == 'success':
                    ferramentas_sucesso += 1
            
            # Calcular taxa de sucesso
            if len(tools_executed) > 0:
                stats['resumo_geral']['taxa_sucesso_ferramentas'] = (ferramentas_sucesso / len(tools_executed)) * 100
            
            # Analisar performance por fase
            phase_results = session_metadata.get('phase_results', {})
            for phase_name, phase_data in phase_results.items():
                if isinstance(phase_data, dict):
                    exec_time = phase_data.get('execution_time', 0)
                    tools_count = len(phase_data.get('tools_executed', []))
                    vulns_count = len(phase_data.get('vulnerabilities_found', []))
                    
                    stats['fases_performance'][phase_name] = {
                        'tempo_execucao': exec_time,
                        'ferramentas_executadas': tools_count,
                        'vulnerabilidades_encontradas': vulns_count,
                        'eficiencia': vulns_count / max(exec_time, 1)  # vulns por segundo
                    }
                    
                    stats['resumo_geral']['tempo_total_execucao'] += exec_time
        
        return stats
    
    def gerar_relatorio_estatisticas(self, scan_results: Dict[str, Any], target: str, session_metadata: Dict[str, Any] = None) -> str:
        """
        Gera relatório focado em estatísticas detalhadas
        
        Args:
            scan_results (Dict[str, Any]): Resultados do scan
            target (str): Alvo do scan
            session_metadata (Dict[str, Any]): Metadados da sessão
        
        Returns:
            str: Caminho do relatório de estatísticas gerado
        """
        stats = self.gerar_estatisticas_avancadas(scan_results, session_metadata)
        
        # Dados do relatório de estatísticas
        report_data = {
            'title': f'Relatório de Estatísticas - {target}',
            'subtitle': 'Análise Detalhada de Performance e Resultados',
            'target': target,
            'date': datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
            'estatisticas': stats
        }
        
        # Salvar relatório JSON
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"statistics_report_{timestamp}.json"
        filepath = self.results_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        # Gerar também versão em texto
        txt_filename = f"statistics_report_{timestamp}.txt"
        txt_filepath = self.results_dir / txt_filename
        
        with open(txt_filepath, 'w', encoding='utf-8') as f:
            self._escrever_relatorio_estatisticas_texto(f, report_data)
        
        return str(filepath)
    
    def _escrever_relatorio_estatisticas_texto(self, arquivo, report_data: Dict[str, Any]):
        """
        Escreve relatório de estatísticas em formato texto
        
        Args:
            arquivo: Arquivo aberto para escrita
            report_data (Dict[str, Any]): Dados do relatório
        """
        stats = report_data['estatisticas']
        
        arquivo.write("=" * 80 + "\n")
        arquivo.write(f"  {report_data['title']}\n")
        arquivo.write(f"  {report_data['subtitle']}\n")
        arquivo.write("=" * 80 + "\n")
        arquivo.write(f"Alvo: {report_data['target']}\n")
        arquivo.write(f"Data: {report_data['date']}\n\n")
        
        # Resumo geral
        resumo = stats['resumo_geral']
        arquivo.write("RESUMO GERAL\n")
        arquivo.write("-" * 40 + "\n")
        arquivo.write(f"Total de Vulnerabilidades: {resumo['total_vulnerabilidades']}\n")
        arquivo.write(f"Total de Ferramentas: {resumo['total_ferramentas']}\n")
        arquivo.write(f"Tempo Total de Execução: {resumo['tempo_total_execucao']:.2f}s\n")
        arquivo.write(f"Taxa de Sucesso das Ferramentas: {resumo['taxa_sucesso_ferramentas']:.1f}%\n\n")
        
        # Vulnerabilidades por severidade
        vulns_sev = stats['vulnerabilidades_por_severidade']
        arquivo.write("VULNERABILIDADES POR SEVERIDADE\n")
        arquivo.write("-" * 40 + "\n")
        arquivo.write(f"Críticas: {vulns_sev['critical']}\n")
        arquivo.write(f"Altas: {vulns_sev['high']}\n")
        arquivo.write(f"Médias: {vulns_sev['medium']}\n")
        arquivo.write(f"Baixas: {vulns_sev['low']}\n")
        arquivo.write(f"Informativas: {vulns_sev['info']}\n\n")
        
        # Performance das ferramentas
        if stats['ferramentas_performance']:
            arquivo.write("PERFORMANCE DAS FERRAMENTAS\n")
            arquivo.write("-" * 40 + "\n")
            for tool_name, perf in stats['ferramentas_performance'].items():
                status_icon = "✓" if perf['sucesso'] else "✗"
                arquivo.write(f"{status_icon} {tool_name}: {perf['tempo_execucao']:.2f}s ({perf['status']})\n")
            arquivo.write("\n")
        
        # Performance por fase
        if stats['fases_performance']:
            arquivo.write("PERFORMANCE POR FASE\n")
            arquivo.write("-" * 40 + "\n")
            for phase_name, perf in stats['fases_performance'].items():
                arquivo.write(f"{phase_name.upper()}:\n")
                arquivo.write(f"  Tempo: {perf['tempo_execucao']:.2f}s\n")
                arquivo.write(f"  Ferramentas: {perf['ferramentas_executadas']}\n")
                arquivo.write(f"  Vulnerabilidades: {perf['vulnerabilidades_encontradas']}\n")
                arquivo.write(f"  Eficiência: {perf['eficiencia']:.3f} vulns/s\n\n")
        
        arquivo.write("=" * 80 + "\n")
        arquivo.write(f"Relatório gerado por BugBountyPy v1.0 em {report_data['date']}\n")
        arquivo.write("=" * 80 + "\n")