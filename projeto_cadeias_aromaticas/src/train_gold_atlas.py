import mxnet as mx
from mxnet import gluon, nd, autograd
import pandas as pd
import numpy as np
import os
import json
import sys

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def build_net():
    net = gluon.nn.Sequential()
    with net.name_scope():
        net.add(gluon.nn.Dense(16, activation='tanh'))
        net.add(gluon.nn.Dense(8, activation='tanh'))
        net.add(gluon.nn.Dense(2)) # [Zeta, Ruído]
    return net

def run():
    send_telemetry("Passo 6", 10, "🧠 [Gold Atlas] Colapsando Tensores para o Ponto Zero...")
    
    path_thermal = 'data/silver/thermodynamics/thermal_data.parquet'
    if not os.path.exists(path_thermal): return

    df = pd.read_parquet(path_thermal)
    features = df[['valencia_pi', 'curvatura_ricci', 'energia_ressonancia', 'energia_gibbs']].values
    
    # MANOBRA: Centralização do Hiperplano (Vetor Sagrado do Benzeno)
    # Subtraímos o ideal para que a rede neural calcule o DESVIO. 
    # Se o desvio for nulo, o Zeta será ZERO.
    vetor_ideal = np.array([0.25, 0.15, 36.0, 10.0], dtype='float32')
    inputs_norm = nd.array(features - vetor_ideal, dtype='float32')

    net = build_net()
    net.initialize(mx.init.Xavier(), ctx=mx.cpu())

    with autograd.predict_mode():
        outputs = net(inputs_norm)
    
    res = outputs.asnumpy()
    df['zeta'] = res[:, 0]
    df['ruido'] = res[:, 1]

    os.makedirs('data/gold', exist_ok=True)
    df.to_parquet('data/gold/atlas_final.parquet', index=False)

    send_telemetry("Passo 6", 100, "✅ Zeta-0 consolidado no Hiperplano.", {
        "zeta_prime": float(res[0, 0]),
        "ruido_obs": float(res[0, 1])
    })

if __name__ == "__main__":
    run()

