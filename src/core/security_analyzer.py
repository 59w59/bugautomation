#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Analisador de Segurança Web
Módulo para análise de cabeçalhos de segurança e vulnerabilidades
"""

import re
import json
import ssl
import socket
import requests
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import hashlib
import base64
from pathlib import Path
import OpenSSL
from cryptography import x509
from cryptography.hazmat.backends import default_backend


class SecurityAnalyzer:
    """
    Analisador de segurança web para cabeçalhos e certificados SSL
    """
    
    def __init__(self, logger=None):
        """
        Inicializa o analisador de segurança
        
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
        
        # Cabeçalhos de segurança importantes
        self.cabecalhos_seguranca = {
            'Strict-Transport-Security': {
                'nome': 'HSTS (HTTP Strict Transport Security)',
                'descricao': 'Força conexões HTTPS e previne downgrade attacks',
                'critico': True,
                'recomendacao': 'max-age=31536000; includeSubDomains; preload'
            },
            'Content-Security-Policy': {
                'nome': 'CSP (Content Security Policy)',
                'descricao': 'Previne ataques XSS e injeção de código',
                'critico': True,
                'recomendacao': 'Configurar política restritiva baseada nas necessidades'
            },
            'X-Frame-Options': {
                'nome': 'X-Frame-Options',
                'descricao': 'Previne ataques de clickjacking',
                'critico': True,
                'recomendacao': 'DENY ou SAMEORIGIN'
            },
            'X-Content-Type-Options': {
                'nome': 'X-Content-Type-Options',
                'descricao': 'Previne MIME type sniffing',
                'critico': False,
                'recomendacao': 'nosniff'
            },
            'Referrer-Policy': {
                'nome': 'Referrer Policy',
                'descricao': 'Controla informações de referrer enviadas',
                'critico': False,
                'recomendacao': 'strict-origin-when-cross-origin'
            },
            'Permissions-Policy': {
                'nome': 'Permissions Policy',
                'descricao': 'Controla acesso a APIs do navegador',
                'critico': False,
                'recomendacao': 'Configurar baseado nas necessidades'
            },
            'X-XSS-Protection': {
                'nome': 'X-XSS-Protection',
                'descricao': 'Ativa proteção XSS do navegador (deprecated)',
                'critico': False,
                'recomendacao': '1; mode=block (melhor usar CSP)'
            }
        }
    
    def _analisar_cabecalhos_seguranca(self, url: str) -> Dict[str, Any]:
        """
        Analisa cabeçalhos de segurança HTTP
        
        Args:
            url (str): URL para análise
        
        Returns:
            Dict: Análise dos cabeçalhos de segurança
        """
        resultado = {
            'cabecalhos_presentes': {},
            'cabecalhos_ausentes': [],
            'configuracoes_inseguras': [],
            'recomendacoes': [],
            'score_seguranca': 0
        }
        
        try:
            # Fazer requisição para obter cabeçalhos
            response = self.session.get(url, timeout=self.timeout, verify=False)
            headers = response.headers
            
            pontos_seguranca = 0
            total_pontos = 0
            
            # Analisar cada cabeçalho de segurança
            for header_name, info in self.cabecalhos_seguranca.items():
                total_pontos += 3 if info['critico'] else 1
                
                if header_name in headers:
                    header_value = headers[header_name]
                    analise = self._analisar_cabecalho_especifico(header_name, header_value)
                    
                    resultado['cabecalhos_presentes'][header_name] = {
                        'valor': header_value,
                        'analise': analise,
                        'info': info
                    }
                    
                    # Calcular pontos baseado na qualidade da configuração
                    if analise['seguro']:
                        pontos_seguranca += 3 if info['critico'] else 1
                    else:
                        pontos_seguranca += 1 if info['critico'] else 0.5
                        resultado['configuracoes_inseguras'].append({
                            'cabecalho': header_name,
                            'problema': analise['problemas'],
                            'recomendacao': info['recomendacao']
                        })
                else:
                    resultado['cabecalhos_ausentes'].append({
                        'cabecalho': header_name,
                        'importancia': 'Crítico' if info['critico'] else 'Recomendado',
                        'descricao': info['descricao'],
                        'recomendacao': info['recomendacao']
                    })
            
            # Calcular score de segurança
            resultado['score_seguranca'] = int((pontos_seguranca / total_pontos) * 100) if total_pontos > 0 else 0
            
            # Gerar recomendações gerais
            resultado['recomendacoes'] = self._gerar_recomendacoes_seguranca(resultado)
            
            # Verificar cabeçalhos perigosos
            resultado['cabecalhos_perigosos'] = self._verificar_cabecalhos_perigosos(headers)
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("security_headers", f"Erro na análise de cabeçalhos: {str(e)}", exception=e)
            resultado['erro'] = str(e)
        
        return resultado
    
    def _analisar_cabecalho_especifico(self, nome: str, valor: str) -> Dict[str, Any]:
        """
        Analisa um cabeçalho de segurança específico
        
        Args:
            nome (str): Nome do cabeçalho
            valor (str): Valor do cabeçalho
        
        Returns:
            Dict: Análise do cabeçalho
        """
        analise = {
            'seguro': True,
            'problemas': [],
            'sugestoes': []
        }
        
        if nome == 'Strict-Transport-Security':
            # Analisar HSTS
            if 'max-age=' not in valor.lower():
                analise['seguro'] = False
                analise['problemas'].append('max-age não especificado')
            else:
                max_age_match = re.search(r'max-age=(\d+)', valor, re.IGNORECASE)
                if max_age_match:
                    max_age = int(max_age_match.group(1))
                    if max_age < 31536000:  # 1 ano
                        analise['sugestoes'].append('Considere aumentar max-age para pelo menos 1 ano')
            
            if 'includesubdomains' not in valor.lower():
                analise['sugestoes'].append('Considere adicionar includeSubDomains')
            
            if 'preload' not in valor.lower():
                analise['sugestoes'].append('Considere adicionar preload para HSTS preload list')
        
        elif nome == 'Content-Security-Policy':
            # Analisar CSP
            if "'unsafe-inline'" in valor:
                analise['seguro'] = False
                analise['problemas'].append('unsafe-inline permite execução de scripts inline')
            
            if "'unsafe-eval'" in valor:
                analise['seguro'] = False
                analise['problemas'].append('unsafe-eval permite eval() e similares')
            
            if 'default-src' not in valor:
                analise['sugestoes'].append('Considere definir default-src como fallback')
            
            if '*' in valor and 'data:' not in valor:
                analise['problemas'].append('Uso de wildcard (*) pode ser muito permissivo')
        
        elif nome == 'X-Frame-Options':
            # Analisar X-Frame-Options
            valor_lower = valor.lower()
            if valor_lower not in ['deny', 'sameorigin'] and not valor_lower.startswith('allow-from'):
                analise['seguro'] = False
                analise['problemas'].append('Valor inválido para X-Frame-Options')
        
        elif nome == 'X-Content-Type-Options':
            # Analisar X-Content-Type-Options
            if valor.lower() != 'nosniff':
                analise['seguro'] = False
                analise['problemas'].append('Valor deve ser "nosniff"')
        
        elif nome == 'Referrer-Policy':
            # Analisar Referrer Policy
            valores_validos = [
                'no-referrer', 'no-referrer-when-downgrade', 'origin',
                'origin-when-cross-origin', 'same-origin', 'strict-origin',
                'strict-origin-when-cross-origin', 'unsafe-url'
            ]
            if valor.lower() not in valores_validos:
                analise['seguro'] = False
                analise['problemas'].append('Valor inválido para Referrer-Policy')
        
        return analise
    
    def _verificar_cabecalhos_perigosos(self, headers: Dict) -> List[Dict[str, str]]:
        """
        Verifica presença de cabeçalhos que podem expor informações
        
        Args:
            headers (Dict): Cabeçalhos HTTP
        
        Returns:
            List[Dict]: Lista de cabeçalhos perigosos encontrados
        """
        cabecalhos_perigosos = []
        
        # Cabeçalhos que podem expor informações sensíveis
        cabecalhos_exposicao = {
            'Server': 'Expõe informações sobre o servidor',
            'X-Powered-By': 'Expõe tecnologia utilizada',
            'X-AspNet-Version': 'Expõe versão do ASP.NET',
            'X-AspNetMvc-Version': 'Expõe versão do ASP.NET MVC',
            'X-Generator': 'Expõe informações sobre o gerador de conteúdo'
        }
        
        for header, descricao in cabecalhos_exposicao.items():
            if header in headers:
                cabecalhos_perigosos.append({
                    'cabecalho': header,
                    'valor': headers[header],
                    'risco': descricao,
                    'recomendacao': f'Remover ou ofuscar o cabeçalho {header}'
                })
        
        return cabecalhos_perigosos
    
    def _gerar_recomendacoes_seguranca(self, resultado: Dict) -> List[str]:
        """
        Gera recomendações de segurança baseadas na análise
        
        Args:
            resultado (Dict): Resultado da análise
        
        Returns:
            List[str]: Lista de recomendações
        """
        recomendacoes = []
        
        # Recomendações baseadas no score
        score = resultado['score_seguranca']
        
        if score < 30:
            recomendacoes.append('CRÍTICO: Implementar cabeçalhos de segurança básicos imediatamente')
        elif score < 60:
            recomendacoes.append('IMPORTANTE: Melhorar configurações de segurança')
        elif score < 80:
            recomendacoes.append('BOM: Considerar implementar cabeçalhos adicionais')
        else:
            recomendacoes.append('EXCELENTE: Configuração de segurança robusta')
        
        # Recomendações específicas para cabeçalhos ausentes críticos
        for ausente in resultado['cabecalhos_ausentes']:
            if ausente['importancia'] == 'Crítico':
                recomendacoes.append(f"Implementar {ausente['cabecalho']}: {ausente['descricao']}")
        
        # Recomendações para configurações inseguras
        for insegura in resultado['configuracoes_inseguras']:
            recomendacoes.append(f"Corrigir {insegura['cabecalho']}: {insegura['recomendacao']}")
        
        return recomendacoes
    
    def _analisar_certificado_ssl(self, url: str) -> Dict[str, Any]:
        """
        Analisa o certificado SSL/TLS do site
        
        Args:
            url (str): URL para análise
        
        Returns:
            Dict: Análise do certificado SSL
        """
        resultado = {
            'ssl_ativo': False,
            'certificado_valido': False,
            'detalhes_certificado': {},
            'problemas_ssl': [],
            'recomendacoes_ssl': []
        }
        
        try:
            parsed_url = urlparse(url)
            hostname = parsed_url.hostname
            port = parsed_url.port or (443 if parsed_url.scheme == 'https' else 80)
            
            if parsed_url.scheme != 'https':
                resultado['problemas_ssl'].append('Site não utiliza HTTPS')
                resultado['recomendacoes_ssl'].append('Implementar HTTPS com certificado SSL válido')
                return resultado
            
            # Obter certificado SSL
            context = ssl.create_default_context()
            
            with socket.create_connection((hostname, port), timeout=self.timeout) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    resultado['ssl_ativo'] = True
                    
                    # Obter informações do certificado
                    cert_der = ssock.getpeercert(binary_form=True)
                    cert_pem = ssock.getpeercert()
                    
                    if cert_pem:
                        resultado['certificado_valido'] = True
                        resultado['detalhes_certificado'] = self._extrair_detalhes_certificado(cert_pem, cert_der)
                        
                        # Verificar problemas no certificado
                        resultado['problemas_ssl'] = self._verificar_problemas_certificado(resultado['detalhes_certificado'])
                        
                        # Gerar recomendações SSL
                        resultado['recomendacoes_ssl'] = self._gerar_recomendacoes_ssl(resultado)
        
        except ssl.SSLError as e:
            resultado['problemas_ssl'].append(f'Erro SSL: {str(e)}')
        except socket.timeout:
            resultado['problemas_ssl'].append('Timeout na conexão SSL')
        except Exception as e:
            if self.logger:
                self.logger.log_error("ssl_analysis", f"Erro na análise SSL: {str(e)}", exception=e)
            resultado['problemas_ssl'].append(f'Erro na análise SSL: {str(e)}')
        
        return resultado
    
    def _extrair_detalhes_certificado(self, cert_pem: Dict, cert_der: bytes) -> Dict[str, Any]:
        """
        Extrai detalhes do certificado SSL
        
        Args:
            cert_pem (Dict): Certificado em formato PEM
            cert_der (bytes): Certificado em formato DER
        
        Returns:
            Dict: Detalhes do certificado
        """
        detalhes = {
            'subject': dict(x[0] for x in cert_pem.get('subject', [])),
            'issuer': dict(x[0] for x in cert_pem.get('issuer', [])),
            'version': cert_pem.get('version'),
            'serial_number': cert_pem.get('serialNumber'),
            'not_before': cert_pem.get('notBefore'),
            'not_after': cert_pem.get('notAfter'),
            'subject_alt_names': [],
            'signature_algorithm': None,
            'key_size': None
        }
        
        try:
            # Extrair Subject Alternative Names
            for name, value in cert_pem.get('subjectAltName', []):
                if name == 'DNS':
                    detalhes['subject_alt_names'].append(value)
            
            # Usar cryptography para detalhes adicionais
            cert_obj = x509.load_der_x509_certificate(cert_der, default_backend())
            
            # Algoritmo de assinatura
            detalhes['signature_algorithm'] = cert_obj.signature_algorithm_oid._name
            
            # Tamanho da chave
            public_key = cert_obj.public_key()
            if hasattr(public_key, 'key_size'):
                detalhes['key_size'] = public_key.key_size
            
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro ao extrair detalhes adicionais do certificado: {str(e)}", "ssl_details")
        
        return detalhes
    
    def _verificar_problemas_certificado(self, detalhes: Dict) -> List[str]:
        """
        Verifica problemas no certificado SSL
        
        Args:
            detalhes (Dict): Detalhes do certificado
        
        Returns:
            List[str]: Lista de problemas encontrados
        """
        problemas = []
        
        try:
            # Verificar expiração
            if detalhes.get('not_after'):
                not_after = datetime.strptime(detalhes['not_after'], '%b %d %H:%M:%S %Y %Z')
                dias_restantes = (not_after - datetime.now()).days
                
                if dias_restantes < 0:
                    problemas.append('Certificado expirado')
                elif dias_restantes < 30:
                    problemas.append(f'Certificado expira em {dias_restantes} dias')
            
            # Verificar tamanho da chave
            key_size = detalhes.get('key_size')
            if key_size and key_size < 2048:
                problemas.append(f'Tamanho da chave muito pequeno: {key_size} bits (recomendado: 2048+)')
            
            # Verificar algoritmo de assinatura
            sig_alg = detalhes.get('signature_algorithm', '').lower()
            if 'sha1' in sig_alg:
                problemas.append('Algoritmo de assinatura SHA-1 é inseguro')
            elif 'md5' in sig_alg:
                problemas.append('Algoritmo de assinatura MD5 é inseguro')
        
        except Exception as e:
            if self.logger:
                self.logger.log_debug(f"Erro ao verificar problemas do certificado: {str(e)}", "ssl_problems")
        
        return problemas
    
    def _gerar_recomendacoes_ssl(self, resultado: Dict) -> List[str]:
        """
        Gera recomendações para SSL/TLS
        
        Args:
            resultado (Dict): Resultado da análise SSL
        
        Returns:
            List[str]: Lista de recomendações
        """
        recomendacoes = []
        
        if not resultado['ssl_ativo']:
            recomendacoes.append('Implementar HTTPS com certificado SSL válido')
            return recomendacoes
        
        if not resultado['certificado_valido']:
            recomendacoes.append('Corrigir problemas no certificado SSL')
        
        # Recomendações baseadas nos problemas encontrados
        for problema in resultado['problemas_ssl']:
            if 'expira' in problema.lower():
                recomendacoes.append('Renovar certificado SSL antes da expiração')
            elif 'tamanho da chave' in problema.lower():
                recomendacoes.append('Gerar novo certificado com chave de pelo menos 2048 bits')
            elif 'sha-1' in problema.lower() or 'md5' in problema.lower():
                recomendacoes.append('Atualizar certificado com algoritmo de assinatura seguro (SHA-256+)')
        
        # Recomendações gerais
        if not resultado['problemas_ssl']:
            recomendacoes.append('Configuração SSL adequada')
            recomendacoes.append('Considerar implementar HSTS para maior segurança')
        
        return recomendacoes