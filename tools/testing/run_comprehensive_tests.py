#!/usr/bin/env python3
"""
Comprehensive Test Execution Script
Runs all tests and generates a detailed report of system status
"""

import subprocess
import sys
import os
import json
import time
from datetime import datetime
from pathlib import Path

class TestRunner:
    def __init__(self):
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'frontend_tests': {},
            'backend_tests': {},
            'integration_tests': {},
            'system_health': {},
            'overall_status': 'UNKNOWN'
        }
        
    def run_command(self, command, cwd=None, timeout=300):
        """Run a command and capture output."""
        try:
            print(f"🔄 Running: {command}")
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return {
                'success': result.returncode == 0,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'stdout': '',
                'stderr': f'Command timed out after {timeout} seconds',
                'returncode': -1
            }
        except Exception as e:
            return {
                'success': False,
                'stdout': '',
                'stderr': str(e),
                'returncode': -1
            }

    def check_prerequisites(self):
        """Check if all prerequisites are installed."""
        print("🔍 Checking Prerequisites...")
        
        prerequisites = {
            'node': 'node --version',
            'npm': 'npm --version',
            'python': 'python --version',
            'pip': 'pip --version'
        }
        
        all_good = True
        for name, command in prerequisites.items():
            result = self.run_command(command)
            if result['success']:
                version = result['stdout'].strip()
                print(f"✅ {name}: {version}")
            else:
                print(f"❌ {name}: Not found or error")
                all_good = False
        
        return all_good

    def run_frontend_tests(self):
        """Run frontend test suite."""
        print("\n🧪 Running Frontend Tests...")
        
        frontend_dir = Path('frontend')
        if not frontend_dir.exists():
            self.results['frontend_tests'] = {
                'success': False,
                'error': 'Frontend directory not found'
            }
            return False
        
        # Check if node_modules exists
        if not (frontend_dir / 'node_modules').exists():
            print("📦 Installing frontend dependencies...")
            install_result = self.run_command('npm install', cwd='frontend')
            if not install_result['success']:
                self.results['frontend_tests'] = {
                    'success': False,
                    'error': 'Failed to install dependencies',
                    'details': install_result['stderr']
                }
                return False
        
        # Run tests
        test_result = self.run_command('npm test', cwd='frontend')
        
        self.results['frontend_tests'] = {
            'success': test_result['success'],
            'output': test_result['stdout'],
            'errors': test_result['stderr']
        }
        
        if test_result['success']:
            print("✅ Frontend tests passed")
        else:
            print("❌ Frontend tests failed")
            print(f"Error: {test_result['stderr']}")
        
        return test_result['success']

    def run_backend_tests(self):
        """Run backend test suite."""
        print("\n🧪 Running Backend Tests...")
        
        backend_dir = Path('backend')
        if not backend_dir.exists():
            self.results['backend_tests'] = {
                'success': False,
                'error': 'Backend directory not found'
            }
            return False
        
        # Check if virtual environment exists
        venv_dir = backend_dir / 'venv'
        if not venv_dir.exists():
            print("🐍 Creating Python virtual environment...")
            venv_result = self.run_command('python -m venv venv', cwd='backend')
            if not venv_result['success']:
                self.results['backend_tests'] = {
                    'success': False,
                    'error': 'Failed to create virtual environment',
                    'details': venv_result['stderr']
                }
                return False
        
        # Install dependencies
        if os.name == 'nt':  # Windows
            pip_command = 'venv\\Scripts\\pip install -r requirements.txt'
            pytest_command = 'venv\\Scripts\\python -m pytest'
        else:  # Unix/Linux/Mac
            pip_command = 'venv/bin/pip install -r requirements.txt'
            pytest_command = 'venv/bin/python -m pytest'
        
        print("📦 Installing backend dependencies...")
        install_result = self.run_command(pip_command, cwd='backend')
        if not install_result['success']:
            print(f"⚠️ Dependency installation warning: {install_result['stderr']}")
        
        # Run tests
        test_result = self.run_command(pytest_command + ' -v', cwd='backend')
        
        self.results['backend_tests'] = {
            'success': test_result['success'],
            'output': test_result['stdout'],
            'errors': test_result['stderr']
        }
        
        if test_result['success']:
            print("✅ Backend tests passed")
        else:
            print("❌ Backend tests failed")
            print(f"Error: {test_result['stderr']}")
        
        return test_result['success']

    def run_integration_tests(self):
        """Run integration tests."""
        print("\n🔗 Running Integration Tests...")
        
        # Check if servers are running
        health_checks = {
            'backend': 'curl -f http://localhost:8000/health || echo "Backend not running"',
            'frontend': 'curl -f http://localhost:3003 || echo "Frontend not running"'
        }
        
        server_status = {}
        for service, command in health_checks.items():
            result = self.run_command(command, timeout=10)
            server_status[service] = result['success']
        
        # Run integration test script if it exists
        integration_script = Path('test_api_integration.py')
        if integration_script.exists():
            test_result = self.run_command('python test_api_integration.py')
            self.results['integration_tests'] = {
                'success': test_result['success'],
                'server_status': server_status,
                'output': test_result['stdout'],
                'errors': test_result['stderr']
            }
        else:
            self.results['integration_tests'] = {
                'success': False,
                'server_status': server_status,
                'error': 'Integration test script not found'
            }
        
        return self.results['integration_tests']['success']

    def check_system_health(self):
        """Check overall system health."""
        print("\n🏥 Checking System Health...")
        
        health_status = {
            'database': False,
            'ai_services': False,
            'file_structure': False,
            'configuration': False
        }
        
        # Check database file
        db_file = Path('backend/security_center.db')
        health_status['database'] = db_file.exists()
        
        # Check AI services directory
        ai_services_dir = Path('ai-services')
        health_status['ai_services'] = ai_services_dir.exists()
        
        # Check file structure
        required_files = [
            'frontend/package.json',
            'backend/requirements.txt',
            'backend/main.py',
            'frontend/src/main.ts'
        ]
        
        health_status['file_structure'] = all(
            Path(file).exists() for file in required_files
        )
        
        # Check configuration files
        config_files = [
            'frontend/vite.config.ts',
            'backend/alembic.ini'
        ]
        
        health_status['configuration'] = all(
            Path(file).exists() for file in config_files
        )
        
        self.results['system_health'] = health_status
        
        # Print health status
        for component, status in health_status.items():
            status_icon = "✅" if status else "❌"
            print(f"{status_icon} {component.replace('_', ' ').title()}: {'OK' if status else 'ISSUE'}")
        
        return all(health_status.values())

    def generate_report(self):
        """Generate comprehensive test report."""
        print("\n📊 Generating Test Report...")
        
        # Calculate overall status
        frontend_ok = self.results['frontend_tests'].get('success', False)
        backend_ok = self.results['backend_tests'].get('success', False)
        integration_ok = self.results['integration_tests'].get('success', False)
        health_ok = all(self.results['system_health'].values())
        
        if all([frontend_ok, backend_ok, integration_ok, health_ok]):
            self.results['overall_status'] = 'EXCELLENT'
        elif frontend_ok and backend_ok and health_ok:
            self.results['overall_status'] = 'GOOD'
        elif health_ok:
            self.results['overall_status'] = 'FAIR'
        else:
            self.results['overall_status'] = 'NEEDS_ATTENTION'
        
        # Save detailed report
        report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        # Print summary
        print("\n" + "="*60)
        print("🎯 COMPREHENSIVE TEST REPORT SUMMARY")
        print("="*60)
        print(f"📅 Timestamp: {self.results['timestamp']}")
        print(f"🎯 Overall Status: {self.results['overall_status']}")
        print()
        
        test_results = [
            ("Frontend Tests", frontend_ok),
            ("Backend Tests", backend_ok),
            ("Integration Tests", integration_ok),
            ("System Health", health_ok)
        ]
        
        for test_name, success in test_results:
            status_icon = "✅" if success else "❌"
            print(f"{status_icon} {test_name}: {'PASS' if success else 'FAIL'}")
        
        print()
        print(f"📄 Detailed report saved to: {report_file}")
        print("="*60)
        
        return self.results['overall_status']

    def run_all_tests(self):
        """Run all tests and generate report."""
        print("🚀 Starting Comprehensive Test Suite")
        print("="*60)
        
        start_time = time.time()
        
        # Check prerequisites
        if not self.check_prerequisites():
            print("❌ Prerequisites check failed. Please install missing dependencies.")
            return False
        
        # Run all test suites
        frontend_success = self.run_frontend_tests()
        backend_success = self.run_backend_tests()
        integration_success = self.run_integration_tests()
        health_success = self.check_system_health()
        
        # Generate report
        overall_status = self.generate_report()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\n⏱️ Total execution time: {duration:.2f} seconds")
        
        # Return success status
        return overall_status in ['EXCELLENT', 'GOOD']


def main():
    """Main execution function."""
    runner = TestRunner()
    success = runner.run_all_tests()
    
    if success:
        print("\n🎉 All tests completed successfully!")
        sys.exit(0)
    else:
        print("\n⚠️ Some tests failed. Please check the report for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
