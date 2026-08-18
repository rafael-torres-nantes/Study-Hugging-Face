import os
import soundfile as sf
from datasets import load_dataset

# streaming=True baixa sob demanda sem salvar o arquivo gigante no HD
ds = load_dataset("joujiboi/japanese-anime-speech-v2", split="sfw", streaming=True)

# Filtrar por duração (só baixa/processa até encontrar os áudios)
long_clips = ds.filter(lambda x: x["audio"]["array"].shape[0] / x["audio"]["sampling_rate"] >= 15)

# Pega apenas os 10 primeiros exemplos que passarem no filtro
top_10 = list(long_clips.take(10))

# Criar pasta para salvar os arquivos WAV
os.makedirs("amostras", exist_ok=True)

for i, item in enumerate(top_10):
    audio_array = item["audio"]["array"]
    sr = item["audio"]["sampling_rate"]
    
    # Monta o caminho do arquivo (ex: amostras/audio_1.wav)
    filename = os.path.join("amostras", f"audio_{i+1}.wav")
    
    # Salva o arquivo no disco
    sf.write(filename, audio_array, sr)
    print(f"Salvo: {filename}")

print(f"\nConcluído! {len(top_10)} áudios foram salvos na pasta 'amostras'.")