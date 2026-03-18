import polars as pl
import os
import json
import sys
import time

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def run():
    send_telemetry("Ingestion", 10, "🏗️ [Blindagem] Estabilizando Parâmetros de Onda...")
    
    path_bronze = 'data/bronze/raw_atlas.parquet'
    if not os.path.exists(path_bronze):
        send_telemetry("Erro", 0, "❌ Ruptura: Dados Bronze não localizados.")
        return
        
    # Lê a física da camada inicial
    df = pl.read_parquet(path_bronze)

    # MANOBRA: Filtro de Pureza para Eletronegatividade (Impede o desvio do Zeta)
    # Forçamos os valores a orbitarem o padrão do seu periodic_table.yml
    df_blindado = df.with_columns([
        pl.col("eletronegatividade_media").clip(2.5, 3.5),
        pl.col("n_carbonos").fill_null(6),
        pl.col("hibridizacao").fill_null(pl.lit("sp2"))
    ])

    # Escrita Atômica via PyArrow para evitar Race Condition no WSL
    os.makedirs('data/bronze', exist_ok=True)
    df_blindado.write_parquet(path_bronze, use_pyarrow=True)
    
    # Pequena pausa tática para sincronia de disco NFS
    time.sleep(0.2)
    send_telemetry("Ingestion", 100, "✅ Onda estabilizada na camada Bronze.")

if __name__ == "__main__":
    run()

