import pandas as pd
import os
import json
import sys

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def run():
    step_name = "Passo 2"
    send_telemetry(step_name, 10, "🧪 [Chemo Expert] Extraindo Valência Pi via Pandas...")
    
    # 1. CARGA DO GENOMA (Bronze)
    path_bronze = 'data/bronze/raw_atlas.parquet'
    if not os.path.exists(path_bronze):
        send_telemetry("Erro", 0, "❌ Ruptura: Genoma Bronze não localizado.")
        return
        
    # MANOBRA: O Pandas carrega o "Tijolo Sagrado" (ID, EN, Hibridização)
    df = pd.read_parquet(path_bronze)

    # 2. CÁLCULO DA VALÊNCIA PI (A Face 2 do Hiperplano)
    # Regra: sp2 (Aromático) gera 1 elétron Pi por Carbono. sp3 gera 0.
    def calc_valencia_pi(row):
        hibridizacao = row.get('hibridizacao', 'sp2')
        n_c = row.get('n_carbonos', 6)
        return float(n_c) if hibridizacao == 'sp2' else 0.0

    df['valencia_pi'] = df.apply(calc_valencia_pi, axis=1)

    # 3. PRESERVAÇÃO DE PARÂMETROS (A Blindagem contra o Zeta 1.15)
    # Garantimos que a eletronegatividade_media e o molecule_id sigam para o Silver
    os.makedirs('data/silver/quantum', exist_ok=True)
    
    # SALVAMENTO: Iniciamos a construção da Camada Silver
    output_path = 'data/silver/quantum/chem_data.parquet'
    df.to_parquet(output_path, index=False)
    
    send_telemetry(step_name, 100, "✅ Valência Pi consolidada na camada Silver.", {
        "valencia_pi": float(df['valencia_pi'].iloc[0]),
        "molecule_id": df['molecule_id'].iloc[0]
    })

if __name__ == "__main__":
    run()

