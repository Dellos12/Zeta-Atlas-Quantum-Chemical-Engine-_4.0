import grpc
from concurrent import futures
import time, subprocess, json, redis, os, sys, psycopg2
import pandas as pd

# Importa os stubs gerados pelo protoc
import telemetria_pb2
import telemetria_pb2_grpc

# Configuração de Infraestrutura
r = redis.Redis(host='localhost', port=6379, db=0)
DB_CONFIG = {
    "host": "localhost",
    "database": "motor_quantico_development",
    "user": "postgres",
    "password": "senha_quanti_ca"
}

def update_postgress_hiperplano(request_id, geo_id, zeta, faces, log_p, en):
    """Injeta os tensores e o CARIMBO GEOMÉTRICO no PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # MANOBRA: O 'request_id' localiza o registro, 
        # mas o 'geo_id' (com sufixo) é gravado no metadata para o Oráculo Rails.
        query = """
            UPDATE simulations SET 
            status = 'completed',
            current_step = 'Passo 7 - Sincronia Total',
            embedding_zeta = %s,
            embedding_faces = %s,
            metadata = %s,
            updated_at = NOW()
            WHERE molecule_id = %s
        """
        
        metadata = json.dumps({
            "data": {
                "molecule_id": geo_id, # O CARIMBO QUE O RAILS PRECISA (_HET, _SP2)
                "log_p": log_p,
                "eletronegatividade_media": en
            }
        })
        
        zeta_str = f"[{','.join(map(str, zeta))}]"
        faces_str = f"[{','.join(map(str, faces))}]"
        
        cur.execute(query, (zeta_str, faces_str, metadata, request_id))
        conn.commit()
        cur.close()
        conn.close()
        print(f"✅ [POSTGRES] Hiperplano cravado: {geo_id} vinculado a {request_id}")
    except Exception as e:
        print(f"❌ [ERRO POSTGRES] Falha na escrita: {e}")

class QuantumService(telemetria_pb2_grpc.QuantumServiceServicer):
    def EnviarSimulacao(self, request, context):
        request_id = request.molecule_id
        print(f"🚀 [PYTHON] Recebido: {request_id}")

        # 1. PREPARAÇÃO DO AMBIENTE
        os.environ["ZETA_TARGETS"] = json.dumps({
            "formula": request.smiles,
            "molecule_id": request_id,
            "atomic_rules": {"C": {"mass": 12.011, "electronegativity": 2.55}, "H": {"mass": 1.008, "electronegativity": 2.20}, "N": {"mass": 14.007, "electronegativity": 3.04}}
        })

        try:
            # 2. EXECUÇÃO DO PIPELINE (Passos 0-7)
            subprocess.run(["bash", "run_system.sh"], check=True)
            
            # 3. EXTRAÇÃO DE RESULTADOS (Lendo do Gold Atlas Final)
            df_gold = pd.read_parquet('data/gold/atlas_final.parquet')
            row = df_gold.iloc[0]
            
            # CAPTURA DO ID GEOMÉTRICO (Aquele com o sufixo _HET ou _SP2)
            geo_id = row['molecule_id'] 
            
            zeta = [float(row['zeta']), float(row['ruido'])]
            faces = [float(row['valencia_pi']), float(row['curvatura_ricci']), float(row['energia_ressonancia']), float(row['energia_gibbs'])]
            log_p = float(row.get('log_p', 2.1))
            en = float(row.get('eletronegatividade_media', 2.55))

            # 4. ATUALIZAÇÃO NO POSTGRES (Envia o ID da requisição e o ID do hiperplano)
            update_postgress_hiperplano(request_id, geo_id, zeta, faces, log_p, en)

            # 5. O GRITO NO REDIS (Libera o bloqueio do Go)
            notificacao = {"event": "MOLECULE_COMPLETED", "molecule_id": request_id}
            r.publish('hiperplano_sync', json.dumps(notificacao))
            print(f"📡 [REDIS] Sinal enviado para: {request_id}")

            return telemetria_pb2.SimulacaoStatus(job_id=request_id, status="Consolidado")

        except Exception as e:
            print(f"❌ [ERRO PIPELINE] {e}")
            return telemetria_pb2.SimulacaoStatus(job_id=request_id, status=f"Erro: {str(e)}")

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    telemetria_pb2_grpc.add_QuantumServiceServicer_to_server(QuantumService(), server)
    server.add_insecure_port('[::]:50051')
    print("🧪 [PYTHON] Célula IA (Zeta-Atlas) operando na porta 50051...")
    server.start()
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == '__main__':
    serve()

