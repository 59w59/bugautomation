#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Scanner de Diretórios e Arquivos
Módulo para enumeração avançada de diretórios e arquivos sensíveis
"""

import re
import json
import time
import random
import requests
import threading
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Any, Optional, Tuple, Set
from datetime import datetime
import hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib3
from queue import Queue

# Desabilitar warnings SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class DirectoryScanner:
    """
    Scanner avançado de diretórios e arquivos sensíveis
    """
    
    def __init__(self, logger=None, max_threads=10):
        """
        Inicializa o scanner de diretórios
        
        Args:
            logger: Sistema de logging
            max_threads (int): Número máximo de threads
        """
        self.logger = logger
        self.max_threads = max_threads
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Configurações de scan
        self.timeout = 10
        self.delay_between_requests = 0.1
        self.max_redirects = 3
        
        # Códigos de status interessantes
        self.status_codes_interessantes = [200, 201, 202, 204, 301, 302, 307, 308, 401, 403, 405, 500, 503]
        
        # Carregar wordlists e padrões
        self._carregar_wordlists()
        self._carregar_extensoes()
        
        # Resultados encontrados
        self.resultados = []
        self.urls_testadas = set()
        
        # Lock para thread safety
        self.lock = threading.Lock()
    
    def _carregar_wordlists(self):
        """
        Carrega wordlists para enumeração de diretórios
        """
        self.wordlists = {
            'diretorios_comuns': [
                'admin', 'administrator', 'login', 'panel', 'dashboard', 'control',
                'cpanel', 'wp-admin', 'wp-content', 'wp-includes', 'wordpress',
                'joomla', 'drupal', 'magento', 'prestashop', 'opencart',
                'phpmyadmin', 'pma', 'mysql', 'database', 'db', 'sql',
                'backup', 'backups', 'bak', 'old', 'temp', 'tmp', 'test',
                'dev', 'development', 'staging', 'beta', 'alpha', 'demo',
                'api', 'rest', 'webservice', 'service', 'services',
                'upload', 'uploads', 'files', 'file', 'documents', 'docs',
                'images', 'img', 'pics', 'pictures', 'photos', 'media',
                'css', 'js', 'javascript', 'scripts', 'assets', 'static',
                'config', 'configuration', 'settings', 'conf', 'cfg',
                'logs', 'log', 'error', 'access', 'debug',
                'cache', 'session', 'sessions', 'data',
                'include', 'includes', 'lib', 'library', 'libraries',
                'vendor', 'node_modules', 'bower_components',
                'public', 'private', 'protected', 'secure', 'security',
                'user', 'users', 'account', 'accounts', 'profile', 'profiles',
                'home', 'index', 'main', 'default', 'welcome',
                'about', 'contact', 'help', 'support', 'faq',
                'search', 'find', 'browse', 'category', 'categories',
                'news', 'blog', 'article', 'post', 'posts',
                'shop', 'store', 'cart', 'checkout', 'payment',
                'download', 'downloads', 'software', 'tools',
                'mobile', 'app', 'application', 'apps',
                'old', 'backup', 'archive', 'archives'
            ],
            'arquivos_sensiveis': [
                'robots.txt', 'sitemap.xml', 'sitemap.txt', 'humans.txt',
                '.htaccess', '.htpasswd', '.env', '.git', '.svn',
                'web.config', 'app.config', 'config.php', 'config.inc.php',
                'configuration.php', 'settings.php', 'database.php',
                'wp-config.php', 'wp-config-sample.php', 'wp-settings.php',
                'config.xml', 'config.json', 'config.yml', 'config.yaml',
                'package.json', 'composer.json', 'bower.json',
                'readme.txt', 'readme.md', 'readme.html', 'changelog.txt',
                'license.txt', 'license.md', 'copying.txt',
                'install.php', 'install.txt', 'installation.php',
                'setup.php', 'setup.txt', 'upgrade.php',
                'phpinfo.php', 'info.php', 'test.php', 'debug.php',
                'admin.php', 'login.php', 'auth.php', 'authenticate.php',
                'connect.php', 'connection.php', 'db.php', 'database.php',
                'backup.sql', 'dump.sql', 'database.sql', 'db.sql',
                'error.log', 'access.log', 'debug.log', 'application.log',
                '.DS_Store', 'Thumbs.db', 'desktop.ini',
                'crossdomain.xml', 'clientaccesspolicy.xml',
                'server-status', 'server-info', 'status',
                'trace', 'track', 'options'
            ],
            'backup_files': [
                'backup', 'bak', 'old', 'orig', 'original', 'copy',
                'tmp', 'temp', 'save', 'saved', 'archive',
                '~', '.bak', '.old', '.orig', '.tmp', '.save',
                '.backup', '.copy', '.archive', '.zip', '.tar',
                '.tar.gz', '.rar', '.7z'
            ],
            'tecnologias_especificas': {
                'wordpress': [
                    'wp-admin', 'wp-content', 'wp-includes', 'wp-config.php',
                    'wp-login.php', 'wp-cron.php', 'wp-settings.php',
                    'wp-content/themes', 'wp-content/plugins', 'wp-content/uploads',
                    'wp-admin/admin-ajax.php', 'wp-json', 'wp-json/wp/v2'
                ],
                'joomla': [
                    'administrator', 'components', 'modules', 'plugins',
                    'templates', 'cache', 'logs', 'tmp',
                    'configuration.php', 'htaccess.txt', 'web.config.txt'
                ],
                'drupal': [
                    'sites', 'modules', 'themes', 'profiles', 'core',
                    'sites/default', 'sites/all', 'misc', 'includes',
                    'CHANGELOG.txt', 'COPYRIGHT.txt', 'INSTALL.txt'
                ],
                'php': [
                    'phpinfo.php', 'info.php', 'test.php', 'debug.php',
                    'config.php', 'database.php', 'connect.php',
                    'admin.php', 'login.php', 'auth.php'
                ]
            }
        }
    
    def _carregar_extensoes(self):
        """
        Carrega extensões de arquivos para teste
        """
        self.extensoes = {
            'web': ['.php', '.asp', '.aspx', '.jsp', '.html', '.htm', '.js', '.css'],
            'config': ['.conf', '.config', '.cfg', '.ini', '.xml', '.json', '.yml', '.yaml'],
            'backup': ['.bak', '.old', '.orig', '.tmp', '.backup', '.save', '.copy'],
            'database': ['.sql', '.db', '.sqlite', '.mdb'],
            'archive': ['.zip', '.tar', '.tar.gz', '.rar', '.7z'],
            'log': ['.log', '.txt'],
            'source': ['.php~', '.php.bak', '.php.old', '.inc', '.include']
        }
    
    def _buscar_arquivos_sensiveis(self, url: str) -> List[Dict[str, Any]]:
        """
        Busca arquivos sensíveis no site
        
        Args:
            url (str): URL base para busca
        
        Returns:
            List[Dict]: Lista de arquivos sensíveis encontrados
        """
        arquivos_encontrados = []
        
        try:
            if self.logger:
                self.logger.log_system(f"Iniciando busca de arquivos sensíveis em: {url}", "info")
            
            # Lista de arquivos para testar
            arquivos_teste = []
            
            # Adicionar arquivos sensíveis básicos
            arquivos_teste.extend(self.wordlists['arquivos_sensiveis'])
            
            # Detectar tecnologia e adicionar arquivos específicos
            tecnologia_detectada = self._detectar_tecnologia_basica(url)
            if tecnologia_detectada:
                arquivos_especificos = self.wordlists['tecnologias_especificas'].get(tecnologia_detectada, [])
                arquivos_teste.extend(arquivos_especificos)
            
            # Testar arquivos com múltiplas threads
            with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
                futures = []
                
                for arquivo in arquivos_teste:
                    if arquivo not in self.urls_testadas:
                        future = executor.submit(self._testar_arquivo, url, arquivo)
                        futures.append(future)
                
                # Coletar resultados
                for future in as_completed(futures):
                    try:
                        resultado = future.result()
                        if resultado:
                            arquivos_encontrados.append(resultado)
                    except Exception as e:
                        if self.logger:
                            self.logger.log_debug(f"Erro ao testar arquivo: {str(e)}", "file_test")
            
            # Buscar variações de backup
            arquivos_encontrados.extend(self._buscar_arquivos_backup(url))
            
            if self.logger:
                self.logger.log_system(f"Busca de arquivos concluída. Encontrados: {len(arquivos_encontrados)}", "info")
        
        except Exception as e:
            if self.logger:
                self.logger.log_error("file_search", f"Erro na busca de arquivos: {str(e)}", exception=e)
        
        return arquivos_encontrados
    
    def _detectar_tecnologia_basica(self, url: str) -> Optional[str]:
        """
        Detecta tecnologia básica do site para busca direcionada
        
        Args:
            url (str): URL para análise
        
        Returns:
            Optional[str]: Tecnologia detectada
        """
        try:
            response = self.session.get(url, timeout=self.timeout, verify=False)
            content = response.text.lower()
            headers = response.headers
            
            # Detectar WordPress
            if any(wp_indicator in content for wp_indicator in ['wp-content', 'wp-includes', 'wordpress']):
                return 'wordpress'
            
            # Detectar Joomla
            if any(joomla_indicator in content for joomla_indicator in ['joomla', '/administrator/', '/components/']):
                return 'joomla'
            
            # Detectar Drupal
            if any(drupal_indicator in content for drupal_indicator in ['drupal', '/sites/', '/modules/']):
                return 'drupal'
            
            # Detectar PHP
            if 'php' in headers.get('X-Powered-By', '').lower() or '.php' in url:
                return 'php'
        
        except Exception:
            pass
        
        return None
    
    def _testar_arquivo(self, base_url: str, arquivo: str) -> Optional[Dict[str, Any]]:
        """
        Testa se um arquivo específico existe
        
        Args:
            base_url (str): URL base
            arquivo (str): Nome do arquivo
        
        Returns:
            Optional[Dict]: Informações do arquivo se encontrado
        """
        try:
            url_completa = urljoin(base_url, arquivo)
            
            with self.lock:
                if url_completa in self.urls_testadas:
                    return None
                self.urls_testadas.add(url_completa)
            
            response = self.session.get(
                url_completa, 
                timeout=self.timeout, 
                verify=False, 
                allow_redirects=True
            )
            
            if response.status_code in self.status_codes_interessantes:
                # Analisar conteúdo para determinar se é interessante
                analise = self._analisar_resposta_arquivo(response, arquivo)
                
                if analise['interessante']:
                    return {
                        'url': url_completa,
                        'arquivo': arquivo,
                        'status_code': response.status_code,
                        'tamanho': len(response.content),
                        'content_type': response.headers.get('Content-Type', ''),
                        'analise': analise,
                        'timestamp': datetime.now().isoformat()
                    }
            
            time.sleep(self.delay_between_requests)
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro ao testar arquivo {arquivo}: {str(e)}", "file_test")
        
        return None
    
    def _analisar_resposta_arquivo(self, response: requests.Response, arquivo: str) -> Dict[str, Any]:
        """
        Analisa a resposta para determinar se o arquivo é interessante
        
        Args:
            response: Resposta HTTP
            arquivo (str): Nome do arquivo
        
        Returns:
            Dict: Análise da resposta
        """
        analise = {
            'interessante': False,
            'tipo': 'desconhecido',
            'sensibilidade': 'baixa',
            'detalhes': []
        }
        
        content = response.text
        status_code = response.status_code
        content_type = response.headers.get('Content-Type', '').lower()
        
        # Analisar por status code
        if status_code == 200:
            analise['interessante'] = True
            analise['detalhes'].append(f'Arquivo acessível (HTTP {status_code})')
        elif status_code in [401, 403]:
            analise['interessante'] = True
            analise['detalhes'].append(f'Arquivo protegido (HTTP {status_code})')
        elif status_code in [301, 302, 307, 308]:
            analise['interessante'] = True
            analise['detalhes'].append(f'Redirecionamento (HTTP {status_code})')
        
        # Analisar conteúdo específico
        if arquivo.endswith('.php') and 'php' in content.lower():
            analise['tipo'] = 'codigo_php'
            analise['sensibilidade'] = 'alta'
            analise['detalhes'].append('Código PHP detectado')
        
        elif arquivo in ['robots.txt', 'sitemap.xml']:
            analise['tipo'] = 'informativo'
            analise['sensibilidade'] = 'media'
            if 'disallow:' in content.lower() or '<url>' in content.lower():
                analise['detalhes'].append('Contém informações úteis')
        
        elif any(config_word in arquivo.lower() for config_word in ['config', 'settings', '.env']):
            analise['tipo'] = 'configuracao'
            analise['sensibilidade'] = 'alta'
            analise['detalhes'].append('Arquivo de configuração')
        
        elif any(backup_ext in arquivo.lower() for backup_ext in ['.bak', '.old', '.backup']):
            analise['tipo'] = 'backup'
            analise['sensibilidade'] = 'alta'
            analise['detalhes'].append('Arquivo de backup')
        
        elif 'log' in arquivo.lower():
            analise['tipo'] = 'log'
            analise['sensibilidade'] = 'media'
            analise['detalhes'].append('Arquivo de log')
        
        # Verificar conteúdo sensível
        padroes_sensiveis = {
            'credenciais': [r'password\s*=', r'pwd\s*=', r'secret\s*=', r'key\s*='],
            'database': [r'mysql', r'postgresql', r'mongodb', r'database'],
            'api_keys': [r'api[_-]?key', r'access[_-]?token', r'secret[_-]?key'],
            'paths': [r'[a-zA-Z]:\\[^\s<>"]+', r'/[a-zA-Z0-9/_-]+'],
            'emails': [r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}']
        }
        
        for tipo_sensivel, padroes in padroes_sensiveis.items():
            for padrao in padroes:
                if re.search(padrao, content, re.IGNORECASE):
                    analise['sensibilidade'] = 'alta'
                    analise['detalhes'].append(f'Contém {tipo_sensivel}')
                    break
        
        # Verificar se é uma página de erro padrão
        if any(error_indicator in content.lower() for error_indicator in ['404', 'not found', 'file not found']):
            analise['interessante'] = False
        
        # Verificar se o conteúdo é muito pequeno (provavelmente erro)
        if len(content) < 50 and status_code == 200:
            analise['interessante'] = False
        
        return analise
    
    def _buscar_arquivos_backup(self, url: str) -> List[Dict[str, Any]]:
        """
        Busca variações de backup de arquivos comuns
        
        Args:
            url (str): URL base
        
        Returns:
            List[Dict]: Arquivos de backup encontrados
        """
        backups_encontrados = []
        
        try:
            # Arquivos base para gerar backups
            arquivos_base = [
                'index.php', 'index.html', 'admin.php', 'login.php',
                'config.php', 'database.php', 'connect.php',
                'wp-config.php', 'configuration.php'
            ]
            
            # Extensões de backup
            extensoes_backup = self.extensoes['backup']
            
            # Gerar variações de backup
            arquivos_backup = []
            
            for arquivo_base in arquivos_base:
                # Adicionar extensões de backup
                for ext_backup in extensoes_backup:
                    arquivos_backup.append(f"{arquivo_base}{ext_backup}")
                
                # Variações com ~ (comum em editores)
                arquivos_backup.append(f"{arquivo_base}~")
                
                # Variações com prefixos
                nome_sem_ext = arquivo_base.split('.')[0]
                ext_original = '.' + arquivo_base.split('.')[1] if '.' in arquivo_base else ''
                
                for prefixo in ['old_', 'backup_', 'copy_', 'orig_']:
                    arquivos_backup.append(f"{prefixo}{arquivo_base}")
                
                # Variações com sufixos
                for sufixo in ['_old', '_backup', '_copy', '_orig', '_bak']:
                    arquivos_backup.append(f"{nome_sem_ext}{sufixo}{ext_original}")
            
            # Testar arquivos de backup
            with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
                futures = []
                
                for arquivo_backup in arquivos_backup[:50]:  # Limitar para evitar muitas requisições
                    if arquivo_backup not in self.urls_testadas:
                        future = executor.submit(self._testar_arquivo, url, arquivo_backup)
                        futures.append(future)
                
                for future in as_completed(futures):
                    try:
                        resultado = future.result()
                        if resultado:
                            backups_encontrados.append(resultado)
                    except Exception:
                        continue
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro na busca de backups: {str(e)}", "backup_search")
        
        return backups_encontrados
    
    def enumerar_diretorios(self, url: str, wordlist_personalizada: List[str] = None) -> List[Dict[str, Any]]:
        """
        Enumera diretórios do site
        
        Args:
            url (str): URL base
            wordlist_personalizada (List[str]): Wordlist personalizada
        
        Returns:
            List[Dict]: Diretórios encontrados
        """
        diretorios_encontrados = []
        
        try:
            if self.logger:
                self.logger.log_system(f"Iniciando enumeração de diretórios em: {url}", "info")
            
            # Usar wordlist personalizada ou padrão
            wordlist = wordlist_personalizada or self.wordlists['diretorios_comuns']
            
            # Testar diretórios com múltiplas threads
            with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
                futures = []
                
                for diretorio in wordlist:
                    future = executor.submit(self._testar_diretorio, url, diretorio)
                    futures.append(future)
                
                # Coletar resultados
                for future in as_completed(futures):
                    try:
                        resultado = future.result()
                        if resultado:
                            diretorios_encontrados.append(resultado)
                    except Exception as e:
                        if self.logger:
                            self.logger.log_debug(f"Erro ao testar diretório: {str(e)}", "dir_test")
            
            if self.logger:
                self.logger.log_system(f"Enumeração concluída. Encontrados: {len(diretorios_encontrados)} diretórios", "info")
        
        except Exception as e:
            if self.logger:
                self.logger.log_error("dir_enum", f"Erro na enumeração de diretórios: {str(e)}", exception=e)
        
        return diretorios_encontrados
    
    def _testar_diretorio(self, base_url: str, diretorio: str) -> Optional[Dict[str, Any]]:
        """
        Testa se um diretório específico existe
        
        Args:
            base_url (str): URL base
            diretorio (str): Nome do diretório
        
        Returns:
            Optional[Dict]: Informações do diretório se encontrado
        """
        try:
            # Testar com e sem barra final
            urls_teste = [
                urljoin(base_url, f"{diretorio}/"),
                urljoin(base_url, diretorio)
            ]
            
            for url_teste in urls_teste:
                with self.lock:
                    if url_teste in self.urls_testadas:
                        continue
                    self.urls_testadas.add(url_teste)
                
                response = self.session.get(
                    url_teste, 
                    timeout=self.timeout, 
                    verify=False, 
                    allow_redirects=True
                )
                
                if response.status_code in self.status_codes_interessantes:
                    analise = self._analisar_resposta_diretorio(response, diretorio)
                    
                    if analise['interessante']:
                        return {
                            'url': url_teste,
                            'diretorio': diretorio,
                            'status_code': response.status_code,
                            'tamanho': len(response.content),
                            'content_type': response.headers.get('Content-Type', ''),
                            'analise': analise,
                            'timestamp': datetime.now().isoformat()
                        }
                
                time.sleep(self.delay_between_requests)
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro ao testar diretório {diretorio}: {str(e)}", "dir_test")
        
        return None
    
    def _analisar_resposta_diretorio(self, response: requests.Response, diretorio: str) -> Dict[str, Any]:
        """
        Analisa a resposta para determinar se o diretório é interessante
        
        Args:
            response: Resposta HTTP
            diretorio (str): Nome do diretório
        
        Returns:
            Dict: Análise da resposta
        """
        analise = {
            'interessante': False,
            'tipo': 'diretorio',
            'listagem_ativa': False,
            'protegido': False,
            'detalhes': []
        }
        
        content = response.text
        status_code = response.status_code
        
        # Analisar por status code
        if status_code == 200:
            analise['interessante'] = True
            analise['detalhes'].append(f'Diretório acessível (HTTP {status_code})')
            
            # Verificar se há listagem de diretório
            if any(indicator in content.lower() for indicator in ['index of', 'directory listing', 'parent directory']):
                analise['listagem_ativa'] = True
                analise['detalhes'].append('Listagem de diretório ativa')
        
        elif status_code in [401, 403]:
            analise['interessante'] = True
            analise['protegido'] = True
            analise['detalhes'].append(f'Diretório protegido (HTTP {status_code})')
        
        elif status_code in [301, 302, 307, 308]:
            analise['interessante'] = True
            analise['detalhes'].append(f'Redirecionamento (HTTP {status_code})')
        
        # Verificar se é uma página de erro padrão
        if any(error_indicator in content.lower() for error_indicator in ['404', 'not found', 'page not found']):
            analise['interessante'] = False
        
        # Verificar conteúdo muito pequeno
        if len(content) < 100 and status_code == 200:
            analise['interessante'] = False
        
        return analise
    
    def scan_completo(self, url: str, wordlist_personalizada: List[str] = None) -> Dict[str, Any]:
        """
        Executa scan completo de diretórios e arquivos
        
        Args:
            url (str): URL para scan
            wordlist_personalizada (List[str]): Wordlist personalizada
        
        Returns:
            Dict: Resultados completos do scan
        """
        resultados = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'diretorios_encontrados': [],
            'arquivos_sensiveis': [],
            'estatisticas': {
                'total_diretorios': 0,
                'total_arquivos': 0,
                'urls_testadas': 0,
                'tempo_execucao': 0
            }
        }
        
        inicio = time.time()
        
        try:
            if self.logger:
                self.logger.log_system(f"Iniciando scan completo para: {url}", "info")
            
            # Enumerar diretórios
            resultados['diretorios_encontrados'] = self.enumerar_diretorios(url, wordlist_personalizada)
            
            # Buscar arquivos sensíveis
            resultados['arquivos_sensiveis'] = self._buscar_arquivos_sensiveis(url)
            
            # Calcular estatísticas
            resultados['estatisticas']['total_diretorios'] = len(resultados['diretorios_encontrados'])
            resultados['estatisticas']['total_arquivos'] = len(resultados['arquivos_sensiveis'])
            resultados['estatisticas']['urls_testadas'] = len(self.urls_testadas)
            resultados['estatisticas']['tempo_execucao'] = round(time.time() - inicio, 2)
            
            if self.logger:
                self.logger.log_system(f"Scan completo finalizado em {resultados['estatisticas']['tempo_execucao']}s", "info")
        
        except Exception as e:
            if self.logger:
                self.logger.log_error("directory_scan", f"Erro no scan completo: {str(e)}", exception=e)
            resultados['erro'] = str(e)
        
        return resultados