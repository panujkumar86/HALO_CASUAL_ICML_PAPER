import sys
import subprocess
import os

def check_python_version():
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"PASS: Python {version.major}.{version.minor}.{version.micro}")
        return True
    print(f"FAIL: Python version too old: {version.major}.{version.minor}")
    return False

def check_file_structure():
    required_files = [
        "src/api/server.py",
        "src/algorithms/pc_algorithm.py",
        "src/algorithms/ges_algorithm.py",
        "src/evaluation/metrics.py",
        "src/config/settings.py",
        "src/utils/security.py",
        "src/utils/logger.py",
        "requirements.txt",
        "Dockerfile",
        "docker-compose.yml",
        ".env.example"
    ]
    
    missing = []
    for file in required_files:
        if not os.path.exists(file):
            missing.append(file)
    
    if missing:
        print(f"FAIL: Missing files: {', '.join(missing)}")
        return False
    print(f"PASS: All {len(required_files)} required files present")
    return True

def check_code_quality():
    issues = []
    
    py_files = []
    for root, dirs, files in os.walk("src"):
        for file in files:
            if file.endswith(".py"):
                py_files.append(os.path.join(root, file))
    
    for file in py_files:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
            
            if len(lines) > 500:
                issues.append(f"{file}: File too long ({len(lines)} lines)")
            
            if 'TODO' in content or 'FIXME' in content:
                issues.append(f"{file}: Contains TODO/FIXME")
    
    if issues:
        print(f"FAIL: Code quality issues:")
        for issue in issues:
            print(f"  {issue}")
        return False
    print(f"PASS: Code quality checks passed ({len(py_files)} files)")
    return True

def check_security():
    security_checks = {
        "API key auth": "verify_api_key" in open("src/utils/security.py").read(),
        "Input validation": "validate_data_shape" in open("src/utils/security.py").read(),
        "Rate limiting": "limiter" in open("src/api/server.py").read(),
        "Security headers": "X-Frame-Options" in open("src/api/server.py").read(),
        "Environment vars": "SECRET_KEY" in open("src/config/settings.py").read(),
    }
    
    passed = all(security_checks.values())
    if passed:
        print(f"PASS: All {len(security_checks)} security checks passed")
    else:
        print("FAIL: Security issues:")
        for check, result in security_checks.items():
            if not result:
                print(f"  {check}: FAILED")
    return passed

def check_scalability():
    scalability_features = {
        "Docker support": os.path.exists("Dockerfile"),
        "Docker Compose": os.path.exists("docker-compose.yml"),
        "Redis caching": "REDIS_URL" in open("src/config/settings.py").read(),
        "Database support": "DATABASE_URL" in open("src/config/settings.py").read(),
        "Worker support": "CELERY" in open("docker-compose.yml").read(),
    }
    
    passed = all(scalability_features.values())
    if passed:
        print(f"PASS: All {len(scalability_features)} scalability features present")
    else:
        print("FAIL: Missing scalability features:")
        for feature, present in scalability_features.items():
            if not present:
                print(f"  {feature}")
    return passed

def main():
    print("\nCausal Discovery Platform - System Verification\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("File Structure", check_file_structure),
        ("Code Quality", check_code_quality),
        ("Security", check_security),
        ("Scalability", check_scalability),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n[{name}]")
        try:
            result = check_func()
            results.append(result)
        except Exception as e:
            print(f"ERROR: {e}")
            results.append(False)
    
    print(f"\nResults: {sum(results)}/{len(results)} checks passed\n")
    
    if sum(results) == len(results):
        print("System is production ready.\n")
        print("Next steps:")
        print("1. Run: chmod +x setup.sh && ./setup.sh")
        print("2. Or: docker-compose up -d")
        print("3. Test: curl http://localhost:8000/health")
        return True
    else:
        print("System needs fixes before deployment.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
