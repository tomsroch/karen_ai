# karen_wake_word.py
"""
Integração da wake word com o sistema Karen
"""

from wake_word_detector import WakeWordDetector
from state_manager import get_state, set_state
from livekit.agents import Agent
import asyncio
from datetime import datetime

class KarenWakeWord:
    """
    Gestão da wake word para o sistema Karen
    Controla quando a Karen deve estar a ouvir ativamente
    """
    
    def __init__(self, agent_session=None):
        self.detector = WakeWordDetector(
            model_path="wake_word_model.pkl",
            threshold=0.75  # 75% de confiança
        )
        
        self.agent_session = agent_session
        self.is_active = False
        
        # Configurações
        self.auto_sleep_timeout = 300  # 5 minutos de inatividade
        self.last_interaction = None
        
        # Estatísticas
        self.wake_count = 0
        self.session_start = None
    
    def on_wake_word_detected(self, confidence):
        """
        Chamado quando a wake word é detetada
        """
        self.wake_count += 1
        self.last_interaction = datetime.now()
        
        print(f"\n🔔 Karen despertada! (confiança: {confidence*100:.1f}%)")
        print(f"   Despertar #{self.wake_count} desta sessão")
        
        # Ativa o assistente
        set_state("assistant_listening", True)
        
        # Se tiver sessão do agent, pode iniciar interação
        if self.agent_session:
            asyncio.create_task(self.trigger_agent_response())
        
        # Som de confirmação (opcional)
        self.play_wake_sound()
    
    async def trigger_agent_response(self):
        """
        Ativa a Karen para responder
        """
        try:
            # Aqui podes fazer a Karen dizer algo como "Sim?" ou "Estou aqui"
            # ou simplesmente ativar o microfone
            print("   🎤 Karen está a ouvir...")
            
            # Exemplo: gera uma resposta curta
            if hasattr(self.agent_session, 'generate_reply'):
                await self.agent_session.generate_reply(
                    instructions="O utilizador disse a wake word. Responde brevemente tipo 'Sim?' ou 'Diz.'"
                )
        except Exception as e:
            print(f"   ⚠️  Erro ao ativar agent: {e}")
    
    def play_wake_sound(self):
        """
        Toca um som de confirmação quando wake word é detetada
        """
        try:
            from playsound import playsound
            # Podes ter um som tipo "ding" ou "beep"
            # playsound("wake_sound.mp3")
            pass
        except:
            # Se não tiver som, não há problema
            pass
    
    def start(self):
        """
        Inicia o sistema de wake word
        """
        if self.is_active:
            print("⚠️  Wake word já está ativa!")
            return False
        
        print("\n" + "="*60)
        print("SISTEMA DE WAKE WORD KAREN")
        print("="*60)
        
        success = self.detector.start(callback=self.on_wake_word_detected)
        
        if success:
            self.is_active = True
            self.session_start = datetime.now()
            print(f"✅ Sistema de wake word ativo!")
            print(f"   Diz 'Karen' para despertar a assistente")
            print("="*60 + "\n")
            return True
        
        return False
    
    def stop(self):
        """
        Para o sistema de wake word
        """
        if not self.is_active:
            return
        
        print("\n🛑 A desativar wake word...")
        self.detector.stop()
        self.is_active = False
        
        # Mostra estatísticas da sessão
        if self.session_start:
            duration = (datetime.now() - self.session_start).total_seconds()
            print(f"\n📊 Estatísticas da sessão:")
            print(f"   Duração: {duration/60:.1f} minutos")
            print(f"   Vezes despertada: {self.wake_count}")
            print(f"   Média: {self.wake_count/(duration/60):.1f} despertares/minuto")
        
        print("✅ Wake word desativada\n")
    
    def adjust_sensitivity(self, threshold: float):
        """
        Ajusta a sensibilidade da deteção
        
        Args:
            threshold: 0.0 (muito sensível) a 1.0 (muito restritivo)
                      Recomendado: 0.6 - 0.8
        """
        if not 0.0 <= threshold <= 1.0:
            print("❌ Threshold deve estar entre 0.0 e 1.0")
            return False
        
        self.detector.threshold = threshold
        print(f"✅ Sensibilidade ajustada para {threshold*100:.0f}%")
        
        if threshold < 0.6:
            print("   ⚠️  Cuidado: muito sensível, pode ter falsos positivos")
        elif threshold > 0.85:
            print("   ⚠️  Cuidado: muito restritivo, pode não detetar sempre")
        
        return True
    
    def get_stats(self):
        """
        Retorna estatísticas completas
        """
        detector_stats = self.detector.get_stats()
        
        stats = {
            'is_active': self.is_active,
            'wake_count': self.wake_count,
            'session_duration': None,
            'detector_stats': detector_stats
        }
        
        if self.session_start:
            stats['session_duration'] = (datetime.now() - self.session_start).total_seconds()
        
        return stats


# Instância global para uso no sistema Karen
karen_wake_word = None


def initialize_wake_word(agent_session=None):
    """
    Inicializa o sistema de wake word
    Chamar isto no início do programa
    """
    global karen_wake_word
    
    karen_wake_word = KarenWakeWord(agent_session=agent_session)
    return karen_wake_word.start()


def shutdown_wake_word():
    """
    Desliga o sistema de wake word
    """
    global karen_wake_word
    
    if karen_wake_word:
        karen_wake_word.stop()
        karen_wake_word = None


def get_wake_word_stats():
    """
    Obtém estatísticas do sistema de wake word
    """
    if karen_wake_word:
        return karen_wake_word.get_stats()
    return None


# Exemplo de uso standalone
if __name__ == "__main__":
    import time
    
    print("\n🚀 Teste de integração Karen Wake Word\n")
    
    # Inicializa
    if initialize_wake_word():
        try:
            # Mantém a correr
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n")
            
            # Mostra estatísticas finais
            stats = get_wake_word_stats()
            if stats:
                print(f"\n📊 Estatísticas finais:")
                print(f"   Despertares: {stats['wake_count']}")
                if stats['session_duration']:
                    print(f"   Duração: {stats['session_duration']/60:.1f} min")
            
            shutdown_wake_word()
    else:
        print("\n❌ Falha ao inicializar wake word")
        print("   Certifica-te que treinaste o modelo primeiro!")
        print("   Execute: python wake_word_trainer.py")
