import pandas as pd
import os
import json
import sys

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def run():
    step_name = "Passo 5"
    send_telemetry(step_name, 10, "🌡️ [Thermal Expert] Calculando Estabilidade de Gibbs...")
    
    # 1. CARGA DA CAMADA DE RESSONÂNCIA (Quantum Silver)
    # Recuperamos: molecule_id, en_media, valencia_pi, ricci, ressonancia
    path_res = 'data/silver/quantum/resonance_data.parquet'
    if not os.path.exists(path_res):
        send_telemetry("Erro", 0, "❌ Ruptura: Dados de Ressonância não localizados.")
        return
        
    df = pd.read_parquet(path_res)

    # 2. LEI TÉRMICA DINÂMICA (A Face 5)
    # Base 10.0 + (Aumento por Carbono) + Penalidade por Tensão sp3
    def calc_gibbs(row):
        n_c = row.get('n_carbonos', 6)
        hib = row.get('hibridizacao', 'sp2')
        
        # O Ponto Zero do Benzeno é 10.0 kcal/mol
        base_g = 10.0 + (n_c - 6) * 1.3
        # Moléculas saturadas (sp3) têm maior tensão térmica
        penalidade = 5.0 if hib == 'sp3' else 0.0
        
        return round(base_g + penalidade, 2)

    df['energia_gibbs'] = df.apply(calc_gibbs, axis=1)

    # 3. CONSOLIDAÇÃO TERMÔNICA (Blindagem Final antes do LogP)
    os.makedirs('data/silver/thermodynamics', exist_ok=True)
    
    # MANOBRA: Salvamos o "Cubo Inteiro" para o Solubility Expert (Passo 5.5)
    output_path = 'data/silver/thermodynamics/thermal_data.parquet'
    df.to_parquet(output_path, index=False)
    
    send_telemetry(step_name, 100, "✅ Estabilidade de Gibbs ancorada no Silver.", {
        "energia_gibbs": float(df['energia_gibbs'].iloc[0]),
        "molecule_id": df['molecule_id'].iloc[0]
    })

if __name__ == "__main__":
    run()

