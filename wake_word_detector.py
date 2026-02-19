# wake_word_detector.py
"""
Sistema de detecção contínua de wake word em tempo real
Integra com o sistema Karen
"""

import numpy as np
import sounddevice as sd
import soundfile as sf
from pathlib import Path
import pickle
import librosa
from collections import deque
import threading
import time
from datetime import datetime

class WakeWordDetector:
    """
    Deteta a wake word em tempo real usando áudio contínuo
    """
    
    def __init__(self, model_path: str = "wake_word_model.pkl", threshold: float = 0.7):
        """
        Args:
            model_path: caminho para o modelo treinado
            threshold: limiar de confiança para ativar (0-1)
        """
        self.model_path = model_path
        self.threshold = threshold
        
        # Carrega modelo
        self.load_model()
        
        # Estado
        self.is_running = False
        self.detection_callback = None
        
        # Buffer de áudio circular
        self.buffer_duration = 1.5  # mesma duração do treino
        self.buffer_size = int(self.buffer_duration * self.sample_rate)
        self.audio_buffer = deque(maxlen=self.buffer_size)
        
        # Configurações de detecção
        self.check_interval = 0.3  # verifica a cada 300ms
        self.cooldown_time = 2.0  # 2 segundos de cooldown após deteção
        self.last_detection = 0
        
        # Estatísticas
        self.total_checks = 0
        self.total_detections = 0
        self.false_positives = 0
        
    def load_model(self):
        """Carrega o modelo treinado"""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.wake_word = model_data['wake_word']
            self.sample_rate = model_data['sample_rate']
            
            print(f"✅ Wake word detector carregado: '{self.wake_word}'")
            return True
        except Exception as e:
            print(f"❌ Erro ao carregar modelo: {e}")
            print("   Execute wake_word_trainer.py primeiro para treinar o modelo!")
            self.model = None
            return False
    
    def extract_features(self, audio_data):
        """
        Extrai características do áudio (mesmo método do treino)
        """
        try:
            # Garante que o áudio tem o tamanho correto
            if len(audio_data) < self.buffer_size:
                audio_data = np.pad(audio_data, (0, self.buffer_size - len(audio_data)))
            
            # Extrai MFCCs
            mfccs = librosa.feature.mfcc(y=audio_data, sr=self.sample_rate, n_mfcc=13)
            mfccs_mean = np.mean(mfccs, axis=1)
            mfccs_std = np.std(mfccs, axis=1)
            
            # Outras características
            spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio_data, sr=self.sample_rate))
            spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=audio_data, sr=self.sample_rate))
            zero_crossing_rate = np.mean(librosa.feature.zero_crossing_rate(audio_data))
            
            features = np.concatenate([
                mfccs_mean,
                mfccs_std,
                [spectral_centroid, spectral_rolloff, zero_crossing_rate]
            ])
            
            return features
        except Exception as e:
            print(f"⚠️  Erro ao extrair características: {e}")
            return None
    
    def audio_callback(self, indata, frames, time_info, status):
        """
        Callback chamado continuamente pelo sounddevice
        Alimenta o buffer circular com novo áudio
        """
        if status:
            print(f"⚠️  Status do áudio: {status}")
        
        # Adiciona novos frames ao buffer
        self.audio_buffer.extend(indata[:, 0])  # canal mono
    
    def check_for_wake_word(self):
        """
        Verifica se o buffer atual contém a wake word
        """
        if self.model is None:
            return False, 0.0
        
        # Verifica cooldown
        if time.time() - self.last_detection < self.cooldown_time:
            return False, 0.0
        
        # Converte buffer para array numpy
        if len(self.audio_buffer) < self.buffer_size:
            return False, 0.0
        
        audio_data = np.array(list(self.audio_buffer))
        
        # Extrai características
        features = self.extract_features(audio_data)
        if features is None:
            return False, 0.0
        
        # Predição
        features_scaled = self.scaler.transform([features])
        probability = self.model.predict_proba(features_scaled)[0]
        
        self.total_checks += 1
        
        # Verifica se passou o threshold
        is_wake_word = probability[1] >= self.threshold
        confidence = probability[1]
        
        if is_wake_word:
            self.total_detections += 1
            self.last_detection = time.time()
        
        return is_wake_word, confidence
    
    def detection_loop(self):
        """
        Loop que verifica periodicamente o buffer de áudio
        """
        print(f"🎯 A monitorizar para '{self.wake_word}' (threshold: {self.threshold*100:.0f}%)")
        
        while self.is_running:
            detected, confidence = self.check_for_wake_word()
            
            if detected:
                print(f"\n🔔 WAKE WORD DETETADA! (confiança: {confidence*100:.1f}%)")
                
                # Chama callback se existir
                if self.detection_callback:
                    try:
                        self.detection_callback(confidence)
                    except Exception as e:
                        print(f"⚠️  Erro no callback: {e}")
            
            time.sleep(self.check_interval)
    
    def start(self, callback=None):
        """
        Inicia a detecção contínua
        
        Args:
            callback: função a chamar quando wake word é detetada
                     recebe confidence como argumento
        """
        if self.model is None:
            print("❌ Modelo não carregado!")
            return False
        
        if self.is_running:
            print("⚠️  Detetor já está a correr!")
            return False
        
        self.detection_callback = callback
        self.is_running = True
        
        # Inicia stream de áudio
        self.stream = sd.InputStream(
            callback=self.audio_callback,
            channels=1,
            samplerate=self.sample_rate,
            blocksize=int(self.sample_rate * 0.1)  # 100ms por bloco
        )
        
        # Inicia thread de detecção
        self.detection_thread = threading.Thread(target=self.detection_loop, daemon=True)
        
        print(f"\n🚀 Wake Word Detector INICIADO")
        print(f"   Wake word: '{self.wake_word}'")
        print(f"   Threshold: {self.threshold*100:.0f}%")
        print(f"   Cooldown: {self.cooldown_time}s")
        print("   Pressiona Ctrl+C para parar\n")
        
        self.stream.start()
        self.detection_thread.start()
        
        return True
    
    def stop(self):
        """Para a detecção"""
        if not self.is_running:
            return
        
        print("\n🛑 A parar detetor...")
        
        self.is_running = False
        
        if hasattr(self, 'stream'):
            self.stream.stop()
            self.stream.close()
        
        # Mostra estatísticas
        print(f"\n📊 Estatísticas da sessão:")
        print(f"   Total de verificações: {self.total_checks}")
        print(f"   Total de deteções: {self.total_detections}")
        if self.total_checks > 0:
            print(f"   Taxa de deteção: {(self.total_detections/self.total_checks)*100:.2f}%")
        
        print("✅ Detetor parado")
    
    def get_stats(self):
        """Retorna estatísticas da sessão"""
        return {
            'total_checks': self.total_checks,
            'total_detections': self.total_detections,
            'false_positives': self.false_positives,
            'detection_rate': self.total_detections / max(self.total_checks, 1)
        }


def on_wake_word_detected(confidence):
    """
    Callback de exemplo quando wake word é detetada
    """
    print(f"    👉 Callback ativado! Confiança: {confidence*100:.1f}%")
    print(f"    👉 Hora: {datetime.now().strftime('%H:%M:%S')}")
    # Aqui podes ativar a Karen, fazer um som, etc.


def main():
    """
    Teste standalone do detetor
    """
    detector = WakeWordDetector(threshold=0.7)
    
    if detector.model is None:
        print("\n❌ Não foi possível carregar o modelo!")
        print("   Execute wake_word_trainer.py primeiro para treinar.")
        return
    
    try:
        detector.start(callback=on_wake_word_detected)
        
        # Mantém o programa a correr
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n")
        detector.stop()


if __name__ == "__main__":
    main()
