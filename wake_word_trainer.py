# wake_word_trainer.py
"""
Sistema de treino para wake word personalizada
Treina um modelo para reconhecer a tua voz a dizer "Karen"
"""

import numpy as np
import sounddevice as sd
import soundfile as sf
from pathlib import Path
import json
from datetime import datetime
import librosa
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
import pickle

class WakeWordTrainer:
    """
    Classe para treinar um modelo de wake word personalizado
    """
    
    def __init__(self, wake_word: str = "Karen", samples_dir: str = "wake_word_samples"):
        self.wake_word = wake_word
        self.samples_dir = Path(samples_dir)
        self.samples_dir.mkdir(exist_ok=True)
        
        # Diretórios para amostras positivas e negativas
        self.positive_dir = self.samples_dir / "positive"
        self.negative_dir = self.samples_dir / "negative"
        self.positive_dir.mkdir(exist_ok=True)
        self.negative_dir.mkdir(exist_ok=True)
        
        # Configurações de áudio
        self.sample_rate = 16000  # 16kHz é o padrão para reconhecimento de voz
        self.duration = 1.5  # 1.5 segundos por amostra
        
        # Modelo
        self.model = None
        self.scaler = StandardScaler()
        
    def record_sample(self, sample_type: str = "positive", sample_num: int = 1):
        """
        Grava uma amostra de áudio
        
        Args:
            sample_type: "positive" (wake word) ou "negative" (outros sons)
            sample_num: número da amostra
        """
        print(f"\n🎤 Preparado para gravar amostra {sample_num} ({sample_type})")
        
        if sample_type == "positive":
            print(f"   Vais dizer: '{self.wake_word}'")
        else:
            print("   Vais dizer qualquer outra coisa (não a wake word)")
        
        input("   Pressiona ENTER quando estiveres pronto...")
        
        print("   🔴 A GRAVAR... (3, 2, 1)")
        
        # Grava áudio
        recording = sd.rec(
            int(self.duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()
        
        print("   ✅ Gravação completa!")
        
        # Guarda ficheiro
        target_dir = self.positive_dir if sample_type == "positive" else self.negative_dir
        filename = f"{sample_type}_{sample_num}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
        filepath = target_dir / filename
        
        sf.write(filepath, recording, self.sample_rate)
        print(f"   💾 Guardado em: {filepath}")
        
        return filepath
    
    def extract_features(self, audio_path: Path):
        """
        Extrai características do áudio (MFCC - Mel Frequency Cepstral Coefficients)
        Estas características são ideais para reconhecimento de voz
        """
        # Carrega áudio
        audio, sr = librosa.load(audio_path, sr=self.sample_rate)
        
        # Extrai MFCCs (13 coeficientes, padrão para reconhecimento de voz)
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
        
        # Calcula a média e desvio padrão de cada coeficiente
        mfccs_mean = np.mean(mfccs, axis=1)
        mfccs_std = np.std(mfccs, axis=1)
        
        # Extrai outras características úteis
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr))
        spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=audio, sr=sr))
        zero_crossing_rate = np.mean(librosa.feature.zero_crossing_rate(audio))
        
        # Combina todas as características num único vetor
        features = np.concatenate([
            mfccs_mean,
            mfccs_std,
            [spectral_centroid, spectral_rolloff, zero_crossing_rate]
        ])
        
        return features
    
    def collect_training_data(self, num_positive: int = 20, num_negative: int = 20):
        """
        Coleta amostras de treino
        
        Args:
            num_positive: número de amostras positivas (wake word)
            num_negative: número de amostras negativas (outros sons)
        """
        print("\n" + "="*60)
        print(f"TREINO DE WAKE WORD: '{self.wake_word}'")
        print("="*60)
        
        print(f"\nVamos gravar {num_positive} amostras da wake word")
        print(f"e {num_negative} amostras de outros sons/palavras.")
        print("\nDicas:")
        print("- Fala de forma natural")
        print("- Varia ligeiramente o tom e velocidade")
        print("- Para as amostras negativas, diz palavras diferentes")
        
        input("\nPressiona ENTER para começar...")
        
        # Grava amostras positivas
        print("\n" + "-"*60)
        print(f"PARTE 1: Gravar '{self.wake_word}' {num_positive} vezes")
        print("-"*60)
        
        for i in range(1, num_positive + 1):
            self.record_sample("positive", i)
            if i < num_positive:
                input("\n   Pausa curta... Pressiona ENTER para a próxima")
        
        # Grava amostras negativas
        print("\n" + "-"*60)
        print(f"PARTE 2: Gravar {num_negative} palavras/sons DIFERENTES")
        print("-"*60)
        print("Exemplos: olá, adeus, hey, ok, sim, não, o teu nome, etc.")
        
        for i in range(1, num_negative + 1):
            self.record_sample("negative", i)
            if i < num_negative:
                input("\n   Pausa curta... Pressiona ENTER para a próxima")
        
        print("\n" + "="*60)
        print("✅ RECOLHA DE DADOS COMPLETA!")
        print("="*60)
    
    def train_model(self):
        """
        Treina o modelo de reconhecimento
        """
        print("\n🧠 A treinar modelo de reconhecimento...")
        
        # Carrega todas as amostras
        X = []  # características
        y = []  # labels (1 = wake word, 0 = outros)
        
        print("   📊 A processar amostras positivas...")
        for audio_file in self.positive_dir.glob("*.wav"):
            features = self.extract_features(audio_file)
            X.append(features)
            y.append(1)  # label positivo
        
        print("   📊 A processar amostras negativas...")
        for audio_file in self.negative_dir.glob("*.wav"):
            features = self.extract_features(audio_file)
            X.append(features)
            y.append(0)  # label negativo
        
        if len(X) == 0:
            print("   ❌ Nenhuma amostra encontrada! Corre collect_training_data() primeiro.")
            return False
        
        X = np.array(X)
        y = np.array(y)
        
        print(f"   📈 Dataset: {len(X)} amostras ({sum(y)} positivas, {len(y)-sum(y)} negativas)")
        
        # Normaliza características
        X_scaled = self.scaler.fit_transform(X)
        
        # Treina modelo (rede neural simples)
        self.model = MLPClassifier(
            hidden_layer_sizes=(100, 50),  # 2 camadas escondidas
            max_iter=1000,
            activation='relu',
            solver='adam',
            random_state=42,
            early_stopping=True,
            validation_fraction=0.2
        )
        
        self.model.fit(X_scaled, y)
        
        # Avalia performance
        score = self.model.score(X_scaled, y)
        print(f"   ✅ Modelo treinado! Precisão: {score*100:.1f}%")
        
        return True
    
    def save_model(self, model_path: str = "wake_word_model.pkl"):
        """
        Guarda o modelo treinado
        """
        if self.model is None:
            print("❌ Nenhum modelo treinado!")
            return False
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'wake_word': self.wake_word,
            'sample_rate': self.sample_rate,
            'trained_at': datetime.now().isoformat()
        }
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"💾 Modelo guardado em: {model_path}")
        return True
    
    def load_model(self, model_path: str = "wake_word_model.pkl"):
        """
        Carrega um modelo já treinado
        """
        try:
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.wake_word = model_data['wake_word']
            self.sample_rate = model_data['sample_rate']
            
            print(f"✅ Modelo carregado: '{self.wake_word}' (treinado em {model_data['trained_at']})")
            return True
        except Exception as e:
            print(f"❌ Erro ao carregar modelo: {e}")
            return False
    
    def test_detection(self):
        """
        Testa a detecção em tempo real
        """
        if self.model is None:
            print("❌ Nenhum modelo carregado!")
            return
        
        print(f"\n🎯 Teste de deteção: diz '{self.wake_word}' ou outras palavras")
        print("   Pressiona Ctrl+C para parar\n")
        
        try:
            while True:
                input("   Pressiona ENTER e depois fala...")
                
                # Grava
                recording = sd.rec(
                    int(self.duration * self.sample_rate),
                    samplerate=self.sample_rate,
                    channels=1,
                    dtype=np.float32
                )
                print("   🔴 A gravar...")
                sd.wait()
                
                # Guarda temporariamente
                temp_file = Path("temp_test.wav")
                sf.write(temp_file, recording, self.sample_rate)
                
                # Extrai características e prediz
                features = self.extract_features(temp_file)
                features_scaled = self.scaler.transform([features])
                
                prediction = self.model.predict(features_scaled)[0]
                probability = self.model.predict_proba(features_scaled)[0]
                
                # Remove ficheiro temporário
                temp_file.unlink()
                
                # Mostra resultado
                if prediction == 1:
                    confidence = probability[1] * 100
                    print(f"   ✅ WAKE WORD DETETADA! (confiança: {confidence:.1f}%)\n")
                else:
                    confidence = probability[0] * 100
                    print(f"   ⚪ Não é a wake word (confiança: {confidence:.1f}%)\n")
                    
        except KeyboardInterrupt:
            print("\n\n   🛑 Teste terminado")


def main():
    """
    Processo completo de treino
    """
    trainer = WakeWordTrainer(wake_word="Karen")
    
    print("\n" + "="*60)
    print("SISTEMA DE TREINO DE WAKE WORD")
    print("="*60)
    print("\nEscolhe uma opção:")
    print("1. Gravar novas amostras e treinar modelo")
    print("2. Treinar modelo com amostras existentes")
    print("3. Testar modelo existente")
    print("4. Processo completo (gravar + treinar + testar)")
    
    choice = input("\nOpção: ").strip()
    
    if choice == "1":
        trainer.collect_training_data(num_positive=20, num_negative=20)
        if trainer.train_model():
            trainer.save_model()
            
            test = input("\nQueres testar o modelo? (s/n): ").strip().lower()
            if test == "s":
                trainer.test_detection()
    
    elif choice == "2":
        if trainer.train_model():
            trainer.save_model()
    
    elif choice == "3":
        if trainer.load_model():
            trainer.test_detection()
    
    elif choice == "4":
        print("\n🚀 Processo completo iniciado!")
        trainer.collect_training_data(num_positive=20, num_negative=20)
        if trainer.train_model():
            trainer.save_model()
            
            test = input("\nQueres testar agora? (s/n): ").strip().lower()
            if test == "s":
                trainer.test_detection()
    
    else:
        print("Opção inválida!")


if __name__ == "__main__":
    main()
