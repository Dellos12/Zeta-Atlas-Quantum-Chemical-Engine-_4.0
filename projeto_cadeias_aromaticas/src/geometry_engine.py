import pandas as pd
import os
import json
import sys

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def run():
    step_name = "Passo 3"
    send_telemetry(step_name, 10, "📐 [Geometry Engine] Mapeando Curvatura de Ricci...")
    
    # 1. CARGA DA CAMADA ANTERIOR (Quantum)
    path_chem = 'data/silver/quantum/chem_data.parquet'
    if not os.path.exists(path_chem):
        send_telemetry("Erro", 0, "❌ Ruptura: Dados do Chemo Expert não localizados.")
        return
        
    df = pd.read_parquet(path_chem)

    # 2. LEI DE RICCI: Mapeamento da Curvatura (A Face 3)
    # sp2 (Plano) -> 0.15 (Baixa Curvatura)
    # sp3 (Volume) -> 0.85 (Alta Curvatura)
    # MANOBRA: Usamos a hibridização vinda do Periodic Expert para decidir
    def calc_ricci(row):
        hib = row.get('hibridizacao', 'sp2')
        return 0.15 if hib == 'sp2' else 0.85

    df['curvatura_ricci'] = df.apply(calc_ricci, axis=1)

    # 3. PRESERVAÇÃO INTEGRAL (O Segredo do Hiperplano)
    # Não filtramos colunas; mantemos molecule_id, en_media e valencia_pi
    os.makedirs('data/silver/geometry', exist_ok=True)
    
    output_path = 'data/silver/geometry/geo_data.parquet'
    df.to_parquet(output_path, index=False)
    
    send_telemetry(step_name, 100, "✅ Geometria de Ricci ancorada no Silver.", {
        "curvatura_ricci": float(df['curvatura_ricci'].iloc[0]),
        "molecule_id": df['molecule_id'].iloc[0]
    })

if __name__ == "__main__":
    run()

