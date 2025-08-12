#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Analisador de Tecnologias Web
Módulo para análise completa de tecnologias web, CMS, frameworks e versões
"""

import re
import json
import ssl
import socket
import requests
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import hashlib
import base64
from pathlib import Path


class WebTechnologyAnalyzer:
    """
    Analisador de tecnologias web para detecção de CMS, frameworks e versões
    """
    
    def __init__(self, logger=None):
        """
        Inicializa o analisador de tecnologias web
        
        Args:
            logger: Sistema de logging
        """
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Timeout padrão para requisições
        self.timeout = 10
        
        # Carregar assinaturas de tecnologias
        self._carregar_assinaturas()
    
    def _carregar_assinaturas(self):
        """
        Carrega assinaturas de tecnologias web para detecção
        """
        self.assinaturas = {
            'cms': {
                'WordPress': {
                    'headers': ['X-Pingback'],
                    'meta': [r'<meta name="generator" content="WordPress[^"]*"'],
                    'paths': ['/wp-content/', '/wp-admin/', '/wp-includes/'],
                    'files': ['/wp-config.php', '/wp-login.php', '/readme.html'],
                    'cookies': ['wordpress_', 'wp-'],
                    'scripts': ['/wp-content/themes/', '/wp-includes/js/']
                },
                'Joomla': {
                    'headers': [],
                    'meta': [r'<meta name="generator" content="Joomla[^"]*"'],
                    'paths': ['/administrator/', '/components/', '/modules/'],
                    'files': ['/configuration.php', '/htaccess.txt'],
                    'cookies': [],
                    'scripts': ['/media/system/js/']
                },
                'Drupal': {
                    'headers': ['X-Drupal-Cache', 'X-Generator'],
                    'meta': [r'<meta name="Generator" content="Drupal[^"]*"'],
                    'paths': ['/sites/', '/modules/', '/themes/'],
                    'files': ['/CHANGELOG.txt', '/COPYRIGHT.txt'],
                    'cookies': ['SESS'],
                    'scripts': ['/misc/drupal.js']
                },
                'Magento': {
                    'headers': [],
                    'meta': [],
                    'paths': ['/app/', '/skin/', '/js/mage/'],
                    'files': ['/app/etc/local.xml'],
                    'cookies': ['frontend'],
                    'scripts': ['/js/prototype/', '/skin/frontend/']
                },
                'PrestaShop': {
                    'headers': [],
                    'meta': [],
                    'paths': ['/admin/', '/classes/', '/controllers/'],
                    'files': ['/config/settings.inc.php'],
                    'cookies': ['PrestaShop'],
                    'scripts': ['/js/jquery/']
                }
            },
            'frameworks': {
                'Laravel': {
                    'headers': ['X-Powered-By'],
                    'cookies': ['laravel_session'],
                    'paths': ['/vendor/laravel/'],
                    'files': ['/artisan'],
                    'errors': ['Illuminate\\', 'Laravel']
                },
                'CodeIgniter': {
                    'headers': [],
                    'cookies': ['ci_session'],
                    'paths': ['/system/', '/application/'],
                    'files': [],
                    'errors': ['CodeIgniter']
                },
                'Symfony': {
                    'headers': ['X-Powered-By'],
                    'cookies': [],
                    'paths': ['/vendor/symfony/'],
                    'files': [],
                    'errors': ['Symfony\\Component']
                },
                'Django': {
                    'headers': [],
                    'cookies': ['csrftoken', 'sessionid'],
                    'paths': ['/admin/', '/static/admin/'],
                    'files': [],
                    'errors': ['Django']
                },
                'Flask': {
                    'headers': ['Server'],
                    'cookies': ['session'],
                    'paths': [],
                    'files': [],
                    'errors': ['Werkzeug']
                },
                'Express.js': {
                    'headers': ['X-Powered-By'],
                    'cookies': ['connect.sid'],
                    'paths': [],
                    'files': [],
                    'errors': []
                }
            },
            'servidores': {
                'Apache': {
                    'headers': ['Server'],
                    'patterns': [r'Apache[/\\d\\.]+']
                },
                'Nginx': {
                    'headers': ['Server'],
                    'patterns': [r'nginx[/\\d\\.]+']
                },
                'IIS': {
                    'headers': ['Server'],
                    'patterns': [r'Microsoft-IIS[/\\d\\.]+']
                },
                'LiteSpeed': {
                    'headers': ['Server'],
                    'patterns': [r'LiteSpeed']
                }
            },
            'linguagens': {
                'PHP': {
                    'headers': ['X-Powered-By', 'Server'],
                    'patterns': [r'PHP[/\\d\\.]+'],
                    'files': ['/phpinfo.php', '/info.php']
                },
                'ASP.NET': {
                    'headers': ['X-AspNet-Version', 'X-Powered-By'],
                    'patterns': [r'ASP\\.NET'],
                    'files': ['/web.config']
                },
                'Java': {
                    'headers': ['Server'],
                    'patterns': [r'Tomcat', r'JBoss', r'WebLogic'],
                    'files': ['/WEB-INF/']
                },
                'Python': {
                    'headers': ['Server'],
                    'patterns': [r'mod_wsgi', r'Gunicorn', r'uWSGI'],
                    'files': []
                }
            }
        }
    
    def analisar_site_completo(self, url: str) -> Dict[str, Any]:
        """
        Executa análise completa de tecnologias web do site
        
        Args:
            url (str): URL do site para análise
        
        Returns:
            Dict: Resultados da análise completa
        """
        try:
            if self.logger:
                self.logger.log_system(f"Iniciando análise completa de tecnologias para: {url}", "info")
            
            resultados = {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'tecnologias_detectadas': {},
                'cabecalhos_seguranca': {},
                'certificado_ssl': {},
                'informacoes_servidor': {},
                'arquivos_sensiveis': [],
                'formularios_encontrados': [],
                'vulnerabilidades_potenciais': [],
                'score_seguranca': 0
            }
            
            # Análise de tecnologias
            resultados['tecnologias_detectadas'] = self._detectar_tecnologias(url)
            
            # Análise de cabeçalhos de segurança
            resultados['cabecalhos_seguranca'] = self._analisar_cabecalhos_seguranca(url)
            
            # Análise de certificado SSL
            resultados['certificado_ssl'] = self._analisar_certificado_ssl(url)
            
            # Informações do servidor
            resultados['informacoes_servidor'] = self._obter_informacoes_servidor(url)
            
            # Busca por arquivos sensíveis
            resultados['arquivos_sensiveis'] = self._buscar_arquivos_sensiveis(url)
            
            # Análise de formulários
            resultados['formularios_encontrados'] = self._analisar_formularios(url)
            
            # Detecção de vulnerabilidades
            resultados['vulnerabilidades_potenciais'] = self._detectar_vulnerabilidades_basicas(url)
            
            # Calcular score de segurança
            resultados['score_seguranca'] = self._calcular_score_seguranca(resultados)
            
            if self.logger:
                self.logger.log_system(f"Análise completa finalizada para: {url}", "info")
            
            return resultados
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("web_analysis", f"Erro na análise completa: {str(e)}", exception=e)
            return {'erro': str(e), 'url': url}
    
    def _detectar_tecnologias(self, url: str) -> Dict[str, Any]:
        """
        Detecta tecnologias web utilizadas no site
        
        Args:
            url (str): URL para análise
        
        Returns:
            Dict: Tecnologias detectadas
        """
        tecnologias = {
            'cms': [],
            'frameworks': [],
            'servidores': [],
            'linguagens': [],
            'bibliotecas': []
        }
        
        try:
            # Fazer requisição principal
            response = self.session.get(url, timeout=self.timeout, verify=False)
            headers = response.headers
            content = response.text
            
            # Detectar CMS
            for cms, assinatura in self.assinaturas['cms'].items():
                if self._verificar_assinatura(cms, assinatura, headers, content, url):
                    versao = self._detectar_versao_cms(cms, content, url)
                    tecnologias['cms'].append({
                        'nome': cms,
                        'versao': versao,
                        'confianca': self._calcular_confianca(cms, assinatura, headers, content)
                    })
            
            # Detectar frameworks
            for framework, assinatura in self.assinaturas['frameworks'].items():
                if self._verificar_assinatura(framework, assinatura, headers, content, url):
                    tecnologias['frameworks'].append({
                        'nome': framework,
                        'versao': self._detectar_versao_framework(framework, headers, content),
                        'confianca': self._calcular_confianca(framework, assinatura, headers, content)
                    })
            
            # Detectar servidores
            for servidor, assinatura in self.assinaturas['servidores'].items():
                if self._verificar_servidor(servidor, assinatura, headers):
                    versao = self._extrair_versao_servidor(headers.get('Server', ''), assinatura['patterns'])
                    tecnologias['servidores'].append({
                        'nome': servidor,
                        'versao': versao,
                        'header': headers.get('Server', '')
                    })
            
            # Detectar linguagens
            for linguagem, assinatura in self.assinaturas['linguagens'].items():
                if self._verificar_linguagem(linguagem, assinatura, headers):
                    versao = self._extrair_versao_linguagem(headers, assinatura['patterns'])
                    tecnologias['linguagens'].append({
                        'nome': linguagem,
                        'versao': versao
                    })
            
            # Detectar bibliotecas JavaScript
            tecnologias['bibliotecas'] = self._detectar_bibliotecas_js(content)
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("tech_detection", f"Erro na detecção de tecnologias: {str(e)}", exception=e)
        
        return tecnologias
    
    def _verificar_assinatura(self, nome: str, assinatura: Dict, headers: Dict, content: str, url: str) -> bool:
        """
        Verifica se uma assinatura de tecnologia está presente
        
        Args:
            nome (str): Nome da tecnologia
            assinatura (Dict): Assinatura da tecnologia
            headers (Dict): Cabeçalhos HTTP
            content (str): Conteúdo da página
            url (str): URL base
        
        Returns:
            bool: True se a assinatura foi encontrada
        """
        pontos = 0
        
        # Verificar cabeçalhos
        for header in assinatura.get('headers', []):
            if header in headers:
                pontos += 2
        
        # Verificar meta tags
        for pattern in assinatura.get('meta', []):
            if re.search(pattern, content, re.IGNORECASE):
                pontos += 3
        
        # Verificar caminhos específicos
        for path in assinatura.get('paths', []):
            if path in content:
                pontos += 1
        
        # Verificar scripts específicos
        for script in assinatura.get('scripts', []):
            if script in content:
                pontos += 2
        
        # Verificar cookies
        cookies = headers.get('Set-Cookie', '')
        for cookie_pattern in assinatura.get('cookies', []):
            if cookie_pattern in cookies:
                pontos += 2
        
        return pontos >= 2
    
    def _verificar_servidor(self, servidor: str, assinatura: Dict, headers: Dict) -> bool:
        """
        Verifica se um servidor específico está sendo usado
        
        Args:
            servidor (str): Nome do servidor
            assinatura (Dict): Assinatura do servidor
            headers (Dict): Cabeçalhos HTTP
        
        Returns:
            bool: True se o servidor foi detectado
        """
        server_header = headers.get('Server', '').lower()
        
        for pattern in assinatura['patterns']:
            if re.search(pattern.lower(), server_header):
                return True
        
        return False
    
    def _verificar_linguagem(self, linguagem: str, assinatura: Dict, headers: Dict) -> bool:
        """
        Verifica se uma linguagem específica está sendo usada
        
        Args:
            linguagem (str): Nome da linguagem
            assinatura (Dict): Assinatura da linguagem
            headers (Dict): Cabeçalhos HTTP
        
        Returns:
            bool: True se a linguagem foi detectada
        """
        for header_name in assinatura['headers']:
            header_value = headers.get(header_name, '').lower()
            
            for pattern in assinatura['patterns']:
                if re.search(pattern.lower(), header_value):
                    return True
        
        return False
    
    def _detectar_versao_cms(self, cms: str, content: str, url: str) -> Optional[str]:
        """
        Detecta a versão específica do CMS
        
        Args:
            cms (str): Nome do CMS
            content (str): Conteúdo da página
            url (str): URL base
        
        Returns:
            Optional[str]: Versão detectada ou None
        """
        try:
            if cms == 'WordPress':
                # Tentar detectar versão no meta generator
                match = re.search(r'<meta name="generator" content="WordPress ([^"]+)"', content, re.IGNORECASE)
                if match:
                    return match.group(1)
                
                # Tentar detectar versão em arquivos específicos
                try:
                    readme_url = urljoin(url, '/readme.html')
                    readme_response = self.session.get(readme_url, timeout=5, verify=False)
                    if readme_response.status_code == 200:
                        version_match = re.search(r'Version ([\d\.]+)', readme_response.text)
                        if version_match:
                            return version_match.group(1)
                except:
                    pass
            
            elif cms == 'Joomla':
                # Detectar versão no meta generator
                match = re.search(r'<meta name="generator" content="Joomla! - Open Source Content Management - Version ([^"]+)"', content, re.IGNORECASE)
                if match:
                    return match.group(1)
            
            elif cms == 'Drupal':
                # Detectar versão no meta generator
                match = re.search(r'<meta name="Generator" content="Drupal ([^"]+)"', content, re.IGNORECASE)
                if match:
                    return match.group(1)
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro ao detectar versão do {cms}: {str(e)}", "version_detection")
        
        return None
    
    def _detectar_versao_framework(self, framework: str, headers: Dict, content: str) -> Optional[str]:
        """
        Detecta a versão específica do framework
        
        Args:
            framework (str): Nome do framework
            headers (Dict): Cabeçalhos HTTP
            content (str): Conteúdo da página
        
        Returns:
            Optional[str]: Versão detectada ou None
        """
        try:
            if framework == 'Laravel':
                # Verificar cabeçalho X-Powered-By
                powered_by = headers.get('X-Powered-By', '')
                match = re.search(r'Laravel/([\d\.]+)', powered_by)
                if match:
                    return match.group(1)
            
            elif framework == 'Express.js':
                # Verificar cabeçalho X-Powered-By
                powered_by = headers.get('X-Powered-By', '')
                if 'Express' in powered_by:
                    return 'Detectado'
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro ao detectar versão do {framework}: {str(e)}", "version_detection")
        
        return None
    
    def _extrair_versao_servidor(self, server_header: str, patterns: List[str]) -> Optional[str]:
        """
        Extrai a versão do servidor do cabeçalho Server
        
        Args:
            server_header (str): Valor do cabeçalho Server
            patterns (List[str]): Padrões para busca
        
        Returns:
            Optional[str]: Versão extraída ou None
        """
        for pattern in patterns:
            match = re.search(pattern, server_header, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return None
    
    def _extrair_versao_linguagem(self, headers: Dict, patterns: List[str]) -> Optional[str]:
        """
        Extrai a versão da linguagem dos cabeçalhos
        
        Args:
            headers (Dict): Cabeçalhos HTTP
            patterns (List[str]): Padrões para busca
        
        Returns:
            Optional[str]: Versão extraída ou None
        """
        for header_name in ['X-Powered-By', 'Server', 'X-AspNet-Version']:
            header_value = headers.get(header_name, '')
            
            for pattern in patterns:
                match = re.search(pattern, header_value, re.IGNORECASE)
                if match:
                    return match.group(0)
        
        return None
    
    def _detectar_bibliotecas_js(self, content: str) -> List[Dict[str, str]]:
        """
        Detecta bibliotecas JavaScript utilizadas
        
        Args:
            content (str): Conteúdo da página
        
        Returns:
            List[Dict]: Lista de bibliotecas detectadas
        """
        bibliotecas = []
        
        # Padrões para bibliotecas populares
        padroes_bibliotecas = {
            'jQuery': [r'jquery[.-]([\d\.]+)', r'jQuery v([\d\.]+)'],
            'Bootstrap': [r'bootstrap[.-]([\d\.]+)', r'Bootstrap v([\d\.]+)'],
            'Angular': [r'angular[.-]([\d\.]+)', r'Angular ([\d\.]+)'],
            'React': [r'react[.-]([\d\.]+)', r'React ([\d\.]+)'],
            'Vue.js': [r'vue[.-]([\d\.]+)', r'Vue ([\d\.]+)'],
            'Lodash': [r'lodash[.-]([\d\.]+)'],
            'Moment.js': [r'moment[.-]([\d\.]+)'],
            'Chart.js': [r'chart[.-]([\d\.]+)']
        }
        
        for biblioteca, padroes in padroes_bibliotecas.items():
            for padrao in padroes:
                matches = re.finditer(padrao, content, re.IGNORECASE)
                for match in matches:
                    versao = match.group(1) if match.groups() else 'Detectado'
                    bibliotecas.append({
                        'nome': biblioteca,
                        'versao': versao
                    })
                    break  # Evitar duplicatas
        
        return bibliotecas
    
    def _calcular_confianca(self, nome: str, assinatura: Dict, headers: Dict, content: str) -> int:
        """
        Calcula o nível de confiança da detecção
        
        Args:
            nome (str): Nome da tecnologia
            assinatura (Dict): Assinatura da tecnologia
            headers (Dict): Cabeçalhos HTTP
            content (str): Conteúdo da página
        
        Returns:
            int: Nível de confiança (0-100)
        """
        pontos = 0
        total_verificacoes = 0
        
        # Verificar cada tipo de assinatura
        for header in assinatura.get('headers', []):
            total_verificacoes += 1
            if header in headers:
                pontos += 1
        
        for pattern in assinatura.get('meta', []):
            total_verificacoes += 1
            if re.search(pattern, content, re.IGNORECASE):
                pontos += 1
        
        for path in assinatura.get('paths', []):
            total_verificacoes += 1
            if path in content:
                pontos += 1
        
        if total_verificacoes == 0:
            return 50  # Confiança média se não há verificações
        
        return min(100, int((pontos / total_verificacoes) * 100))