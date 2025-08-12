#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BugBountyPy - Suíte de Testes Automatizados
Testes unitários, de integração e de ferramentas para o sistema BugBountyPy
"""

import os
import sys
import json
import time
import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, List, Any

# Adicionar src ao path para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Importar módulos do sistema
try:
    from src.core.config_manager import ConfigManager
    from src.core.engine import BugBountyEngine
    from src.utils.logger import BugBountyLogger
    from src.tools.tool_manager import ToolManager
    from src.utils.interactive_menu import InteractiveMenu
    from src.utils.menu_manager import MenuManager
    from src.utils.automated_tests import AutomatedTests
    from src.utils.progress_interface import ProgressInterface
except ImportError as e:
    print(f"Erro ao importar módulos: {e}")
    print("Certifique-se de que todos os módulos estão no diretório src/")
    sys.exit(1)

from colorama import init, Fore, Style

# Inicializar colorama
init(autoreset=True)


class TestConfigManager(unittest.TestCase):
    """
    Testes para o ConfigManager
    """
    
    def setUp(self):
        """
        Configuração inicial para cada teste
        """
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir) / "config"
        self.config_dir.mkdir(exist_ok=True)
        
        # Criar arquivo de configuração de teste
        self.config_file = self.config_dir / "config.json"
        test_config = {
            "version": "1.0",
            "timeout_default": 300,
            "max_threads": 5,
            "log_level": "info"
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(test_config, f)
    
    def tearDown(self):
        """
        Limpeza após cada teste
        """
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_config_manager_initialization(self):
        """
        Testa a inicialização do ConfigManager
        """
        config_manager = ConfigManager()
        
        self.assertIsNotNone(config_manager)
        self.assertEqual(config_manager.config['version'], '1.0')
        self.assertEqual(config_manager.config['timeout_default'], 300)
    
    def test_config_manager_invalid_path(self):
        """
        Testa ConfigManager com caminho inválido
        """
        with self.assertRaises(Exception):
            ConfigManager("/caminho/inexistente")
    
    def test_config_update(self):
        """
        Testa atualização de configuração
        """
        config_manager = ConfigManager()
        
        # Atualizar configuração
        config_manager.config['timeout_default'] = 600
        
        self.assertEqual(config_manager.config['timeout_default'], 600)


class TestLogger(unittest.TestCase):
    """
    Testes para o sistema de logging
    """
    
    def setUp(self):
        """
        Configuração inicial para cada teste
        """
        self.temp_dir = tempfile.mkdtemp()
        self.logs_dir = Path(self.temp_dir) / "logs"
        self.logs_dir.mkdir(exist_ok=True)
    
    def tearDown(self):
        """
        Limpeza após cada teste
        """
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_logger_initialization(self):
        """
        Testa a inicialização do Logger
        """
        logger = BugBountyLogger(str(self.logs_dir))
        
        self.assertIsNotNone(logger)
        self.assertTrue(self.logs_dir.exists())
    
    def test_log_system_message(self):
        """
        Testa logging de mensagem do sistema
        """
        logger = BugBountyLogger(str(self.logs_dir))
        
        # Log de teste
        logger.log_system("Teste de mensagem", "info")
        
        # Verificar se o arquivo de log foi criado
        system_log = self.logs_dir / "system.log"
        self.assertTrue(system_log.exists())
    
    def test_log_error_message(self):
        """
        Testa logging de mensagem de erro
        """
        logger = BugBountyLogger(str(self.logs_dir))
        
        # Log de erro de teste
        logger.log_error("test_error", "Erro de teste")
        
        # Verificar se o arquivo de log foi criado
        error_log = self.logs_dir / "errors.log"
        self.assertTrue(error_log.exists())


class TestInteractiveMenu(unittest.TestCase):
    """
    Testes para o menu interativo
    """
    
    def setUp(self):
        """
        Configuração inicial para cada teste
        """
        self.menu = InteractiveMenu()
    
    def test_menu_initialization(self):
        """
        Testa a inicialização do menu
        """
        self.assertIsNotNone(self.menu)
        self.assertEqual(self.menu.current_selection, 0)
        self.assertEqual(self.menu.options, [])
    
    def test_terminal_size(self):
        """
        Testa obtenção do tamanho do terminal
        """
        width, height = self.menu.get_terminal_size()
        
        self.assertIsInstance(width, int)
        self.assertIsInstance(height, int)
        self.assertGreater(width, 0)
        self.assertGreater(height, 0)
    
    def test_center_text(self):
        """
        Testa centralização de texto
        """
        text = "Teste"
        centered = self.menu.center_text(text, 20)
        
        self.assertIsInstance(centered, str)
        self.assertIn(text, centered)
    
    def test_remove_color_codes(self):
        """
        Testa remoção de códigos de cor
        """
        colored_text = f"{Fore.RED}Texto colorido{Style.RESET_ALL}"
        clean_text = self.menu._remove_color_codes(colored_text)
        
        self.assertEqual(clean_text, "Texto colorido")
    
    @patch('msvcrt.getch')
    def test_key_input(self, mock_getch):
        """
        Testa captura de entrada de teclado
        """
        # Simular tecla Enter
        mock_getch.return_value = b'\r'
        
        key = self.menu.get_key_input()
        self.assertEqual(key, b'\r')
    
    def test_navigation_handling(self):
        """
        Testa manipulação de navegação
        """
        self.menu.options = [{'text': 'Opção 1'}, {'text': 'Opção 2'}, {'text': 'Opção 3'}]
        
        # Testar navegação para baixo
        result = self.menu.handle_navigation(self.menu.KEY_DOWN)
        self.assertTrue(result)
        self.assertEqual(self.menu.current_selection, 1)
        
        # Testar navegação para cima
        result = self.menu.handle_navigation(self.menu.KEY_UP)
        self.assertTrue(result)
        self.assertEqual(self.menu.current_selection, 0)
        
        # Testar Enter
        result = self.menu.handle_navigation(self.menu.KEY_ENTER)
        self.assertFalse(result)
        
        # Testar ESC
        result = self.menu.handle_navigation(self.menu.KEY_ESC)
        self.assertFalse(result)
        self.assertEqual(self.menu.current_selection, -1)


class TestToolManager(unittest.TestCase):
    """
    Testes para o gerenciador de ferramentas
    """
    
    def setUp(self):
        """
        Configuração inicial para cada teste
        """
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir) / "config"
        self.config_dir.mkdir(exist_ok=True)
        self.logs_dir = Path(self.temp_dir) / "logs"
        self.logs_dir.mkdir(exist_ok=True)
        
        # Criar arquivo de configuração de ferramentas
        tools_config = {
            "reconnaissance": {
                "test_tool": {
                    "command": "echo 'test output'",
                    "output_parser": "generic",
                    "timeout": 30
                }
            }
        }
        
        tools_file = self.config_dir / "tools.json"
        with open(tools_file, 'w') as f:
            json.dump(tools_config, f)
        
        # Inicializar componentes
        self.config_manager = ConfigManager()
        self.logger = BugBountyLogger(str(self.logs_dir))
        self.tool_manager = ToolManager(self.config_manager, self.logger)
    
    def tearDown(self):
        """
        Limpeza após cada teste
        """
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_tool_manager_initialization(self):
        """
        Testa a inicialização do ToolManager
        """
        self.assertIsNotNone(self.tool_manager)
        self.assertIsNotNone(self.tool_manager.config_manager)
        self.assertIsNotNone(self.tool_manager.logger)
    
    def test_list_available_tools(self):
        """
        Testa listagem de ferramentas disponíveis
        """
        tools = self.tool_manager.listar_ferramentas_disponiveis()
        
        self.assertIsInstance(tools, dict)
        self.assertIn('reconnaissance', tools)
    
    @patch('subprocess.run')
    def test_execute_tool(self, mock_subprocess):
        """
        Testa execução de ferramenta
        """
        # Configurar mock
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "test output"
        mock_result.stderr = ""
        mock_subprocess.return_value = mock_result
        
        # Executar ferramenta de teste
        result = self.tool_manager.executar_ferramenta(
            "test_tool", "example.com", self.temp_dir, {}
        )
        
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get('sucesso', False))


class TestBugBountyEngine(unittest.TestCase):
    """
    Testes para o engine principal
    """
    
    def setUp(self):
        """
        Configuração inicial para cada teste
        """
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir) / "config"
        self.config_dir.mkdir(exist_ok=True)
        self.logs_dir = Path(self.temp_dir) / "logs"
        self.logs_dir.mkdir(exist_ok=True)
        
        # Criar configurações mínimas
        config_file = self.config_dir / "config.json"
        with open(config_file, 'w') as f:
            json.dump({"version": "1.0"}, f)
        
        tools_file = self.config_dir / "tools.json"
        with open(tools_file, 'w') as f:
            json.dump({"reconnaissance": {}}, f)
        
        # Inicializar componentes
        self.config_manager = ConfigManager()
        self.logger = BugBountyLogger(str(self.logs_dir))
        self.engine = BugBountyEngine(self.config_manager, self.logger)
    
    def tearDown(self):
        """
        Limpeza após cada teste
        """
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_engine_initialization(self):
        """
        Testa a inicialização do Engine
        """
        self.assertIsNotNone(self.engine)
        self.assertIsNotNone(self.engine.config_manager)
        self.assertIsNotNone(self.engine.logger)
        self.assertIsNotNone(self.engine.tool_manager)
    
    def test_available_phases(self):
        """
        Testa fases disponíveis
        """
        phases = self.engine.fases_disponiveis
        
        self.assertIsInstance(phases, dict)
        self.assertIn('recon', phases)
        self.assertIn('portscan', phases)
        self.assertIn('dirscan', phases)


class TestMenuManager(unittest.TestCase):
    """
    Testes para o gerenciador de menus
    """
    
    def setUp(self):
        """
        Configuração inicial para cada teste
        """
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir) / "config"
        self.config_dir.mkdir(exist_ok=True)
        self.logs_dir = Path(self.temp_dir) / "logs"
        self.logs_dir.mkdir(exist_ok=True)
        
        # Criar configurações mínimas
        config_file = self.config_dir / "config.json"
        with open(config_file, 'w') as f:
            json.dump({"version": "1.0"}, f)
        
        # Inicializar componentes
        self.config_manager = ConfigManager()
        self.logger = BugBountyLogger(str(self.logs_dir))
        self.menu_manager = MenuManager(self.config_manager, self.logger)
    
    def tearDown(self):
        """
        Limpeza após cada teste
        """
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_menu_manager_initialization(self):
        """
        Testa a inicialização do MenuManager
        """
        self.assertIsNotNone(self.menu_manager)
        self.assertIsNotNone(self.menu_manager.menu)
        self.assertIsNotNone(self.menu_manager.fases_disponiveis)
        self.assertIsNotNone(self.menu_manager.tipos_teste)
    
    def test_available_phases(self):
        """
        Testa fases disponíveis no menu
        """
        phases = self.menu_manager.fases_disponiveis
        
        self.assertIsInstance(phases, dict)
        self.assertIn('recon', phases)
        self.assertIn('portscan', phases)
        self.assertIn('dirscan', phases)
        self.assertIn('vulnscan', phases)
    
    def test_test_types(self):
        """
        Testa tipos de teste disponíveis
        """
        test_types = self.menu_manager.tipos_teste
        
        self.assertIsInstance(test_types, dict)
        self.assertIn('quick', test_types)
        self.assertIn('standard', test_types)
        self.assertIn('comprehensive', test_types)
        self.assertIn('custom', test_types)


class TestIntegration(unittest.TestCase):
    """
    Testes de integração entre componentes
    """
    
    def setUp(self):
        """
        Configuração inicial para cada teste
        """
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir) / "config"
        self.config_dir.mkdir(exist_ok=True)
        self.logs_dir = Path(self.temp_dir) / "logs"
        self.logs_dir.mkdir(exist_ok=True)
        self.results_dir = Path(self.temp_dir) / "results"
        self.results_dir.mkdir(exist_ok=True)
        
        # Criar configurações completas
        config_file = self.config_dir / "config.json"
        config_data = {
            "version": "1.0",
            "timeout_default": 30,
            "max_threads": 2,
            "log_level": "info"
        }
        with open(config_file, 'w') as f:
            json.dump(config_data, f)
        
        tools_file = self.config_dir / "tools.json"
        tools_data = {
            "reconnaissance": {
                "test_recon": {
                    "command": "echo 'subdomain1.example.com\nsubdomain2.example.com'",
                    "output_parser": "generic",
                    "timeout": 30
                }
            }
        }
        with open(tools_file, 'w') as f:
            json.dump(tools_data, f)
    
    def tearDown(self):
        """
        Limpeza após cada teste
        """
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_config_logger_integration(self):
        """
        Testa integração entre ConfigManager e Logger
        """
        config_manager = ConfigManager()
        logger = BugBountyLogger(str(self.logs_dir))
        
        # Testar se ambos funcionam juntos
        self.assertIsNotNone(config_manager.config)
        
        logger.log_system("Teste de integração", "info")
        
        # Verificar se o log foi criado
        system_log = self.logs_dir / "system.log"
        self.assertTrue(system_log.exists())
    
    def test_engine_tool_manager_integration(self):
        """
        Testa integração entre Engine e ToolManager
        """
        config_manager = ConfigManager()
        logger = BugBountyLogger(str(self.logs_dir))
        engine = BugBountyEngine(config_manager, logger)
        
        # Verificar se o engine tem acesso ao tool_manager
        self.assertIsNotNone(engine.tool_manager)
        self.assertIsNotNone(engine.tool_manager.config_manager)
        self.assertIsNotNone(engine.tool_manager.logger)


class TestSystemValidation(unittest.TestCase):
    """
    Testes de validação do sistema
    """
    
    def test_python_version(self):
        """
        Testa se a versão do Python é compatível
        """
        version = sys.version_info
        
        self.assertGreaterEqual(version.major, 3)
        if version.major == 3:
            self.assertGreaterEqual(version.minor, 7)
    
    def test_required_modules(self):
        """
        Testa se os módulos necessários estão disponíveis
        """
        required_modules = [
            'json', 'os', 'sys', 'time', 'pathlib',
            'subprocess', 'datetime', 'colorama'
        ]
        
        for module_name in required_modules:
            try:
                __import__(module_name)
            except ImportError:
                self.fail(f"Módulo necessário não encontrado: {module_name}")
    
    def test_file_structure(self):
        """
        Testa se a estrutura de arquivos está correta
        """
        base_dir = Path(__file__).parent.parent
        
        # Verificar diretórios principais
        required_dirs = ['src', 'config', 'logs', 'results']
        
        for dir_name in required_dirs:
            dir_path = base_dir / dir_name
            if not dir_path.exists():
                print(f"Aviso: Diretório {dir_name} não encontrado em {dir_path}")
        
        # Verificar arquivos principais
        required_files = ['bugbountypy.py', 'requirements.txt']
        
        for file_name in required_files:
            file_path = base_dir / file_name
            if not file_path.exists():
                print(f"Aviso: Arquivo {file_name} não encontrado em {file_path}")


class BugBountyTestSuite:
    """
    Suíte principal de testes do BugBountyPy
    """
    
    def __init__(self):
        """
        Inicializa a suíte de testes
        """
        self.test_results = {
            'total': 0,
            'passed': 0,
            'failed': 0,
            'errors': 0,
            'skipped': 0
        }
        
        self.test_categories = {
            'unit': [
                TestConfigManager,
                TestLogger,
                TestInteractiveMenu,
                TestToolManager,
                TestMenuManager
            ],
            'integration': [
                TestIntegration
            ],
            'system': [
                TestSystemValidation,
                TestBugBountyEngine
            ]
        }
    
    def run_test_category(self, category: str) -> Dict[str, Any]:
        """
        Executa uma categoria específica de testes
        
        Args:
            category (str): Categoria de teste (unit, integration, system)
        
        Returns:
            Dict: Resultados dos testes
        """
        if category not in self.test_categories:
            raise ValueError(f"Categoria de teste inválida: {category}")
        
        print(f"\n{Fore.CYAN}🧪 Executando testes de {category.upper()}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{'=' * 50}{Style.RESET_ALL}")
        
        suite = unittest.TestSuite()
        
        # Adicionar testes da categoria
        for test_class in self.test_categories[category]:
            tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
            suite.addTests(tests)
        
        # Executar testes
        runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
        result = runner.run(suite)
        
        # Compilar resultados
        category_results = {
            'category': category,
            'tests_run': result.testsRun,
            'failures': len(result.failures),
            'errors': len(result.errors),
            'skipped': len(result.skipped),
            'success': result.wasSuccessful()
        }
        
        # Atualizar totais
        self.test_results['total'] += result.testsRun
        self.test_results['failed'] += len(result.failures)
        self.test_results['errors'] += len(result.errors)
        self.test_results['skipped'] += len(result.skipped)
        self.test_results['passed'] += (result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped))
        
        return category_results
    
    def run_all_tests(self) -> Dict[str, Any]:
        """
        Executa todos os testes
        
        Returns:
            Dict: Resultados completos dos testes
        """
        print(f"{Fore.CYAN}🚀 BugBountyPy - Suíte de Testes Automatizados{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{'=' * 60}{Style.RESET_ALL}")
        
        start_time = time.time()
        category_results = []
        
        # Executar cada categoria
        for category in self.test_categories.keys():
            try:
                result = self.run_test_category(category)
                category_results.append(result)
                
                if result['success']:
                    print(f"{Fore.GREEN}✅ {category.upper()}: Todos os testes passaram{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}❌ {category.upper()}: Alguns testes falharam{Style.RESET_ALL}")
            
            except Exception as e:
                print(f"{Fore.RED}❌ Erro ao executar testes de {category}: {str(e)}{Style.RESET_ALL}")
                category_results.append({
                    'category': category,
                    'error': str(e),
                    'success': False
                })
        
        execution_time = time.time() - start_time
        
        # Compilar resultados finais
        final_results = {
            'execution_time': execution_time,
            'total_results': self.test_results,
            'category_results': category_results,
            'overall_success': self.test_results['failed'] == 0 and self.test_results['errors'] == 0
        }
        
        self.print_final_report(final_results)
        
        return final_results
    
    def print_final_report(self, results: Dict[str, Any]):
        """
        Imprime relatório final dos testes
        
        Args:
            results (Dict): Resultados dos testes
        """
        print(f"\n{Fore.CYAN}📊 RELATÓRIO FINAL DE TESTES{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{'=' * 60}{Style.RESET_ALL}")
        
        # Estatísticas gerais
        total = self.test_results['total']
        passed = self.test_results['passed']
        failed = self.test_results['failed']
        errors = self.test_results['errors']
        skipped = self.test_results['skipped']
        
        print(f"{Fore.WHITE}Total de testes executados: {total}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}✅ Passou: {passed}{Style.RESET_ALL}")
        print(f"{Fore.RED}❌ Falhou: {failed}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}⚠️ Erros: {errors}{Style.RESET_ALL}")
        print(f"{Fore.BLUE}⏭️ Pulados: {skipped}{Style.RESET_ALL}")
        
        # Taxa de sucesso
        if total > 0:
            success_rate = (passed / total) * 100
            print(f"{Fore.CYAN}📈 Taxa de sucesso: {success_rate:.1f}%{Style.RESET_ALL}")
        
        # Tempo de execução
        print(f"{Fore.MAGENTA}⏱️ Tempo de execução: {results['execution_time']:.2f}s{Style.RESET_ALL}")
        
        # Status final
        if results['overall_success']:
            print(f"\n{Fore.GREEN}🎉 TODOS OS TESTES PASSARAM!{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.RED}❌ ALGUNS TESTES FALHARAM{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}💡 Verifique os detalhes acima para mais informações{Style.RESET_ALL}")


def main():
    """
    Função principal para executar os testes
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='BugBountyPy - Suíte de Testes')
    parser.add_argument(
        '--category',
        choices=['unit', 'integration', 'system', 'all'],
        default='all',
        help='Categoria de testes para executar'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Saída detalhada'
    )
    
    args = parser.parse_args()
    
    try:
        # Inicializar suíte de testes
        test_suite = BugBountyTestSuite()
        
        # Executar testes
        if args.category == 'all':
            results = test_suite.run_all_tests()
        else:
            results = test_suite.run_test_category(args.category)
        
        # Código de saída baseado no sucesso
        if isinstance(results, dict) and results.get('overall_success', results.get('success', False)):
            sys.exit(0)
        else:
            sys.exit(1)
    
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠️ Testes interrompidos pelo usuário{Style.RESET_ALL}")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n{Fore.RED}❌ Erro crítico durante execução dos testes: {str(e)}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == '__main__':
    main()