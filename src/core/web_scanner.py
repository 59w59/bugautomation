#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Scanner Web Completo
Módulo principal que integra todos os componentes de análise web
"""

import re
import json
import time
import requests
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import hashlib
from pathlib import Path
from bs4 import BeautifulSoup
import urllib3

# Importar módulos locais
from .web_analyzer import WebTechnologyAnalyzer
from .security_analyzer import SecurityAnalyzer
from .vulnerability_scanner import VulnerabilityScanner
from .directory_scanner import DirectoryScanner

# Desabilitar warnings SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class WebScanner:
    """
    Scanner web completo que integra análise de tecnologias, segurança e vulnerabilidades
    """
    
    def __init__(self, logger=None, config=None):
        """
        Inicializa o scanner web completo
        
        Args:
            logger: Sistema de logging
            config (Dict): Configurações do scanner
        """
        self.logger = logger
        self.config = config or {}
        
        # Inicializar componentes
        self.tech_analyzer = WebTechnologyAnalyzer(logger)
        self.security_analyzer = SecurityAnalyzer(logger)
        self.vuln_scanner = VulnerabilityScanner(logger)
        self.dir_scanner = DirectoryScanner(logger, max_threads=self.config.get('max_threads', 10))
        
        # Configurações gerais
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        self.timeout = self.config.get('timeout', 10)
        self.max_redirects = self.config.get('max_redirects', 5)
        
        # Resultados do scan
        self.resultados_completos = {}
    
    def scan_completo_robusto(self, url: str, opcoes: Dict[str, bool] = None) -> Dict[str, Any]:
        """
        Executa scan completo e robusto do site
        
        Args:
            url (str): URL do site para análise
            opcoes (Dict[str, bool]): Opções de scan
        
        Returns:
            Dict: Resultados completos do scan
        """
        # Opções padrão
        opcoes_padrao = {
            'analise_tecnologias': True,
            'analise_seguranca': True,
            'scan_vulnerabilidades': True,
            'enumeracao_diretorios': True,
            'analise_formularios': True,
            'verificacao_ssl': True,
            'deteccao_subdominio': False,  # Pode ser demorado
            'analise_robots_sitemap': True,
            'verificacao_backups': True,
            'scan_profundo': False  # Scan mais agressivo
        }
        
        opcoes = {**opcoes_padrao, **(opcoes or {})}
        
        inicio_scan = time.time()
        
        resultados = {
            'url_alvo': url,
            'timestamp_inicio': datetime.now().isoformat(),
            'opcoes_scan': opcoes,
            'resultados': {
                'tecnologias_detectadas': {},
                'analise_seguranca': {},
                'vulnerabilidades': [],
                'diretorios_arquivos': {},
                'formularios': [],
                'certificado_ssl': {},
                'subdominio_vhosts': [],
                'robots_sitemap': {},
                'arquivos_backup': [],
                'informacoes_servidor': {},
                'score_geral': 0
            },
            'estatisticas': {
                'tempo_total': 0,
                'total_vulnerabilidades': 0,
                'nivel_risco': 'baixo',
                'recomendacoes_prioritarias': []
            },
            'metadados': {
                'versao_scanner': '1.0.0',
                'user_agent': self.session.headers.get('User-Agent'),
                'configuracoes': self.config
            }
        }
        
        try:
            if self.logger:
                self.logger.log_system(f"=== INICIANDO SCAN COMPLETO ROBUSTO ===", "info")
                self.logger.log_system(f"URL Alvo: {url}", "info")
                self.logger.log_system(f"Opções: {opcoes}", "info")
            
            # 1. Verificação inicial e coleta de informações básicas
            if self.logger:
                self.logger.log_system("[1/10] Verificação inicial e coleta de informações básicas", "info")
            
            info_basica = self._verificacao_inicial(url)
            resultados['resultados']['informacoes_servidor'] = info_basica
            
            # 2. Análise de tecnologias web
            if opcoes['analise_tecnologias']:
                if self.logger:
                    self.logger.log_system("[2/10] Análise de tecnologias web (CMS, frameworks, versões)", "info")
                
                resultados['resultados']['tecnologias_detectadas'] = self.tech_analyzer.analisar_site_completo(url)
            
            # 3. Análise de segurança (cabeçalhos, SSL)
            if opcoes['analise_seguranca']:
                if self.logger:
                    self.logger.log_system("[3/10] Análise de cabeçalhos de segurança e SSL/TLS", "info")
                
                resultados['resultados']['analise_seguranca'] = self.security_analyzer._analisar_cabecalhos_seguranca(url)
                
                if opcoes['verificacao_ssl']:
                    resultados['resultados']['certificado_ssl'] = self.security_analyzer._analisar_certificado_ssl(url)
            
            # 4. Análise de robots.txt e sitemap.xml
            if opcoes['analise_robots_sitemap']:
                if self.logger:
                    self.logger.log_system("[4/10] Análise de robots.txt e sitemap.xml", "info")
                
                resultados['resultados']['robots_sitemap'] = self._analisar_robots_sitemap(url)
            
            # 5. Enumeração de diretórios e arquivos
            if opcoes['enumeracao_diretorios']:
                if self.logger:
                    self.logger.log_system("[5/10] Enumeração de diretórios e arquivos sensíveis", "info")
                
                resultados['resultados']['diretorios_arquivos'] = self.dir_scanner.scan_completo(url)
            
            # 6. Verificação de arquivos de backup
            if opcoes['verificacao_backups']:
                if self.logger:
                    self.logger.log_system("[6/10] Verificação de arquivos de backup e configuração", "info")
                
                resultados['resultados']['arquivos_backup'] = self._verificar_arquivos_backup_especificos(url)
            
            # 7. Análise de formulários
            if opcoes['analise_formularios']:
                if self.logger:
                    self.logger.log_system("[7/10] Análise de formulários e parâmetros", "info")
                
                resultados['resultados']['formularios'] = self._analisar_formularios_completo(url)
            
            # 8. Scan de vulnerabilidades
            if opcoes['scan_vulnerabilidades']:
                if self.logger:
                    self.logger.log_system("[8/10] Detecção de vulnerabilidades web (XSS, SQLi, etc.)", "info")
                
                resultados['resultados']['vulnerabilidades'] = self.vuln_scanner._detectar_vulnerabilidades_basicas(url)
            
            # 9. Detecção de subdomínios (opcional)
            if opcoes['deteccao_subdominio']:
                if self.logger:
                    self.logger.log_system("[9/10] Detecção de subdomínios e virtual hosts", "info")
                
                resultados['resultados']['subdominio_vhosts'] = self._detectar_subdominio_vhosts(url)
            
            # 10. Análise final e geração de relatório
            if self.logger:
                self.logger.log_system("[10/10] Análise final e geração de relatório", "info")
            
            # Calcular estatísticas finais
            resultados['estatisticas'] = self._calcular_estatisticas_finais(resultados)
            
            # Calcular tempo total
            tempo_total = time.time() - inicio_scan
            resultados['estatisticas']['tempo_total'] = round(tempo_total, 2)
            resultados['timestamp_fim'] = datetime.now().isoformat()
            
            if self.logger:
                self.logger.log_system(f"=== SCAN COMPLETO FINALIZADO EM {tempo_total:.2f}s ===", "info")
                self.logger.log_system(f"Vulnerabilidades encontradas: {resultados['estatisticas']['total_vulnerabilidades']}", "info")
                self.logger.log_system(f"Nível de risco: {resultados['estatisticas']['nivel_risco'].upper()}", "info")
        
        except Exception as e:
            if self.logger:
                self.logger.log_error("web_scan", f"Erro durante o scan completo: {str(e)}", exception=e)
            
            resultados['erro'] = {
                'mensagem': str(e),
                'timestamp': datetime.now().isoformat()
            }
        
        self.resultados_completos = resultados
        return resultados
    
    def _verificacao_inicial(self, url: str) -> Dict[str, Any]:
        """
        Realiza verificação inicial do site
        
        Args:
            url (str): URL para verificação
        
        Returns:
            Dict: Informações básicas do servidor
        """
        info = {
            'url_final': url,
            'status_code': 0,
            'servidor': '',
            'tecnologia': '',
            'tamanho_pagina': 0,
            'tempo_resposta': 0,
            'redirecionamentos': [],
            'cookies': [],
            'charset': '',
            'idioma': ''
        }
        
        try:
            inicio = time.time()
            response = self.session.get(url, timeout=self.timeout, verify=False, allow_redirects=True)
            tempo_resposta = time.time() - inicio
            
            info.update({
                'url_final': response.url,
                'status_code': response.status_code,
                'servidor': response.headers.get('Server', ''),
                'tecnologia': response.headers.get('X-Powered-By', ''),
                'tamanho_pagina': len(response.content),
                'tempo_resposta': round(tempo_resposta, 3),
                'charset': self._extrair_charset(response),
                'idioma': self._detectar_idioma(response.text)
            })
            
            # Extrair cookies
            if response.cookies:
                info['cookies'] = [{
                    'nome': cookie.name,
                    'valor': cookie.value[:50] + '...' if len(cookie.value) > 50 else cookie.value,
                    'dominio': cookie.domain,
                    'path': cookie.path,
                    'secure': cookie.secure,
                    'httponly': cookie.has_nonstandard_attr('HttpOnly')
                } for cookie in response.cookies]
            
            # Rastrear redirecionamentos
            if response.history:
                info['redirecionamentos'] = [{
                    'de': resp.url,
                    'para': resp.headers.get('Location', ''),
                    'status': resp.status_code
                } for resp in response.history]
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro na verificação inicial: {str(e)}", "initial_check")
            info['erro'] = str(e)
        
        return info
    
    def _extrair_charset(self, response: requests.Response) -> str:
        """
        Extrai charset da resposta
        
        Args:
            response: Resposta HTTP
        
        Returns:
            str: Charset detectado
        """
        content_type = response.headers.get('Content-Type', '')
        
        # Buscar charset no Content-Type
        charset_match = re.search(r'charset=([^;\s]+)', content_type, re.IGNORECASE)
        if charset_match:
            return charset_match.group(1)
        
        # Buscar charset no HTML
        charset_html = re.search(r'<meta[^>]+charset[\s]*=[\s]*["\']?([^"\'>\s]+)', response.text, re.IGNORECASE)
        if charset_html:
            return charset_html.group(1)
        
        return 'utf-8'  # Padrão
    
    def _detectar_idioma(self, html: str) -> str:
        """
        Detecta idioma da página
        
        Args:
            html (str): Conteúdo HTML
        
        Returns:
            str: Idioma detectado
        """
        # Buscar atributo lang
        lang_match = re.search(r'<html[^>]+lang[\s]*=[\s]*["\']?([^"\'>\s]+)', html, re.IGNORECASE)
        if lang_match:
            return lang_match.group(1)
        
        # Buscar meta language
        meta_lang = re.search(r'<meta[^>]+name[\s]*=[\s]*["\']?language["\']?[^>]+content[\s]*=[\s]*["\']?([^"\'>\s]+)', html, re.IGNORECASE)
        if meta_lang:
            return meta_lang.group(1)
        
        return 'desconhecido'
    
    def _analisar_robots_sitemap(self, url: str) -> Dict[str, Any]:
        """
        Analisa robots.txt e sitemap.xml
        
        Args:
            url (str): URL base
        
        Returns:
            Dict: Análise de robots e sitemap
        """
        resultado = {
            'robots_txt': {
                'existe': False,
                'conteudo': '',
                'diretorios_bloqueados': [],
                'sitemaps_referenciados': [],
                'user_agents': []
            },
            'sitemap_xml': {
                'existe': False,
                'urls_encontradas': [],
                'total_urls': 0,
                'tipos_conteudo': []
            }
        }
        
        try:
            # Analisar robots.txt
            robots_url = urljoin(url, '/robots.txt')
            try:
                robots_response = self.session.get(robots_url, timeout=self.timeout, verify=False)
                if robots_response.status_code == 200:
                    resultado['robots_txt']['existe'] = True
                    resultado['robots_txt']['conteudo'] = robots_response.text
                    
                    # Extrair informações do robots.txt
                    linhas = robots_response.text.split('\n')
                    for linha in linhas:
                        linha = linha.strip()
                        if linha.lower().startswith('disallow:'):
                            path = linha.split(':', 1)[1].strip()
                            if path and path != '/':
                                resultado['robots_txt']['diretorios_bloqueados'].append(path)
                        
                        elif linha.lower().startswith('sitemap:'):
                            sitemap_url = linha.split(':', 1)[1].strip()
                            resultado['robots_txt']['sitemaps_referenciados'].append(sitemap_url)
                        
                        elif linha.lower().startswith('user-agent:'):
                            user_agent = linha.split(':', 1)[1].strip()
                            if user_agent not in resultado['robots_txt']['user_agents']:
                                resultado['robots_txt']['user_agents'].append(user_agent)
            
            except Exception:
                pass
            
            # Analisar sitemap.xml
            sitemaps_teste = ['/sitemap.xml', '/sitemap_index.xml', '/sitemap.txt']
            
            for sitemap_path in sitemaps_teste:
                try:
                    sitemap_url = urljoin(url, sitemap_path)
                    sitemap_response = self.session.get(sitemap_url, timeout=self.timeout, verify=False)
                    
                    if sitemap_response.status_code == 200:
                        resultado['sitemap_xml']['existe'] = True
                        
                        if sitemap_path.endswith('.xml'):
                            # Parse XML sitemap
                            urls = re.findall(r'<loc>(.*?)</loc>', sitemap_response.text, re.IGNORECASE)
                            resultado['sitemap_xml']['urls_encontradas'].extend(urls[:50])  # Limitar a 50
                        else:
                            # Parse texto sitemap
                            urls = [linha.strip() for linha in sitemap_response.text.split('\n') if linha.strip().startswith('http')]
                            resultado['sitemap_xml']['urls_encontradas'].extend(urls[:50])
                        
                        break  # Parar no primeiro sitemap encontrado
                
                except Exception:
                    continue
            
            # Processar URLs encontradas
            if resultado['sitemap_xml']['urls_encontradas']:
                resultado['sitemap_xml']['total_urls'] = len(resultado['sitemap_xml']['urls_encontradas'])
                
                # Categorizar tipos de conteúdo
                tipos = set()
                for url_sitemap in resultado['sitemap_xml']['urls_encontradas']:
                    if '/admin' in url_sitemap or '/wp-admin' in url_sitemap:
                        tipos.add('admin')
                    elif '/api' in url_sitemap:
                        tipos.add('api')
                    elif any(ext in url_sitemap for ext in ['.pdf', '.doc', '.xls']):
                        tipos.add('documentos')
                    elif any(ext in url_sitemap for ext in ['.jpg', '.png', '.gif']):
                        tipos.add('imagens')
                    else:
                        tipos.add('paginas')
                
                resultado['sitemap_xml']['tipos_conteudo'] = list(tipos)
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro na análise de robots/sitemap: {str(e)}", "robots_sitemap")
        
        return resultado
    
    def _verificar_arquivos_backup_especificos(self, url: str) -> List[Dict[str, Any]]:
        """
        Verifica arquivos de backup específicos e configurações expostas
        
        Args:
            url (str): URL base
        
        Returns:
            List[Dict]: Arquivos de backup encontrados
        """
        arquivos_backup = []
        
        # Arquivos específicos para testar
        arquivos_criticos = [
            '.env', '.env.local', '.env.production', '.env.backup',
            'config.php.bak', 'wp-config.php.bak', 'database.php.old',
            'backup.sql', 'dump.sql', 'database.sql', 'db_backup.sql',
            'site.zip', 'backup.zip', 'www.zip', 'public_html.zip',
            '.git/config', '.git/HEAD', '.svn/entries',
            'composer.json', 'package.json', 'yarn.lock',
            'Dockerfile', 'docker-compose.yml', '.dockerignore',
            'server.key', 'private.key', 'certificate.crt',
            'id_rsa', 'id_dsa', 'authorized_keys',
            'web.config.bak', 'httpd.conf', 'nginx.conf',
            'error.log', 'access.log', 'debug.log', 'application.log'
        ]
        
        try:
            for arquivo in arquivos_criticos:
                try:
                    arquivo_url = urljoin(url, arquivo)
                    response = self.session.get(arquivo_url, timeout=5, verify=False)
                    
                    if response.status_code in [200, 403, 401]:
                        analise = self._analisar_arquivo_backup(response, arquivo)
                        
                        if analise['critico']:
                            arquivos_backup.append({
                                'url': arquivo_url,
                                'arquivo': arquivo,
                                'status_code': response.status_code,
                                'tamanho': len(response.content),
                                'tipo': analise['tipo'],
                                'nivel_risco': analise['nivel_risco'],
                                'descricao': analise['descricao'],
                                'timestamp': datetime.now().isoformat()
                            })
                
                except Exception:
                    continue
                
                time.sleep(0.1)  # Pequeno delay
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro na verificação de backups: {str(e)}", "backup_check")
        
        return arquivos_backup
    
    def _analisar_arquivo_backup(self, response: requests.Response, arquivo: str) -> Dict[str, Any]:
        """
        Analisa arquivo de backup para determinar criticidade
        
        Args:
            response: Resposta HTTP
            arquivo (str): Nome do arquivo
        
        Returns:
            Dict: Análise do arquivo
        """
        analise = {
            'critico': False,
            'tipo': 'desconhecido',
            'nivel_risco': 'baixo',
            'descricao': ''
        }
        
        status_code = response.status_code
        content = response.text[:1000]  # Primeiros 1000 caracteres
        
        # Arquivos sempre críticos se acessíveis
        arquivos_criticos = ['.env', 'config.php', 'wp-config.php', 'database.php', '.git/', '.svn/']
        
        if any(critico in arquivo for critico in arquivos_criticos):
            analise['critico'] = True
            analise['tipo'] = 'configuracao'
            analise['nivel_risco'] = 'critico'
            analise['descricao'] = f'Arquivo de configuração sensível: {arquivo}'
        
        elif arquivo.endswith(('.sql', '.dump')):
            analise['critico'] = True
            analise['tipo'] = 'database'
            analise['nivel_risco'] = 'alto'
            analise['descricao'] = f'Arquivo de banco de dados: {arquivo}'
        
        elif arquivo.endswith(('.zip', '.tar', '.rar')):
            analise['critico'] = True
            analise['tipo'] = 'archive'
            analise['nivel_risco'] = 'medio'
            analise['descricao'] = f'Arquivo compactado: {arquivo}'
        
        elif arquivo.endswith(('.log')):
            analise['critico'] = True
            analise['tipo'] = 'log'
            analise['nivel_risco'] = 'baixo'
            analise['descricao'] = f'Arquivo de log: {arquivo}'
        
        # Verificar conteúdo para credenciais
        if status_code == 200 and content:
            if any(keyword in content.lower() for keyword in ['password', 'secret', 'key', 'token', 'api_key']):
                analise['nivel_risco'] = 'critico'
                analise['descricao'] += ' (contém credenciais)'
        
        return analise
    
    def _analisar_formularios_completo(self, url: str) -> List[Dict[str, Any]]:
        """
        Análise completa de formulários da página
        
        Args:
            url (str): URL para análise
        
        Returns:
            List[Dict]: Formulários analisados
        """
        formularios = []
        
        try:
            response = self.session.get(url, timeout=self.timeout, verify=False)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for i, form in enumerate(soup.find_all('form')):
                form_info = {
                    'id': i + 1,
                    'action': form.get('action', ''),
                    'method': form.get('method', 'get').lower(),
                    'enctype': form.get('enctype', ''),
                    'inputs': [],
                    'vulnerabilidades': [],
                    'nivel_risco': 'baixo'
                }
                
                # Resolver URL completa
                if form_info['action']:
                    form_info['action_completa'] = urljoin(url, form_info['action'])
                else:
                    form_info['action_completa'] = url
                
                # Analisar inputs
                for input_tag in form.find_all(['input', 'textarea', 'select']):
                    input_info = {
                        'name': input_tag.get('name', ''),
                        'type': input_tag.get('type', 'text'),
                        'value': input_tag.get('value', ''),
                        'required': input_tag.has_attr('required'),
                        'maxlength': input_tag.get('maxlength', ''),
                        'placeholder': input_tag.get('placeholder', '')
                    }
                    
                    if input_info['name']:
                        form_info['inputs'].append(input_info)
                
                # Verificar vulnerabilidades do formulário
                form_info['vulnerabilidades'] = self._verificar_vulnerabilidades_formulario(form_info)
                
                # Calcular nível de risco
                if any(vuln['severidade'] == 'high' for vuln in form_info['vulnerabilidades']):
                    form_info['nivel_risco'] = 'alto'
                elif any(vuln['severidade'] == 'medium' for vuln in form_info['vulnerabilidades']):
                    form_info['nivel_risco'] = 'medio'
                
                formularios.append(form_info)
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro na análise de formulários: {str(e)}", "form_analysis")
        
        return formularios
    
    def _verificar_vulnerabilidades_formulario(self, form_info: Dict) -> List[Dict[str, str]]:
        """
        Verifica vulnerabilidades específicas do formulário
        
        Args:
            form_info (Dict): Informações do formulário
        
        Returns:
            List[Dict]: Vulnerabilidades encontradas
        """
        vulnerabilidades = []
        
        # Verificar CSRF
        if form_info['method'] == 'post':
            tem_csrf = any(
                'csrf' in input_field['name'].lower() or 
                'token' in input_field['name'].lower() or
                '_token' in input_field['name'].lower()
                for input_field in form_info['inputs']
            )
            
            if not tem_csrf:
                vulnerabilidades.append({
                    'tipo': 'csrf',
                    'severidade': 'medium',
                    'descricao': 'Formulário POST sem proteção CSRF'
                })
        
        # Verificar campos de senha sem HTTPS
        if any(input_field['type'] == 'password' for input_field in form_info['inputs']):
            if not form_info['action_completa'].startswith('https://'):
                vulnerabilidades.append({
                    'tipo': 'insecure_password',
                    'severidade': 'high',
                    'descricao': 'Campo de senha em conexão não segura (HTTP)'
                })
        
        # Verificar upload de arquivos
        if any(input_field['type'] == 'file' for input_field in form_info['inputs']):
            vulnerabilidades.append({
                'tipo': 'file_upload',
                'severidade': 'medium',
                'descricao': 'Formulário com upload de arquivo (verificar validações)'
            })
        
        # Verificar campos sem validação de tamanho
        for input_field in form_info['inputs']:
            if input_field['type'] in ['text', 'email', 'url'] and not input_field['maxlength']:
                vulnerabilidades.append({
                    'tipo': 'no_length_validation',
                    'severidade': 'low',
                    'descricao': f'Campo {input_field["name"]} sem limitação de tamanho'
                })
        
        return vulnerabilidades
    
    def _detectar_subdominio_vhosts(self, url: str) -> List[Dict[str, Any]]:
        """
        Detecta subdomínios e virtual hosts (implementação básica)
        
        Args:
            url (str): URL base
        
        Returns:
            List[Dict]: Subdomínios encontrados
        """
        subdomains = []
        
        try:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc
            
            # Lista básica de subdomínios comuns para testar
            subdominios_comuns = [
                'www', 'mail', 'ftp', 'admin', 'test', 'dev', 'staging',
                'api', 'app', 'mobile', 'blog', 'shop', 'store'
            ]
            
            for subdomain in subdominios_comuns:
                try:
                    test_domain = f"{subdomain}.{domain}"
                    test_url = f"{parsed_url.scheme}://{test_domain}"
                    
                    response = self.session.get(test_url, timeout=5, verify=False)
                    
                    if response.status_code in [200, 301, 302, 403]:
                        subdomains.append({
                            'subdomain': test_domain,
                            'url': test_url,
                            'status_code': response.status_code,
                            'titulo': self._extrair_titulo(response.text),
                            'tamanho': len(response.content)
                        })
                
                except Exception:
                    continue
                
                time.sleep(0.2)  # Delay para não sobrecarregar
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro na detecção de subdomínios: {str(e)}", "subdomain_detection")
        
        return subdomains
    
    def _extrair_titulo(self, html: str) -> str:
        """
        Extrai título da página HTML
        
        Args:
            html (str): Conteúdo HTML
        
        Returns:
            str: Título da página
        """
        try:
            soup = BeautifulSoup(html, 'html.parser')
            title_tag = soup.find('title')
            return title_tag.get_text().strip() if title_tag else ''
        except Exception:
            return ''
    
    def _calcular_estatisticas_finais(self, resultados: Dict) -> Dict[str, Any]:
        """
        Calcula estatísticas finais do scan
        
        Args:
            resultados (Dict): Resultados do scan
        
        Returns:
            Dict: Estatísticas calculadas
        """
        estatisticas = {
            'total_vulnerabilidades': 0,
            'vulnerabilidades_por_tipo': {},
            'nivel_risco': 'baixo',
            'score_seguranca': 0,
            'recomendacoes_prioritarias': [],
            'resumo_tecnologias': {},
            'problemas_criticos': []
        }
        
        try:
            # Contar vulnerabilidades
            vulnerabilidades = resultados['resultados'].get('vulnerabilidades', [])
            estatisticas['total_vulnerabilidades'] = len(vulnerabilidades)
            
            # Agrupar por tipo
            for vuln in vulnerabilidades:
                tipo = vuln.get('tipo', 'desconhecido')
                if tipo not in estatisticas['vulnerabilidades_por_tipo']:
                    estatisticas['vulnerabilidades_por_tipo'][tipo] = 0
                estatisticas['vulnerabilidades_por_tipo'][tipo] += 1
            
            # Determinar nível de risco
            vulnerabilidades_criticas = sum(1 for v in vulnerabilidades if v.get('severidade') == 'critical')
            vulnerabilidades_altas = sum(1 for v in vulnerabilidades if v.get('severidade') == 'high')
            
            if vulnerabilidades_criticas > 0:
                estatisticas['nivel_risco'] = 'critico'
            elif vulnerabilidades_altas > 2:
                estatisticas['nivel_risco'] = 'alto'
            elif vulnerabilidades_altas > 0 or len(vulnerabilidades) > 5:
                estatisticas['nivel_risco'] = 'medio'
            
            # Calcular score de segurança
            score_base = 100
            score_base -= vulnerabilidades_criticas * 30
            score_base -= vulnerabilidades_altas * 15
            score_base -= len([v for v in vulnerabilidades if v.get('severidade') == 'medium']) * 5
            score_base -= len([v for v in vulnerabilidades if v.get('severidade') == 'low']) * 2
            
            estatisticas['score_seguranca'] = max(0, score_base)
            
            # Gerar recomendações prioritárias
            if vulnerabilidades_criticas > 0:
                estatisticas['recomendacoes_prioritarias'].append('URGENTE: Corrigir vulnerabilidades críticas imediatamente')
            
            if vulnerabilidades_altas > 0:
                estatisticas['recomendacoes_prioritarias'].append('IMPORTANTE: Corrigir vulnerabilidades de alto risco')
            
            # Verificar problemas de segurança
            analise_seguranca = resultados['resultados'].get('analise_seguranca', {})
            if analise_seguranca.get('score_seguranca', 0) < 50:
                estatisticas['recomendacoes_prioritarias'].append('Implementar cabeçalhos de segurança básicos')
            
            # Resumo de tecnologias
            tecnologias = resultados['resultados'].get('tecnologias_detectadas', {})
            if tecnologias:
                estatisticas['resumo_tecnologias'] = {
                    'cms_detectado': len(tecnologias.get('cms', [])) > 0,
                    'frameworks_detectados': len(tecnologias.get('frameworks', [])),
                    'servidor_web': tecnologias.get('servidores', [{}])[0].get('nome', 'Desconhecido') if tecnologias.get('servidores') else 'Desconhecido'
                }
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro no cálculo de estatísticas: {str(e)}", "stats_calculation")
        
        return estatisticas
    
    def gerar_relatorio_detalhado(self, formato: str = 'json') -> str:
        """
        Gera relatório detalhado dos resultados
        
        Args:
            formato (str): Formato do relatório ('json', 'html', 'txt')
        
        Returns:
            str: Relatório formatado
        """
        if not self.resultados_completos:
            return "Nenhum scan foi executado ainda."
        
        if formato == 'json':
            return json.dumps(self.resultados_completos, indent=2, ensure_ascii=False)
        
        elif formato == 'txt':
            return self._gerar_relatorio_texto()
        
        elif formato == 'html':
            return self._gerar_relatorio_html()
        
        else:
            return "Formato não suportado. Use: json, html ou txt"
    
    def _gerar_relatorio_texto(self) -> str:
        """
        Gera relatório em formato texto
        
        Returns:
            str: Relatório em texto
        """
        resultados = self.resultados_completos
        relatorio = []
        
        relatorio.append("=" * 80)
        relatorio.append("RELATÓRIO DE SEGURANÇA WEB - BUGBOUNTYPY")
        relatorio.append("=" * 80)
        relatorio.append(f"URL Analisada: {resultados['url_alvo']}")
        relatorio.append(f"Data/Hora: {resultados['timestamp_inicio']}")
        relatorio.append(f"Tempo Total: {resultados['estatisticas']['tempo_total']}s")
        relatorio.append("")
        
        # Resumo executivo
        relatorio.append("RESUMO EXECUTIVO")
        relatorio.append("-" * 40)
        relatorio.append(f"Nível de Risco: {resultados['estatisticas']['nivel_risco'].upper()}")
        relatorio.append(f"Score de Segurança: {resultados['estatisticas']['score_seguranca']}/100")
        relatorio.append(f"Total de Vulnerabilidades: {resultados['estatisticas']['total_vulnerabilidades']}")
        relatorio.append("")
        
        # Vulnerabilidades encontradas
        if resultados['resultados']['vulnerabilidades']:
            relatorio.append("VULNERABILIDADES ENCONTRADAS")
            relatorio.append("-" * 40)
            
            for i, vuln in enumerate(resultados['resultados']['vulnerabilidades'], 1):
                relatorio.append(f"{i}. {vuln.get('tipo', 'Desconhecido').upper()}")
                relatorio.append(f"   Severidade: {vuln.get('severidade', 'unknown')}")
                relatorio.append(f"   Descrição: {vuln.get('descricao', 'N/A')}")
                relatorio.append(f"   URL: {vuln.get('url', 'N/A')}")
                relatorio.append("")
        
        # Recomendações
        if resultados['estatisticas']['recomendacoes_prioritarias']:
            relatorio.append("RECOMENDAÇÕES PRIORITÁRIAS")
            relatorio.append("-" * 40)
            for i, rec in enumerate(resultados['estatisticas']['recomendacoes_prioritarias'], 1):
                relatorio.append(f"{i}. {rec}")
            relatorio.append("")
        
        relatorio.append("=" * 80)
        
        return "\n".join(relatorio)
    
    def _gerar_relatorio_html(self) -> str:
        """
        Gera relatório em formato HTML
        
        Returns:
            str: Relatório em HTML
        """
        resultados = self.resultados_completos
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Relatório de Segurança Web - BugBountyPy</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
                .critical {{ background: #ffebee; border-left: 5px solid #f44336; }}
                .high {{ background: #fff3e0; border-left: 5px solid #ff9800; }}
                .medium {{ background: #f3e5f5; border-left: 5px solid #9c27b0; }}
                .low {{ background: #e8f5e8; border-left: 5px solid #4caf50; }}
                .score {{ font-size: 24px; font-weight: bold; }}
                table {{ width: 100%; border-collapse: collapse; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Relatório de Segurança Web</h1>
                <p>URL: {resultados['url_alvo']}</p>
                <p>Data: {resultados['timestamp_inicio']}</p>
            </div>
            
            <div class="section">
                <h2>Resumo Executivo</h2>
                <p><strong>Nível de Risco:</strong> <span class="{resultados['estatisticas']['nivel_risco']}">{resultados['estatisticas']['nivel_risco'].upper()}</span></p>
                <p><strong>Score de Segurança:</strong> <span class="score">{resultados['estatisticas']['score_seguranca']}/100</span></p>
                <p><strong>Total de Vulnerabilidades:</strong> {resultados['estatisticas']['total_vulnerabilidades']}</p>
                <p><strong>Tempo de Execução:</strong> {resultados['estatisticas']['tempo_total']}s</p>
            </div>
        """
        
        # Adicionar vulnerabilidades
        if resultados['resultados']['vulnerabilidades']:
            html += """
            <div class="section">
                <h2>Vulnerabilidades Encontradas</h2>
                <table>
                    <tr>
                        <th>Tipo</th>
                        <th>Severidade</th>
                        <th>Descrição</th>
                        <th>URL</th>
                    </tr>
            """
            
            for vuln in resultados['resultados']['vulnerabilidades']:
                html += f"""
                    <tr class="{vuln.get('severidade', 'low')}">
                        <td>{vuln.get('tipo', 'Desconhecido')}</td>
                        <td>{vuln.get('severidade', 'unknown')}</td>
                        <td>{vuln.get('descricao', 'N/A')}</td>
                        <td>{vuln.get('url', 'N/A')}</td>
                    </tr>
                """
            
            html += "</table></div>"
        
        html += """
        </body>
        </html>
        """
        
        return html