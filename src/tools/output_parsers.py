#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Parsers de Saída
Processa saídas de diferentes ferramentas de segurança
"""

import re
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional


class OutputParser(ABC):
    """
    Classe base para parsers de saída de ferramentas
    """
    
    @abstractmethod
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        """
        Processa a saída de uma ferramenta
        
        Args:
            arquivo_saida (str): Caminho do arquivo de saída
            stdout (str): Saída padrão da ferramenta
            ferramenta (str): Nome da ferramenta
        
        Returns:
            Dict[str, Any]: Dados processados
        """
        pass


class GenericParser(OutputParser):
    """
    Parser genérico para ferramentas sem parser específico
    """
    
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        """
        Processamento genérico - apenas conta linhas e extrai informações básicas
        """
        resultado = {
            "ferramenta": ferramenta,
            "linhas_saida": 0,
            "arquivo_saida": arquivo_saida,
            "conteudo_bruto": stdout[:1000] if stdout else ""  # Primeiros 1000 chars
        }
        
        # Contar linhas se houver saída
        if stdout:
            resultado["linhas_saida"] = len(stdout.splitlines())
        
        # Tentar ler arquivo de saída se existir
        if arquivo_saida and Path(arquivo_saida).exists():
            try:
                with open(arquivo_saida, 'r', encoding='utf-8') as f:
                    conteudo_arquivo = f.read()
                    resultado["linhas_arquivo"] = len(conteudo_arquivo.splitlines())
                    resultado["tamanho_arquivo"] = len(conteudo_arquivo)
            except Exception:
                pass
        
        return resultado


class Sublist3rParser(OutputParser):
    """
    Parser para saída do Sublist3r
    """
    
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        subdomains = set()
        
        # Processar arquivo de saída se existir
        if arquivo_saida and Path(arquivo_saida).exists():
            try:
                with open(arquivo_saida, 'r', encoding='utf-8') as f:
                    for linha in f:
                        linha = linha.strip()
                        if linha and self._is_valid_domain(linha):
                            subdomains.add(linha)
            except Exception:
                pass
        
        # Processar stdout como fallback
        if stdout:
            # Sublist3r geralmente imprime subdomínios linha por linha
            for linha in stdout.splitlines():
                linha = linha.strip()
                if linha and self._is_valid_domain(linha):
                    subdomains.add(linha)
        
        return {
            "ferramenta": ferramenta,
            "subdomains": list(subdomains),
            "total_subdomains": len(subdomains)
        }
    
    def _is_valid_domain(self, domain: str) -> bool:
        """
        Valida se uma string é um domínio válido
        """
        # Regex básica para validar domínios
        pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
        return bool(re.match(pattern, domain)) and len(domain) <= 253


class DnscanParser(OutputParser):
    """
    Parser para saída do dnscan
    """
    
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        subdomains = set()
        ips = set()
        
        # Processar arquivo de saída
        if arquivo_saida and Path(arquivo_saida).exists():
            try:
                with open(arquivo_saida, 'r', encoding='utf-8') as f:
                    for linha in f:
                        linha = linha.strip()
                        if linha:
                            # dnscan formato: subdomain.domain.com - IP
                            if ' - ' in linha:
                                parts = linha.split(' - ')
                                if len(parts) >= 2:
                                    subdomain = parts[0].strip()
                                    ip = parts[1].strip()
                                    if self._is_valid_domain(subdomain):
                                        subdomains.add(subdomain)
                                    if self._is_valid_ip(ip):
                                        ips.add(ip)
            except Exception:
                pass
        
        # Processar stdout
        if stdout:
            for linha in stdout.splitlines():
                linha = linha.strip()
                if ' - ' in linha:
                    parts = linha.split(' - ')
                    if len(parts) >= 2:
                        subdomain = parts[0].strip()
                        ip = parts[1].strip()
                        if self._is_valid_domain(subdomain):
                            subdomains.add(subdomain)
                        if self._is_valid_ip(ip):
                            ips.add(ip)
        
        return {
            "ferramenta": ferramenta,
            "subdomains": list(subdomains),
            "ips": list(ips),
            "total_subdomains": len(subdomains),
            "total_ips": len(ips)
        }
    
    def _is_valid_domain(self, domain: str) -> bool:
        pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
        return bool(re.match(pattern, domain)) and len(domain) <= 253
    
    def _is_valid_ip(self, ip: str) -> bool:
        pattern = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
        return bool(re.match(pattern, ip))


class NmapXmlParser(OutputParser):
    """
    Parser para saída XML do Nmap
    """
    
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        ports = []
        services = []
        hosts = []
        
        # Processar arquivo XML se existir
        if arquivo_saida and Path(arquivo_saida).exists():
            try:
                tree = ET.parse(arquivo_saida)
                root = tree.getroot()
                
                for host in root.findall('host'):
                    host_info = self._processar_host_nmap(host)
                    if host_info:
                        hosts.append(host_info)
                        ports.extend(host_info.get('ports', []))
                        services.extend(host_info.get('services', []))
                        
            except Exception as e:
                # Se falhar XML, tentar processar como texto
                pass
        
        # Fallback: processar stdout como texto
        if not ports and stdout:
            ports, services = self._processar_nmap_texto(stdout)
        
        return {
            "ferramenta": ferramenta,
            "hosts": hosts,
            "ports": ports,
            "services": services,
            "total_hosts": len(hosts),
            "total_ports": len(ports),
            "total_services": len(services)
        }
    
    def _processar_host_nmap(self, host_element):
        """
        Processa um elemento host do XML do Nmap
        """
        host_info = {
            "ip": "",
            "hostname": "",
            "status": "",
            "ports": [],
            "services": []
        }
        
        # IP do host
        address = host_element.find('address')
        if address is not None:
            host_info["ip"] = address.get('addr', '')
        
        # Status do host
        status = host_element.find('status')
        if status is not None:
            host_info["status"] = status.get('state', '')
        
        # Hostname
        hostnames = host_element.find('hostnames')
        if hostnames is not None:
            hostname = hostnames.find('hostname')
            if hostname is not None:
                host_info["hostname"] = hostname.get('name', '')
        
        # Portas
        ports = host_element.find('ports')
        if ports is not None:
            for port in ports.findall('port'):
                port_info = self._processar_porta_nmap(port)
                if port_info:
                    host_info["ports"].append(port_info["port"])
                    if port_info["service"]:
                        host_info["services"].append(port_info["service"])
        
        return host_info
    
    def _processar_porta_nmap(self, port_element):
        """
        Processa um elemento port do XML do Nmap
        """
        port_num = port_element.get('portid', '')
        protocol = port_element.get('protocol', '')
        
        state = port_element.find('state')
        port_state = state.get('state', '') if state is not None else ''
        
        service_info = {}
        service = port_element.find('service')
        if service is not None:
            service_info = {
                "name": service.get('name', ''),
                "product": service.get('product', ''),
                "version": service.get('version', ''),
                "extrainfo": service.get('extrainfo', '')
            }
        
        return {
            "port": f"{port_num}/{protocol}",
            "state": port_state,
            "service": service_info if any(service_info.values()) else None
        }
    
    def _processar_nmap_texto(self, stdout):
        """
        Processa saída de texto do Nmap (fallback)
        """
        ports = []
        services = []
        
        # Regex para encontrar portas abertas
        port_pattern = r'(\d+)/(tcp|udp)\s+(open|closed|filtered)\s+(.*)'
        
        for linha in stdout.splitlines():
            match = re.search(port_pattern, linha)
            if match:
                port_num, protocol, state, service_info = match.groups()
                
                if state == 'open':
                    port_str = f"{port_num}/{protocol}"
                    ports.append(port_str)
                    
                    if service_info.strip():
                        services.append({
                            "port": port_str,
                            "service": service_info.strip()
                        })
        
        return ports, services


class DirsearchJsonParser(OutputParser):
    """
    Parser para saída JSON do dirsearch
    """
    
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        directories = []
        files = []
        
        # Processar arquivo JSON se existir
        if arquivo_saida and Path(arquivo_saida).exists():
            try:
                with open(arquivo_saida, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    if isinstance(data, dict) and 'results' in data:
                        for result in data['results']:
                            url = result.get('url', '')
                            status = result.get('status', 0)
                            
                            if status in [200, 301, 302, 403]:
                                if url.endswith('/'):
                                    directories.append(url)
                                else:
                                    files.append(url)
                                    
            except Exception:
                # Fallback para processamento de texto
                pass
        
        # Processar stdout se não conseguiu processar JSON
        if not directories and not files and stdout:
            directories, files = self._processar_dirsearch_texto(stdout)
        
        return {
            "ferramenta": ferramenta,
            "directories": directories,
            "files": files,
            "total_directories": len(directories),
            "total_files": len(files)
        }
    
    def _processar_dirsearch_texto(self, stdout):
        """
        Processa saída de texto do dirsearch
        """
        directories = []
        files = []
        
        # Regex para encontrar URLs com status codes
        url_pattern = r'(\d{3})\s+\-\s+\d+\w+\s+\-\s+(http[s]?://[^\s]+)'
        
        for linha in stdout.splitlines():
            match = re.search(url_pattern, linha)
            if match:
                status_code, url = match.groups()
                
                if int(status_code) in [200, 301, 302, 403]:
                    if url.endswith('/'):
                        directories.append(url)
                    else:
                        files.append(url)
        
        return directories, files


class WfuzzParser(OutputParser):
    """
    Parser para saída do wfuzz
    """
    
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        vulnerabilities = []
        
        # Processar stdout do wfuzz
        if stdout:
            vulnerabilities = self._processar_wfuzz_texto(stdout)
        
        return {
            "ferramenta": ferramenta,
            "vulnerabilities": vulnerabilities,
            "total_vulnerabilities": len(vulnerabilities)
        }
    
    def _processar_wfuzz_texto(self, stdout):
        """
        Processa saída de texto do wfuzz
        """
        vulnerabilities = []
        
        # Regex para encontrar resultados do wfuzz
        result_pattern = r'(\d{6}):\s+C=(\d+)\s+L=(\d+)\s+W=(\d+)\s+Ch=(\d+)\s+"([^"]+)"'
        
        for linha in stdout.splitlines():
            match = re.search(result_pattern, linha)
            if match:
                id_req, code, lines, words, chars, url = match.groups()
                
                # Considerar como potencial vulnerabilidade se não for 404
                if int(code) != 404:
                    vulnerabilities.append({
                        "type": "Directory/File Found",
                        "url": url,
                        "status_code": int(code),
                        "severity": "Info",
                        "description": f"Diretório ou arquivo encontrado com status {code}"
                    })
        
        return vulnerabilities


class CVEGenericParser(OutputParser):
    """
    Parser genérico para exploits de CVE
    """
    
    def processar(self, arquivo_saida: str, stdout: str, ferramenta: str) -> Dict[str, Any]:
        exploit_successful = False
        details = ""
        
        # Palavras-chave que indicam sucesso
        success_keywords = [
            "vulnerable", "exploited", "success", "pwned", "shell",
            "exploit successful", "target is vulnerable"
        ]
        
        # Palavras-chave que indicam falha
        failure_keywords = [
            "not vulnerable", "failed", "error", "timeout", "connection refused"
        ]
        
        content = stdout or ""
        content_lower = content.lower()
        
        # Verificar indicadores de sucesso
        for keyword in success_keywords:
            if keyword in content_lower:
                exploit_successful = True
                details = f"Exploit bem-sucedido - {keyword} detectado"
                break
        
        # Verificar indicadores de falha
        if not exploit_successful:
            for keyword in failure_keywords:
                if keyword in content_lower:
                    details = f"Exploit falhou - {keyword} detectado"
                    break
        
        if not details:
            details = "Resultado do exploit inconclusivo"
        
        return {
            "ferramenta": ferramenta,
            "exploit_successful": exploit_successful,
            "details": details,
            "output_sample": content[:500] if content else ""  # Primeiros 500 chars
        }


class OutputParserFactory:
    """
    Factory para criar parsers de saída apropriados
    """
    
    def __init__(self):
        self.parsers = {
            "generic": GenericParser(),
            "sublist3r": Sublist3rParser(),
            "dnscan": DnscanParser(),
            "knockpy": Sublist3rParser(),  # Usar mesmo parser do sublist3r
            "nmap_xml": NmapXmlParser(),
            "masscan_xml": NmapXmlParser(),  # Usar mesmo parser do nmap
            "dirsearch_json": DirsearchJsonParser(),
            "dirb": DirsearchJsonParser(),  # Usar parser similar
            "wfuzz": WfuzzParser(),
            "xray": GenericParser(),  # Usar parser genérico por enquanto
            "changeme": GenericParser(),
            "cve_generic": CVEGenericParser(),
            "follina": CVEGenericParser()
        }
    
    def obter_parser(self, parser_type: str) -> Optional[OutputParser]:
        """
        Obtém um parser específico
        
        Args:
            parser_type (str): Tipo do parser
        
        Returns:
            OutputParser: Parser apropriado ou None
        """
        return self.parsers.get(parser_type, self.parsers["generic"])
    
    def registrar_parser(self, parser_type: str, parser: OutputParser):
        """
        Registra um novo parser
        
        Args:
            parser_type (str): Tipo do parser
            parser (OutputParser): Instância do parser
        """
        self.parsers[parser_type] = parser