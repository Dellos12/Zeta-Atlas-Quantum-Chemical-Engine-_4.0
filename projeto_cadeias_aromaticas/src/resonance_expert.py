
import pandas as pd
import os
import json
import sys

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def run():
    step_name = "Passo 4"
    send_telemetry(step_name, 10, "🌐 [Resonance Expert] Parametrizando Campo de Ressonância...")
    
    # 1. CARGA DA CAMADA GEOMÉTRICA (Passo 3)
    # Recuperamos: molecule_id, en_media, valencia_pi, curvatura_ricci
    path_geo = 'data/silver/geometry/geo_data.parquet'
    if not os.path.exists(path_geo):
        send_telemetry("Erro", 0, "❌ Ruptura: Dados de Geometria não localizados.")
        return
        
    df = pd.read_parquet(path_geo)

    # 2. LEI DE FASE: Cálculo da Energia de Ressonância (A Face 4)
    # Regra de Ouro: 6.0 kcal/mol por elétron Pi se hibridização for sp2.
    # Benzeno (6 elétrons) -> 36.0 kcal/mol | Piridina (6 elétrons + N) -> ~26-30 kcal/mol
    def calc_ressonancia(row):
        hib = row.get('hibridizacao', 'sp2')
        v_pi = row.get('valencia_pi', 0.0)
        
        # Se for sp3 (Saturado), a ressonância é ZERO (Não há fase)
        if hib == 'sp3':
            return 0.0
        
        # Se for Heterociclo (Nitrogênio/Oxigênio), há uma leve perda de simetria
        is_hetero = row.get('is_hetero', 0)
        perda_fase = 0.85 if is_hetero == 1 else 1.0
        
        return round(v_pi * 6.0 * perda_fase, 2)

    df['energia_ressonancia'] = df.apply(calc_ressonancia, axis=1)

    # 3. PRESERVAÇÃO DO TODO (A Blindagem contra o Zeta 1.15)
    # Mantemos todas as colunas anteriores para o Thermal Expert e MXNet
    os.makedirs('data/silver/quantum', exist_ok=True)
    
    output_path = 'data/silver/quantum/resonance_data.parquet'
    df.to_parquet(output_path, index=False)
    
    send_telemetry(step_name, 100, "✅ Campo de Ressonância estabilizado no Quantum Silver.", {
        "energia_ressonancia": float(df['energia_ressonancia'].iloc[0]),
        "molecule_id": df['molecule_id'].iloc[0]
    })

if __name__ == "__main__":
    run()
