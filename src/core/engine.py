#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Engine Principal
Gerencia a execução de todas as fases do bug bounty
"""

import os
import json
import time
from datetime import datetime
from pathlib import Path

from tools.tool_manager import ToolManager
from reports.report_generator import ReportGenerator
from .web_scanner import WebScanner
# from utils.progress_tracker import ProgressTracker  # Módulo não implementado


class BugBountyEngine:
    """
    Engine principal do BugBountyPy
    Coordena a execução de todas as fases de teste
    """
    
    def __init__(self, config_manager, logger):
        """
        Inicializa o engine principal
        
        Args:
            config_manager: Gerenciador de configurações
            logger: Logger do sistema
        """
        self.config_manager = config_manager
        self.logger = logger
        self.tool_manager = ToolManager(config_manager, logger)
        self.report_generator = ReportGenerator(config_manager.config, "results")
        # self.progress_tracker = ProgressTracker()  # Módulo não implementado
        
        # Inicializar WebScanner para scan robusto
        self.web_scanner = WebScanner(logger, config_manager.config)
        
        # Definir fases disponíveis
        self.fases_disponiveis = {
            "recon": self._executar_reconnaissance,
            "portscan": self._executar_port_scanning,
            "dirscan": self._executar_directory_enumeration,
            "vulnscan": self._executar_vulnerability_scanning,
            "exploit": self._executar_exploitation,
            "webscan": self._executar_web_scan_robusto
        }
    
    def executar_scan_completo(self, scan_id, alvo, fases, opcoes):
        """
        Executa um scan completo com todas as fases selecionadas
        
        Args:
            scan_id (str): ID único do scan
            alvo (str): Alvo para o scan
            fases (list): Lista de fases para executar
            opcoes (dict): Opções de configuração
        
        Returns:
            bool: True se o scan foi executado com sucesso
        """
        try:
            self.logger.log_system(f"Iniciando scan completo {scan_id} para {alvo}", "info")
            
            # Criar diretório de resultados
            resultado_dir = self._criar_diretorio_resultados(scan_id)
            
            # Inicializar tracking de progresso
            # self.progress_tracker.inicializar(fases, alvo)  # Módulo não implementado
            
            # Metadados do scan
            scan_metadata = {
                "scan_id": scan_id,
                "target": alvo,
                "started_at": datetime.now().isoformat(),
                "phases_requested": fases,
                "options": opcoes,
                "results_directory": str(resultado_dir)
            }
            
            # Salvar metadados
            self._salvar_metadados_scan(resultado_dir, scan_metadata)
            
            # Executar cada fase
            resultados_fases = {}
            
            for fase in fases:
                if fase not in self.fases_disponiveis:
                    self.logger.log_system(f"Fase desconhecida ignorada: {fase}", "warning")
                    continue
                
                self.logger.log_system(f"Executando fase: {fase}", "info")
                # self.progress_tracker.iniciar_fase(fase)  # Módulo não implementado
                
                try:
                    # Executar fase específica
                    resultado_fase = self.fases_disponiveis[fase](
                        alvo, resultado_dir, opcoes
                    )
                    
                    resultados_fases[fase] = resultado_fase
                    # self.progress_tracker.concluir_fase(fase, True)  # Módulo não implementado
                    
                    self.logger.log_system(f"Fase {fase} concluída com sucesso", "info")
                    
                except Exception as e:
                    self.logger.log_error("phase_execution", f"Erro na fase {fase}: {str(e)}", exception=e)
                    resultados_fases[fase] = {"erro": str(e)}
                    # self.progress_tracker.concluir_fase(fase, False)  # Módulo não implementado
            
            # Finalizar metadados
            scan_metadata["completed_at"] = datetime.now().isoformat()
            scan_metadata["phase_results"] = resultados_fases
            
            # Salvar resultados finais
            self._salvar_metadados_scan(resultado_dir, scan_metadata)
            
            # Gerar relatório consolidado
            self.report_generator.gerar_relatorio_completo(
                scan_metadata, resultado_dir, opcoes.get("output_format", "json")
            )
            
            self.logger.log_system(f"Scan {scan_id} concluído com sucesso", "info")
            return True
            
        except Exception as e:
            self.logger.log_error("scan_critical", f"Erro crítico no scan {scan_id}: {str(e)}", exception=e)
            return False
    
    def _executar_reconnaissance(self, alvo, resultado_dir, opcoes):
        """
        Executa a fase de reconnaissance (descoberta de subdomínios)
        
        Args:
            alvo (str): Alvo para o scan
            resultado_dir (Path): Diretório para salvar resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            dict: Resultados da fase de reconnaissance
        """
        self.logger.log_system("Iniciando fase de Reconnaissance", "info")
        
        # Analisar o alvo para determinar tipo (URL, domínio, IP)
        info_alvo = self._analisar_alvo(alvo)
        
        ferramentas_recon = [
            "sublist3r",
            "dnscan",
            "knockpy"
        ]
        
        resultados = {
            "target_info": info_alvo,
            "subdomains_found": set(),
            "urls_found": [],
            "endpoints_found": [],
            "tools_executed": [],
            "execution_time": 0
        }
        
        inicio = time.time()
        
        # Se for uma URL, extrair endpoints e diretórios
        if info_alvo["tipo"] == "url":
            endpoints = self._descobrir_endpoints_url(alvo, resultado_dir)
            resultados["endpoints_found"] = endpoints
            resultados["urls_found"].append(alvo)
        
        for ferramenta in ferramentas_recon:
            try:
                self.logger.log_system(f"Executando {ferramenta} para reconnaissance", "info")
                
                # Usar domínio base para ferramentas de subdomínio
                alvo_ferramenta = info_alvo["dominio_base"] if info_alvo["tipo"] == "url" else alvo
                
                resultado_tool = self.tool_manager.executar_ferramenta(
                    ferramenta, alvo_ferramenta, resultado_dir, opcoes
                )
                
                if resultado_tool["sucesso"]:
                    resultados["tools_executed"].append(ferramenta)
                    
                    # Processar subdomínios encontrados
                    if "subdomains" in resultado_tool:
                        resultados["subdomains_found"].update(
                            resultado_tool["subdomains"]
                        )
                
            except Exception as e:
                self.logger.log_error("tool_execution", f"Erro ao executar {ferramenta}: {str(e)}", tool_name=ferramenta, exception=e)
        
        resultados["execution_time"] = time.time() - inicio
        resultados["subdomains_found"] = list(resultados["subdomains_found"])
        resultados["total_subdomains"] = len(resultados["subdomains_found"])
        resultados["total_endpoints"] = len(resultados["endpoints_found"])
        
        self.logger.log_system(f"Reconnaissance concluído: {resultados['total_subdomains']} subdomínios, {resultados['total_endpoints']} endpoints encontrados", "info")
        return resultados
    
    def _executar_port_scanning(self, alvo, resultado_dir, opcoes):
        """
        Executa a fase de port scanning
        
        Args:
            alvo (str): Alvo para o scan
            resultado_dir (Path): Diretório para salvar resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            dict: Resultados da fase de port scanning
        """
        self.logger.log_system("Iniciando fase de Port Scanning", "info")
        
        # Analisar alvo para determinar estratégia de scan
        info_alvo = self._analisar_alvo(alvo)
        
        ferramentas_portscan = [
            "nmap",
            "masscan"
        ]
        
        resultados = {
            "target_info": info_alvo,
            "open_ports": [],
            "services_detected": [],
            "web_services": [],
            "tools_executed": [],
            "execution_time": 0
        }
        
        inicio = time.time()
        
        # Se for URL, detectar porta específica e serviços web
        if info_alvo["tipo"] == "url":
            web_services = self._detectar_servicos_web(alvo, resultado_dir)
            resultados["web_services"] = web_services
            
            # Adicionar porta da URL se especificada
            if info_alvo["porta"]:
                resultados["open_ports"].append({
                    "port": info_alvo["porta"],
                    "protocol": "tcp",
                    "service": info_alvo["protocolo"],
                    "source": "url_analysis"
                })
        
        # Executar ferramentas de port scanning no domínio/IP base
        alvo_scan = info_alvo["dominio_base"]
        
        for ferramenta in ferramentas_portscan:
            try:
                self.logger.log_system(f"Executando {ferramenta} para port scanning", "info")
                
                resultado_tool = self.tool_manager.executar_ferramenta(
                    ferramenta, alvo_scan, resultado_dir, opcoes
                )
                
                if resultado_tool["sucesso"]:
                    resultados["tools_executed"].append(ferramenta)
                    
                    # Processar portas encontradas
                    if "ports" in resultado_tool:
                        resultados["open_ports"].extend(resultado_tool["ports"])
                    
                    if "services" in resultado_tool:
                        resultados["services_detected"].extend(resultado_tool["services"])
                
            except Exception as e:
                self.logger.log_error("tool_execution", f"Erro ao executar {ferramenta}: {str(e)}", tool_name=ferramenta, exception=e)
        
        resultados["execution_time"] = time.time() - inicio
        resultados["open_ports"] = list(set(resultados["open_ports"]))  # Remove duplicatas
        resultados["total_open_ports"] = len(resultados["open_ports"])
        resultados["total_web_services"] = len(resultados["web_services"])
        
        self.logger.log_system(f"Port Scanning concluído: {resultados['total_open_ports']} portas, {resultados['total_web_services']} serviços web encontrados", "info")
        return resultados
    
    def _detectar_servicos_web(self, url, resultado_dir):
        """
        Detecta serviços web específicos em uma URL
        
        Args:
            url (str): URL para análise
            resultado_dir (Path): Diretório para salvar resultados
        
        Returns:
            list: Lista de serviços web detectados
        """
        import requests
        from urllib.parse import urlparse
        
        servicos_detectados = []
        
        try:
            self.logger.log_system(f"Detectando serviços web em {url}", "info")
            
            # Fazer requisição para obter headers
            response = requests.get(url, timeout=10, allow_redirects=True)
            headers = response.headers
            
            # Detectar servidor web
            if 'Server' in headers:
                servicos_detectados.append({
                    "service": "web_server",
                    "details": headers['Server'],
                    "type": "http_header"
                })
            
            # Detectar tecnologias
            if 'X-Powered-By' in headers:
                servicos_detectados.append({
                    "service": "powered_by",
                    "details": headers['X-Powered-By'],
                    "type": "http_header"
                })
            
            # Detectar CMS/Framework
            content = response.text.lower()
            
            # WordPress
            if 'wp-content' in content or 'wordpress' in content:
                servicos_detectados.append({
                    "service": "cms",
                    "details": "WordPress",
                    "type": "content_analysis"
                })
            
            # Joomla
            if 'joomla' in content or '/media/jui/' in content:
                servicos_detectados.append({
                    "service": "cms",
                    "details": "Joomla",
                    "type": "content_analysis"
                })
            
            # Drupal
            if 'drupal' in content or 'sites/default/files' in content:
                servicos_detectados.append({
                    "service": "cms",
                    "details": "Drupal",
                    "type": "content_analysis"
                })
            
            # Detectar porta específica
            parsed = urlparse(url)
            if parsed.port:
                servicos_detectados.append({
                    "service": "custom_port",
                    "details": f"Port {parsed.port}",
                    "type": "url_analysis"
                })
            
        except Exception as e:
            self.logger.log_error("web_service_detection", f"Erro ao detectar serviços web: {str(e)}", exception=e)
        
        return servicos_detectados
    
    def _executar_directory_enumeration(self, alvo, resultado_dir, opcoes):
        """
        Executa a fase de directory enumeration
        
        Args:
            alvo (str): Alvo para o scan
            resultado_dir (Path): Diretório para salvar resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            dict: Resultados da fase de directory enumeration
        """
        self.logger.log_system("Iniciando fase de Directory Enumeration", "info")
        
        # Analisar alvo para determinar estratégia
        info_alvo = self._analisar_alvo(alvo)
        
        ferramentas_dirscan = [
            "dirsearch",
            "dirb"
        ]
        
        resultados = {
            "target_info": info_alvo,
            "directories_found": [],
            "files_found": [],
            "endpoints_found": [],
            "login_pages": [],
            "admin_pages": [],
            "tools_executed": [],
            "execution_time": 0
        }
        
        inicio = time.time()
        
        # Determinar URL base para scan
        if info_alvo["tipo"] == "url":
            from urllib.parse import urlparse
            parsed = urlparse(alvo)
            url_base = f"{parsed.scheme}://{parsed.netloc}"
        else:
            # Para domínios/IPs, tentar HTTP e HTTPS
            url_base = f"http://{alvo}"
        
        # Descobrir diretórios específicos primeiro
        diretorios_especificos = self._descobrir_diretorios_especificos(url_base, resultado_dir)
        resultados["directories_found"].extend(diretorios_especificos)
        
        # Categorizar descobertas
        for item in diretorios_especificos:
            if any(login_term in item.get("path", "").lower() for login_term in ["login", "signin", "auth"]):
                resultados["login_pages"].append(item)
            elif any(admin_term in item.get("path", "").lower() for admin_term in ["admin", "dashboard", "panel"]):
                resultados["admin_pages"].append(item)
        
        # Executar ferramentas tradicionais
        for ferramenta in ferramentas_dirscan:
            try:
                self.logger.log_system(f"Executando {ferramenta} para directory enumeration", "info")
                
                resultado_tool = self.tool_manager.executar_ferramenta(
                    ferramenta, url_base, resultado_dir, opcoes
                )
                
                if resultado_tool["sucesso"]:
                    resultados["tools_executed"].append(ferramenta)
                    
                    if "directories" in resultado_tool:
                        resultados["directories_found"].extend(resultado_tool["directories"])
                    
                    if "files" in resultado_tool:
                        resultados["files_found"].extend(resultado_tool["files"])
                
            except Exception as e:
                self.logger.log_error("tool_execution", f"Erro ao executar {ferramenta}: {str(e)}", tool_name=ferramenta, exception=e)
        
        resultados["execution_time"] = time.time() - inicio
        resultados["total_directories"] = len(resultados["directories_found"])
        resultados["total_files"] = len(resultados["files_found"])
        resultados["total_login_pages"] = len(resultados["login_pages"])
        resultados["total_admin_pages"] = len(resultados["admin_pages"])
        
        self.logger.log_system(f"Directory Enumeration concluído: {resultados['total_directories']} diretórios, {resultados['total_files']} arquivos, {resultados['total_login_pages']} páginas de login", "info")
        return resultados
    
    def _executar_vulnerability_scanning(self, alvo, resultado_dir, opcoes):
        """
        Executa a fase de vulnerability scanning
        
        Args:
            alvo (str): Alvo para o scan
            resultado_dir (Path): Diretório para salvar resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            dict: Resultados da fase de vulnerability scanning
        """
        self.logger.log_system("Iniciando fase de Vulnerability Scanning", "info")
        
        ferramentas_vulnscan = [
            "wfuzz",
            "xray",
            "changeme"
        ]
        
        resultados = {
            "vulnerabilities_found": [],
            "tools_executed": [],
            "execution_time": 0
        }
        
        inicio = time.time()
        
        for ferramenta in ferramentas_vulnscan:
            try:
                self.logger.log_system(f"Executando {ferramenta} para vulnerability scanning", "info")
                
                resultado_tool = self.tool_manager.executar_ferramenta(
                    ferramenta, alvo, resultado_dir, opcoes
                )
                
                if resultado_tool["sucesso"]:
                    resultados["tools_executed"].append(ferramenta)
                    
                    if "vulnerabilities" in resultado_tool:
                        resultados["vulnerabilities_found"].extend(
                            resultado_tool["vulnerabilities"]
                        )
                
            except Exception as e:
                self.logger.log_error("tool_execution", f"Erro ao executar {ferramenta}: {str(e)}", tool_name=ferramenta, exception=e)
        
        resultados["execution_time"] = time.time() - inicio
        resultados["total_vulnerabilities"] = len(resultados["vulnerabilities_found"])
        
        self.logger.log_system(f"Vulnerability Scanning concluído: {resultados['total_vulnerabilities']} vulnerabilidades encontradas", "info")
        return resultados
    
    def _executar_exploitation(self, alvo, resultado_dir, opcoes):
        """
        Executa a fase de exploitation (CVEs específicos)
        
        Args:
            alvo (str): Alvo para o scan
            resultado_dir (Path): Diretório para salvar resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            dict: Resultados da fase de exploitation
        """
        self.logger.log_system("Iniciando fase de Exploitation", "info")
        
        ferramentas_exploit = [
            "cve-2021-41773",
            "cve-2022-40470",
            "follinaxploit"
        ]
        
        resultados = {
            "exploits_successful": [],
            "exploits_failed": [],
            "tools_executed": [],
            "execution_time": 0
        }
        
        inicio = time.time()
        
        for ferramenta in ferramentas_exploit:
            try:
                self.logger.log_system(f"Executando {ferramenta} para exploitation", "info")
                
                resultado_tool = self.tool_manager.executar_ferramenta(
                    ferramenta, alvo, resultado_dir, opcoes
                )
                
                if resultado_tool["sucesso"]:
                    resultados["tools_executed"].append(ferramenta)
                    
                    if resultado_tool.get("exploit_successful", False):
                        resultados["exploits_successful"].append({
                            "tool": ferramenta,
                            "details": resultado_tool.get("details", "")
                        })
                    else:
                        resultados["exploits_failed"].append(ferramenta)
                
            except Exception as e:
                self.logger.log_error("tool_execution", f"Erro ao executar {ferramenta}: {str(e)}", tool_name=ferramenta, exception=e)
                resultados["exploits_failed"].append(ferramenta)
        
        resultados["execution_time"] = time.time() - inicio
        resultados["total_successful"] = len(resultados["exploits_successful"])
        resultados["total_failed"] = len(resultados["exploits_failed"])
        
        self.logger.log_system(f"Exploitation concluído: {resultados['total_successful']} exploits bem-sucedidos", "info")
        return resultados
    
    def _criar_diretorio_resultados(self, scan_id):
        """
        Cria o diretório para armazenar os resultados do scan
        
        Args:
            scan_id (str): ID do scan
        
        Returns:
            Path: Caminho para o diretório de resultados
        """
        resultado_dir = Path("results") / scan_id
        resultado_dir.mkdir(parents=True, exist_ok=True)
        
        # Criar subdiretórios
        (resultado_dir / "logs").mkdir(exist_ok=True)
        (resultado_dir / "raw_output").mkdir(exist_ok=True)
        (resultado_dir / "reports").mkdir(exist_ok=True)
        
        return resultado_dir
    
    def _salvar_metadados_scan(self, resultado_dir, metadados):
        """
        Salva os metadados do scan em arquivo JSON
        
        Args:
            resultado_dir (Path): Diretório de resultados
            metadados (dict): Metadados para salvar
        """
        arquivo_metadados = resultado_dir / "scan_metadata.json"
        
        with open(arquivo_metadados, 'w', encoding='utf-8') as f:
            json.dump(metadados, f, indent=2, ensure_ascii=False)
        
        self.logger.log_debug(f"Metadados salvos em: {arquivo_metadados}", "engine")
    
    def _analisar_alvo(self, alvo):
        """
        Analisa o alvo para determinar se é URL, domínio ou IP
        
        Args:
            alvo (str): Alvo para análise
        
        Returns:
            dict: Informações sobre o alvo
        """
        import re
        from urllib.parse import urlparse
        
        info = {
            "original": alvo,
            "tipo": "unknown",
            "dominio_base": None,
            "porta": None,
            "protocolo": None,
            "caminho": None
        }
        
        # Verificar se é uma URL completa
        if alvo.startswith(("http://", "https://")):
            parsed = urlparse(alvo)
            info["tipo"] = "url"
            info["dominio_base"] = parsed.hostname
            info["porta"] = parsed.port
            info["protocolo"] = parsed.scheme
            info["caminho"] = parsed.path
        
        # Verificar se é um IP
        elif re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', alvo):
            info["tipo"] = "ip"
            info["dominio_base"] = alvo
        
        # Assumir que é um domínio
        else:
            info["tipo"] = "domain"
            info["dominio_base"] = alvo
        
        return info
    
    def _descobrir_endpoints_url(self, url, resultado_dir):
        """
        Descobre endpoints comuns para uma URL específica
        
        Args:
            url (str): URL para análise
            resultado_dir (Path): Diretório para salvar resultados
        
        Returns:
            list: Lista de endpoints encontrados
        """
        from urllib.parse import urljoin, urlparse
        import requests
        
        endpoints_comuns = [
            "/login",
            "/admin",
            "/dashboard",
            "/api",
            "/wp-admin",
            "/phpmyadmin",
            "/config",
            "/backup",
            "/test",
            "/dev",
            "/staging",
            "/robots.txt",
            "/sitemap.xml",
            "/.git",
            "/.env",
            "/swagger",
            "/api/v1",
            "/api/v2"
        ]
        
        endpoints_encontrados = []
        parsed_url = urlparse(url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        self.logger.log_system(f"Descobrindo endpoints para {base_url}", "info")
        
        for endpoint in endpoints_comuns:
            try:
                test_url = urljoin(base_url, endpoint)
                
                # Fazer requisição HEAD para verificar se existe
                response = requests.head(test_url, timeout=5, allow_redirects=True)
                
                if response.status_code in [200, 301, 302, 403, 401]:
                    endpoints_encontrados.append({
                        "url": test_url,
                        "status_code": response.status_code,
                        "endpoint": endpoint
                    })
                    
                    self.logger.log_system(f"Endpoint encontrado: {test_url} [{response.status_code}]", "info")
            
            except Exception as e:
                self.logger.log_debug(f"Erro ao testar endpoint {endpoint}: {str(e)}", "engine")
                continue
        
        # Salvar endpoints encontrados
        if endpoints_encontrados:
            arquivo_endpoints = resultado_dir / "endpoints_discovered.json"
            with open(arquivo_endpoints, 'w', encoding='utf-8') as f:
                json.dump(endpoints_encontrados, f, indent=2, ensure_ascii=False)
        
        return endpoints_encontrados
    
    def _descobrir_diretorios_especificos(self, url_base, resultado_dir):
        """
        Descobre diretórios específicos importantes como login, admin, etc.
        
        Args:
            url_base (str): URL base para teste
            resultado_dir (Path): Diretório para salvar resultados
        
        Returns:
            list: Lista de diretórios encontrados
        """
        import requests
        from urllib.parse import urljoin
        
        diretorios_importantes = [
            "/login",
            "/admin",
            "/administrator",
            "/dashboard",
            "/panel",
            "/wp-admin",
            "/wp-login.php",
            "/phpmyadmin",
            "/cpanel",
            "/webmail",
            "/mail",
            "/signin",
            "/auth",
            "/user",
            "/account",
            "/profile",
            "/config",
            "/settings",
            "/api",
            "/api/v1",
            "/api/v2",
            "/swagger",
            "/docs",
            "/backup",
            "/uploads",
            "/files",
            "/download",
            "/test",
            "/dev",
            "/staging",
            "/beta",
            "/.git",
            "/.env",
            "/robots.txt",
            "/sitemap.xml",
            "/crossdomain.xml",
            "/clientaccesspolicy.xml"
        ]
        
        diretorios_encontrados = []
        
        self.logger.log_system(f"Descobrindo diretórios específicos em {url_base}", "info")
        
        for diretorio in diretorios_importantes:
            try:
                test_url = urljoin(url_base, diretorio)
                
                # Fazer requisição HEAD primeiro (mais rápido)
                response = requests.head(test_url, timeout=5, allow_redirects=True)
                
                # Se HEAD não funcionar, tentar GET
                if response.status_code == 405:  # Method Not Allowed
                    response = requests.get(test_url, timeout=5, allow_redirects=True)
                
                # Considerar como encontrado se não for 404
                if response.status_code != 404:
                    diretorio_info = {
                        "url": test_url,
                        "path": diretorio,
                        "status_code": response.status_code,
                        "content_length": response.headers.get('Content-Length', 'unknown'),
                        "content_type": response.headers.get('Content-Type', 'unknown'),
                        "server": response.headers.get('Server', 'unknown'),
                        "discovery_method": "specific_directory_scan"
                    }
                    
                    diretorios_encontrados.append(diretorio_info)
                    
                    status_msg = "FOUND" if response.status_code == 200 else f"REDIRECT({response.status_code})"
                    if response.status_code in [401, 403]:
                        status_msg = "PROTECTED"
                    
                    self.logger.log_system(f"Diretório encontrado: {test_url} [{status_msg}]", "info")
            
            except requests.exceptions.Timeout:
                self.logger.log_debug(f"Timeout ao testar diretório {diretorio}", "engine")
                continue
            except Exception as e:
                self.logger.log_debug(f"Erro ao testar diretório {diretorio}: {str(e)}", "engine")
                continue
        
        # Salvar diretórios encontrados
        if diretorios_encontrados:
            arquivo_diretorios = resultado_dir / "directories_discovered.json"
            with open(arquivo_diretorios, 'w', encoding='utf-8') as f:
                json.dump(diretorios_encontrados, f, indent=2, ensure_ascii=False)
            
            self.logger.log_system(f"Salvos {len(diretorios_encontrados)} diretórios em {arquivo_diretorios}", "info")
        
        return diretorios_encontrados
    
    def _executar_web_scan_robusto(self, alvo, resultado_dir, opcoes):
        """
        Executa scan web robusto e completo usando o WebScanner
        
        Args:
            alvo (str): URL do site para análise
            resultado_dir (Path): Diretório para salvar resultados
            opcoes (dict): Opções de configuração
        
        Returns:
            dict: Resultados do scan web robusto
        """
        self.logger.log_system("Iniciando Web Scan Robusto", "info")
        
        # Verificar se o alvo é uma URL válida
        info_alvo = self._analisar_alvo(alvo)
        
        if info_alvo["tipo"] != "url":
            # Se não for URL, tentar construir uma
            if info_alvo["tipo"] == "domain":
                alvo = f"https://{alvo}"
            elif info_alvo["tipo"] == "ip":
                alvo = f"http://{alvo}"
            else:
                raise ValueError(f"Tipo de alvo não suportado para web scan: {info_alvo['tipo']}")
        
        # Configurar opções do scan
        opcoes_webscan = {
            'analise_tecnologias': opcoes.get('analise_tecnologias', True),
            'analise_seguranca': opcoes.get('analise_seguranca', True),
            'scan_vulnerabilidades': opcoes.get('scan_vulnerabilidades', True),
            'enumeracao_diretorios': opcoes.get('enumeracao_diretorios', True),
            'analise_formularios': opcoes.get('analise_formularios', True),
            'verificacao_ssl': opcoes.get('verificacao_ssl', True),
            'deteccao_subdominio': opcoes.get('deteccao_subdominio', False),
            'analise_robots_sitemap': opcoes.get('analise_robots_sitemap', True),
            'verificacao_backups': opcoes.get('verificacao_backups', True),
            'scan_profundo': opcoes.get('scan_profundo', False)
        }
        
        try:
            # Executar scan completo
            resultados_webscan = self.web_scanner.scan_completo_robusto(alvo, opcoes_webscan)
            
            # Salvar resultados detalhados
            arquivo_resultados = resultado_dir / "web_scan_results.json"
            with open(arquivo_resultados, 'w', encoding='utf-8') as f:
                json.dump(resultados_webscan, f, indent=2, ensure_ascii=False)
            
            # Gerar relatórios em diferentes formatos
            if opcoes.get('gerar_relatorio_html', True):
                relatorio_html = self.web_scanner.gerar_relatorio_detalhado('html')
                arquivo_html = resultado_dir / "web_scan_report.html"
                with open(arquivo_html, 'w', encoding='utf-8') as f:
                    f.write(relatorio_html)
                self.logger.log_system(f"Relatório HTML salvo em: {arquivo_html}", "info")
            
            if opcoes.get('gerar_relatorio_txt', True):
                relatorio_txt = self.web_scanner.gerar_relatorio_detalhado('txt')
                arquivo_txt = resultado_dir / "web_scan_report.txt"
                with open(arquivo_txt, 'w', encoding='utf-8') as f:
                    f.write(relatorio_txt)
                self.logger.log_system(f"Relatório TXT salvo em: {arquivo_txt}", "info")
            
            # Extrair estatísticas para retorno
            estatisticas = resultados_webscan.get('estatisticas', {})
            
            resultado_fase = {
                "target_info": info_alvo,
                "scan_results": resultados_webscan,
                "vulnerabilities_found": len(resultados_webscan.get('resultados', {}).get('vulnerabilidades', [])),
                "security_score": estatisticas.get('score_seguranca', 0),
                "risk_level": estatisticas.get('nivel_risco', 'baixo'),
                "technologies_detected": len(resultados_webscan.get('resultados', {}).get('tecnologias_detectadas', {})),
                "directories_found": len(resultados_webscan.get('resultados', {}).get('diretorios_arquivos', {}).get('diretorios_encontrados', [])),
                "forms_analyzed": len(resultados_webscan.get('resultados', {}).get('formularios', [])),
                "backup_files_found": len(resultados_webscan.get('resultados', {}).get('arquivos_backup', [])),
                "execution_time": estatisticas.get('tempo_total', 0),
                "files_generated": [
                    str(arquivo_resultados),
                    str(resultado_dir / "web_scan_report.html") if opcoes.get('gerar_relatorio_html', True) else None,
                    str(resultado_dir / "web_scan_report.txt") if opcoes.get('gerar_relatorio_txt', True) else None
                ]
            }
            
            # Filtrar arquivos None
            resultado_fase["files_generated"] = [f for f in resultado_fase["files_generated"] if f is not None]
            
            self.logger.log_system(
                f"Web Scan Robusto concluído: {resultado_fase['vulnerabilities_found']} vulnerabilidades, "
                f"Score: {resultado_fase['security_score']}/100, "
                f"Risco: {resultado_fase['risk_level'].upper()}", 
                "info"
            )
            
            return resultado_fase
            
        except Exception as e:
            self.logger.log_error("web_scan_robusto", f"Erro durante o web scan robusto: {str(e)}", exception=e)
            return {
                "target_info": info_alvo,
                "error": str(e),
                "execution_time": 0,
                "vulnerabilities_found": 0,
                "security_score": 0,
                "risk_level": "erro"
            }