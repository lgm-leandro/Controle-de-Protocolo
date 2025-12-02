"""
Script de teste para verificar se o servidor está respondendo
Execute: python test_server.py
"""
import requests
import time
import sys

def test_server():
    """Testa se o servidor está respondendo"""
    url = "http://localhost:8000/health"
    
    print("🔍 Testando servidor...")
    print(f"URL: {url}")
    
    try:
        print("\n⏳ Tentando conectar...")
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            print(f"✅ Servidor está respondendo!")
            print(f"Resposta: {response.json()}")
            return True
        else:
            print(f"⚠️  Servidor respondeu com status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Erro: Não foi possível conectar ao servidor")
        print("   Verifique se o servidor está rodando em http://localhost:8000")
        return False
    except requests.exceptions.Timeout:
        print("❌ Erro: Timeout - servidor demorou muito para responder")
        print("   O servidor pode estar travado ou sobrecarregado")
        return False
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("TESTE DE CONECTIVIDADE DO SERVIDOR")
    print("=" * 50)
    
    # Dar um tempo para o servidor iniciar
    print("\n⏳ Aguardando 2 segundos...")
    time.sleep(2)
    
    success = test_server()
    
    if not success:
        print("\n" + "=" * 50)
        print("DIAGNÓSTICO:")
        print("=" * 50)
        print("1. Verifique se o servidor está rodando:")
        print("   python run.py")
        print("\n2. Verifique se a porta 8000 está livre:")
        print("   netstat -ano | findstr :8000")
        print("\n3. Tente acessar diretamente:")
        print("   http://127.0.0.1:8000/health")
        print("\n4. Verifique o terminal do servidor por erros")
        sys.exit(1)
    else:
        print("\n✅ Teste concluído com sucesso!")
        sys.exit(0)

