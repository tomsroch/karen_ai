# diagnostico_wake_word.py
"""
Script de diagnóstico para verificar se tudo está configurado corretamente
"""

import sys
import subprocess

def check_python_version():
    """Verifica versão do Python"""
    print("🐍 Python:")
    version = sys.version_info
    print(f"   Versão: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("   ❌ Python 3.8+ é necessário")
        return False
    else:
        print("   ✅ Versão compatível")
        return True

def check_dependencies():
    """Verifica se todas as dependências estão instaladas"""
    print("\n📦 Dependências:")
    
    required = [
        'sounddevice',
        'soundfile',
        'librosa',
        'sklearn',
        'numpy'
    ]
    
    all_ok = True
    
    for package in required:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - NÃO INSTALADO")
            all_ok = False
    
    return all_ok

def check_audio_devices():
    """Verifica dispositivos de áudio disponíveis"""
    print("\n🎤 Dispositivos de áudio:")
    
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        
        # Encontra dispositivo de entrada padrão
        default_input = sd.query_devices(kind='input')
        
        print(f"   Microfone padrão: {default_input['name']}")
        print(f"   Canais: {default_input['max_input_channels']}")
        print(f"   Sample rate: {default_input['default_samplerate']} Hz")
        
        # Lista todos os dispositivos de entrada
        print("\n   Dispositivos de entrada disponíveis:")
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                print(f"   [{i}] {device['name']}")
        
        return True
    except Exception as e:
        print(f"   ❌ Erro ao verificar dispositivos: {e}")
        return False

def check_model_exists():
    """Verifica se o modelo já foi treinado"""
    print("\n🧠 Modelo:")
    
    from pathlib import Path
    model_path = Path("wake_word_model.pkl")
    
    if model_path.exists():
        print(f"   ✅ Modelo encontrado: {model_path}")
        
        # Tenta carregar o modelo
        try:
            import pickle
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            print(f"   Wake word: '{model_data['wake_word']}'")
            print(f"   Treinado em: {model_data['trained_at']}")
            return True
        except Exception as e:
            print(f"   ⚠️  Modelo existe mas teve erro ao carregar: {e}")
            return False
    else:
        print(f"   ❌ Modelo não encontrado")
        print(f"   Execute: python wake_word_trainer.py")
        return False

def check_samples():
    """Verifica amostras de treino"""
    print("\n📊 Amostras de treino:")
    
    from pathlib import Path
    
    samples_dir = Path("wake_word_samples")
    
    if not samples_dir.exists():
        print("   ⚪ Nenhuma amostra ainda")
        return False
    
    positive_dir = samples_dir / "positive"
    negative_dir = samples_dir / "negative"
    
    positive_count = len(list(positive_dir.glob("*.wav"))) if positive_dir.exists() else 0
    negative_count = len(list(negative_dir.glob("*.wav"))) if negative_dir.exists() else 0
    
    print(f"   Positivas (wake word): {positive_count}")
    print(f"   Negativas (outros): {negative_count}")
    
    if positive_count >= 20 and negative_count >= 20:
        print("   ✅ Amostras suficientes para bom treino")
        return True
    elif positive_count > 0 or negative_count > 0:
        print("   ⚠️  Poucas amostras, recomenda-se 20+ de cada")
        return False
    else:
        print("   ⚪ Nenhuma amostra gravada")
        return False

def test_microphone():
    """Testa gravação do microfone"""
    print("\n🎙️  Teste de microfone:")
    
    try:
        import sounddevice as sd
        import numpy as np
        
        print("   A gravar 1 segundo de áudio...")
        duration = 1.0
        sample_rate = 16000
        
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()
        
        # Verifica se gravou algo
        max_amplitude = np.max(np.abs(recording))
        
        if max_amplitude > 0.01:  # algum som significativo
            print(f"   ✅ Microfone a funcionar! (amplitude: {max_amplitude:.3f})")
            return True
        else:
            print(f"   ⚠️  Microfone muito silencioso (amplitude: {max_amplitude:.3f})")
            print("   Verifica se o microfone está ligado e não está em mute")
            return False
            
    except Exception as e:
        print(f"   ❌ Erro ao testar microfone: {e}")
        return False

def check_system_resources():
    """Verifica recursos do sistema"""
    print("\n💻 Recursos do sistema:")
    
    try:
        import psutil
        
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        print(f"   CPU: {cpu_percent}%")
        print(f"   RAM: {memory.percent}% ({memory.used / 1e9:.1f}GB / {memory.total / 1e9:.1f}GB)")
        
        if cpu_percent > 80:
            print("   ⚠️  CPU muito alta, pode afetar performance")
        if memory.percent > 85:
            print("   ⚠️  RAM quase cheia, pode afetar performance")
        
        return True
    except ImportError:
        print("   ⚪ psutil não instalado (opcional)")
        return True

def generate_report():
    """Gera relatório completo"""
    print("\n" + "="*60)
    print("DIAGNÓSTICO DO SISTEMA DE WAKE WORD")
    print("="*60 + "\n")
    
    checks = {
        'Python': check_python_version(),
        'Dependências': check_dependencies(),
        'Áudio': check_audio_devices(),
        'Modelo': check_model_exists(),
        'Amostras': check_samples(),
        'Microfone': test_microphone(),
        'Sistema': check_system_resources()
    }
    
    print("\n" + "="*60)
    print("RESUMO")
    print("="*60)
    
    for check, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check}")
    
    all_ok = all(checks.values())
    
    print("\n" + "="*60)
    if all_ok:
        print("✅ SISTEMA PRONTO!")
        print("   Podes usar o sistema de wake word")
    else:
        print("⚠️  AÇÃO NECESSÁRIA")
        
        if not checks['Dependências']:
            print("\n1. Instala dependências:")
            print("   pip install -r wake_word_requirements.txt")
        
        if not checks['Modelo']:
            print("\n2. Treina o modelo:")
            print("   python wake_word_trainer.py")
        
        if not checks['Microfone']:
            print("\n3. Verifica microfone:")
            print("   - Está ligado?")
            print("   - Não está em mute?")
            print("   - É o dispositivo padrão?")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        generate_report()
    except KeyboardInterrupt:
        print("\n\nDiagnóstico interrompido")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
