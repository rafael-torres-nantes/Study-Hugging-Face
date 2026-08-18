import time
import os

def run_stt_inference():
    print("--- Iniciando Inferência STT com Faster-Whisper ---")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Erro: Instale o faster-whisper primeiro (pip install faster-whisper)")
        return

    # Usamos o Whisper Base e forçamos o download para o disco F:
    MODEL_SIZE = "base"
    MODEL_CACHE_DIR = "F:\\AI-Models\\Audio"
    
    print(f"Carregando Whisper modelo '{MODEL_SIZE}' na GPU (INT8)...")
    
    # Se quiser testar o modelo grande, mude para "large-v3"
    # download_root garante que os pesos não fujam para o C:\Users\Rafael\.cache
    model = WhisperModel(MODEL_SIZE, device="cuda", compute_type="int8", download_root=MODEL_CACHE_DIR)

    # Vamos baixar um arquivo de áudio curto de teste
    TEST_AUDIO = "test_audio.ogg"
    # Link estável do Wikimedia Commons para áudio de teste (fala humana clara)
    AUDIO_URL = "https://upload.wikimedia.org/wikipedia/commons/1/1f/George_W_Bush_Columbia_FINAL.ogg" 
    
    if not os.path.exists(TEST_AUDIO):
        import urllib.request
        print(f"Baixando áudio de teste...")
        urllib.request.urlretrieve(AUDIO_URL, TEST_AUDIO)

    print("\n[Áudio carregado, transcrevendo...]")
    start = time.time()
    
    segments, info = model.transcribe(TEST_AUDIO, beam_size=5)
    
    print(f"Idioma detectado: {info.language} (probabilidade: {info.language_probability:.2f})")
    print(f"Tempo de inferência: {time.time() - start:.2f}s\n")
    
    print("[Transcrição]:")
    for segment in segments:
        print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")

if __name__ == "__main__":
    run_stt_inference()
