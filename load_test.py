#!/usr/bin/env python3
"""
Script para simular carga na API de ML
Funciona em macOS, Windows e Linux

Uso:
    python3 load_test.py               # Teste de carga completo (3 testes progressivos)
    python3 load_test.py --with-errors # Gera apenas erros simulados (15 erros)
    python3 load_test.py --help        # Mostra ajuda
"""

import requests
import time
import random
from concurrent.futures import ThreadPoolExecutor
from typing import Dict
import sys

API_URL = "http://localhost:8000/predict"
HEALTH_URL = "http://localhost:8000/health"
FAIL_URL = "http://localhost:8000/fail"


def make_prediction() -> Dict[str, any]:
    """
    Faz uma predição aleatória
    
    Returns:
        Dict com resultado (success, status_code, latency)
    """
    # Gerar features aleatórias realistas para Iris
    features = [
        round(random.uniform(4.0, 8.0), 1),  # sepal_length
        round(random.uniform(2.0, 4.5), 1),  # sepal_width
        round(random.uniform(1.0, 7.0), 1),  # petal_length
        round(random.uniform(0.1, 2.5), 1)   # petal_width
    ]
    
    start_time = time.time()
    
    try:
        response = requests.post(
            API_URL,
            json={"features": features},
            timeout=5
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        return {
            "success": response.status_code == 200,
            "status_code": response.status_code,
            "latency_ms": latency_ms,
        }
        
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "status_code": 0,
            "latency_ms": 5000,
            "error": "timeout"
        }
    except Exception as e:
        return {
            "success": False,
            "status_code": 0,
            "latency_ms": 0,
            "error": str(e)
        }


def run_load_test(total_requests: int = 1000, concurrent_workers: int = 10):
    """
    Executa teste de carga
    
    Args:
        total_requests: Número total de requisições
        concurrent_workers: Número de workers concorrentes
    """
    print(f"\n{'='*60}")
    print(f"🔥 Teste de Carga")
    print(f"{'='*60}")
    print(f"Total de requisições: {total_requests}")
    print(f"Workers concorrentes: {concurrent_workers}")
    print(f"Iniciando teste...")
    print()
    
    start_time = time.time()
    successes = 0
    failures = 0
    total_latency = 0
    
    with ThreadPoolExecutor(max_workers=concurrent_workers) as executor:
        results = list(executor.map(lambda _: make_prediction(), range(total_requests)))
        
        for result in results:
            if result["success"]:
                successes += 1
                total_latency += result["latency_ms"]
            else:
                failures += 1
    
    duration = time.time() - start_time
    avg_latency = total_latency / successes if successes > 0 else 0
    
    print(f"{'='*60}")
    print(f"✅ Teste Concluído!")
    print(f"{'='*60}")
    print(f"Duração total:        {duration:.2f}s")
    print(f"Requests/segundo:     {total_requests/duration:.2f} req/s")
    print(f"Sucessos:             {successes}/{total_requests} ({(successes/total_requests)*100:.1f}%)")
    print(f"Falhas:               {failures}/{total_requests} ({(failures/total_requests)*100:.1f}%)")
    print(f"Latência média:       {avg_latency:.2f}ms")
    print(f"{'='*60}\n")


def wait_for_api():
    """Aguarda a API ficar disponível"""
    print("⏳ Aguardando API ficar disponível...")
    max_attempts = 30
    attempt = 0
    
    while attempt < max_attempts:
        try:
            response = requests.get(HEALTH_URL, timeout=2)
            if response.status_code == 200:
                print("✅ API disponível!\n")
                return True
        except:
            pass
        
        attempt += 1
        time.sleep(1)
        print(f"   Tentativa {attempt}/{max_attempts}...", end='\r')
    
    print("\n❌ API não respondeu após 30 segundos")
    print("   Verifique se o Docker Compose está rodando:")
    print("   docker-compose ps")
    return False


def generate_errors(n_errors: int = 10):
    """Gera erros simulados para testar monitoramento"""
    print(f"\n🔥 Gerando {n_errors} erros simulados...")
    errors_generated = 0
    
    for i in range(n_errors):
        try:
            response = requests.get(FAIL_URL, timeout=2)
            errors_generated += 1
        except Exception:
            pass
        
        if (i + 1) % 5 == 0:
            print(f"   Progresso: {i+1}/{n_errors} erros gerados")
    
    print(f"✅ {errors_generated} erros gerados com sucesso")
    print("   Verifique os painéis 'Error Rate' e 'Failed Predictions' no Grafana!\n")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║          ML API Load Test - FIAP Demo                    ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
""")
    
    # Verificar se API está disponível
    if not wait_for_api():
        sys.exit(1)
    
    # Verificar argumentos
    if len(sys.argv) > 1:
        if sys.argv[1] == "--with-errors":
            # Modo: gerar erros
            generate_errors(15)
            print("\n" + "="*60)
            print("✨ Erros gerados! Verifique o Grafana.")
            print("="*60)
            print("\n💡 Dica: Para teste de carga completo, execute:")
            print("   python3 load_test.py")
            sys.exit(0)
        elif sys.argv[1] in ["--help", "-h"]:
            # Modo: ajuda
            print("Uso:")
            print("  python3 load_test.py               # Teste de carga completo (3 testes)")
            print("  python3 load_test.py --with-errors # Gera 15 erros simulados")
            print("  python3 load_test.py --help        # Mostra esta mensagem")
            sys.exit(0)
        else:
            # Argumento inválido
            print(f"❌ Argumento inválido: {sys.argv[1]}")
            print("\nUso:")
            print("  python3 load_test.py               # Teste de carga completo")
            print("  python3 load_test.py --with-errors # Gera erros simulados")
            print("  python3 load_test.py --help        # Ajuda")
            sys.exit(1)
    
    # Executar testes progressivos
    print("📊 Executando testes progressivos...")
    print("   Abra o Grafana (http://localhost:3000) para ver os gráficos em tempo real!")
    print()
    print("💡 Dica: Para testar monitoramento de erros, execute:")
    print("   python3 load_test.py --with-errors")
    print()
    
    input("Pressione ENTER para iniciar o Teste 1 (Carga Leve)...")
    print("\n🟢 Teste 1: Carga Leve")
    run_load_test(total_requests=100, concurrent_workers=5)
    
    time.sleep(3)
    
    input("Pressione ENTER para iniciar o Teste 2 (Carga Média)...")
    print("\n🟡 Teste 2: Carga Média")
    run_load_test(total_requests=500, concurrent_workers=10)
    
    time.sleep(3)
    
    input("Pressione ENTER para iniciar o Teste 3 (Carga Pesada)...")
    print("\n🔴 Teste 3: Carga Pesada")
    run_load_test(total_requests=1000, concurrent_workers=20)
    
    print("\n" + "="*60)
    print("✨ Todos os testes concluídos!")
    print("="*60)
    print("\n📊 Verifique os dashboards no Grafana:")
    print("   → http://localhost:3000")
    print("   → Dashboard: ML API Monitoring")
    print()
