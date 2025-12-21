#!/usr/bin/env python3
"""
Test runner script for the HR Support Ticket System
"""
import subprocess
import sys
import os
from pathlib import Path

def run_tests(test_type="all", verbose=True):
    """Run tests with specified configuration"""

    # Change to the hr_system directory
    hr_system_dir = Path(__file__).parent / "hr_system"
    os.chdir(hr_system_dir)

    base_cmd = [sys.executable, "-m", "pytest"]

    if verbose:
        base_cmd.append("-v")

    if test_type == "unit":
        base_cmd.extend(["-m", "unit", "tests/test_models.py", "tests/test_auth.py"])
    elif test_type == "integration":
        base_cmd.extend(["-m", "integration", "tests/test_employees.py", "tests/test_tickets.py", "tests/test_employee_dashboard.py"])
    elif test_type == "security":
        base_cmd.extend(["-m", "security", "tests/test_security.py"])
    elif test_type == "performance":
        base_cmd.extend(["-m", "performance", "tests/test_performance.py"])
    elif test_type == "coverage":
        base_cmd.extend(["--cov=app", "--cov-report=html", "--cov-report=term-missing"])
    else:  # all
        base_cmd.append("tests/")

    print(f"Running command: {' '.join(base_cmd)}")
    result = subprocess.run(base_cmd, capture_output=False)

    return result.returncode == 0

def run_specific_test(test_file):
    """Run a specific test file"""
    hr_system_dir = Path(__file__).parent / "hr_system"
    os.chdir(hr_system_dir)

    cmd = [sys.executable, "-m", "pytest", "-v", f"tests/{test_file}"]
    print(f"Running command: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)

    return result.returncode == 0

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_type = sys.argv[1]
        if test_type.endswith(".py"):
            success = run_specific_test(test_type)
        else:
            success = run_tests(test_type)
    else:
        print("Running all tests...")
        success = run_tests("all")

    if success:
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)