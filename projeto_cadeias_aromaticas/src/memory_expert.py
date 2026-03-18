
import pandas as pd
from sentence_transformers import SentenceTransformer
import os
import json
import sys

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def run():
    step_name = "Passo 7"
    send_telemetry(step_name, 10, "🧠 [Memory Expert] Indexando Memória da Matéria...")

    # 1. RECUPERAÇÃO DA IDENTIDADE (A Manobra de Sincronia)
    # Buscamos o ID no Gold Atlas para garantir que a memória 'grude' na molécula certa
    path_gold = 'data/gold/atlas_final.parquet'
    if not os.path.exists(path_gold):
        send_telemetry("Erro", 0, "❌ Ruptura: Gold Atlas não localizado para indexação.")
        return
    
    df_gold = pd.read_parquet(path_gold)
    molecule_id = df_gold['molecule_id'].iloc[0]

    # 2. MOTOR DE LINGUAGEM (Seno Semântico)
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    caminho_txt = 'data/bronze/memoria_materia.txt'
    if not os.path.exists(caminho_txt):
        send_telemetry("Erro", 0, "❌ Falta o arquivo memoria_materia.txt.")
        return

    with open(caminho_txt, 'r', encoding='utf-8') as f:
        linhas = [l.strip() for l in f.readlines() if l.strip()]
    
    # 3. GERAÇÃO DE EMBEDDINGS (O 'Seno' da Linguagem)
    embeddings = model.encode(linhas)
    
    # 4. CONSOLIDAÇÃO NO HIPERPLANO
    df_memoria = pd.DataFrame({
        'molecule_id': [molecule_id] * len(linhas), # Vínculo com a geometria
        'contexto': linhas,
        'vetor': list(embeddings)
    })
    
    # Salvamos como PKL para o Rails ler rápido via Python/Go
    os.makedirs('data/silver', exist_ok=True)
    output_path = 'data/silver/memoria_indexada.pkl'
    df_memoria.to_pickle(output_path)
    
    send_telemetry(step_name, 100, f"✅ Memória de {molecule_id} integrada ao Hiperplano.", {
        "n_sentencas": len(linhas),
        "molecule_id": molecule_id
    })

if __name__ == "__main__":
    run()
