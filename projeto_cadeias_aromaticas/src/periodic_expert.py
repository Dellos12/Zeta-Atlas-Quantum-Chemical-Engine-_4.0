
import pandas as pd
import os, json, sys, re

def send_telemetry(step, progress, message, data=None):
    payload = {"step": step, "progress": progress, "message": message, "data": data or {}}
    print(f"[TELEMETRY] {json.dumps(payload)}")
    sys.stdout.flush()

def parse_formula(formula):
    """Extrai átomos: C5H5N -> {'C': 5, 'H': 5, 'N': 1}"""
    matches = re.findall(r'([A-Z][a-z]*)(\d*)', formula)
    return {el: (int(num) if num else 1) for el, num in matches}

def run():
    send_telemetry("Passo 0", 10, "⚛️ [Periodic Expert] Calibrando DNA Atômico...")
    
    targets_raw = os.environ.get("ZETA_TARGETS", "{}")
    targets = json.loads(targets_raw)
    formula = targets.get("formula", "C5H5N")
    
    # LEI PERIÓDICA SAGRADA (Fallback se o Rails falhar)
    rules = targets.get("atomic_rules", {
        "C": {"mass": 12.011, "electronegativity": 2.55},
        "H": {"mass": 1.008, "electronegativity": 2.20},
        "N": {"mass": 14.007, "electronegativity": 3.04}
    })

    atom_counts = parse_formula(formula)
    massa_total, en_acumulada, total_atomos = 0, 0, 0
    is_hetero = False

    for el, count in atom_counts.items():
        if el in rules:
            massa_total += rules[el]['mass'] * count
            en_acumulada += rules[el]['electronegativity'] * count
            total_atomos += count
            if el not in ['C', 'H']: is_hetero = True

    # CÁLCULO DE PRECISÃO: Média Ponderada Real
    en_media = round(en_acumulada / total_atomos, 3) if total_atomos > 0 else 2.55
    
    # Hibridização: C5H5N tem relação 1:1 C/H no anel -> sp2
    n_c = atom_counts.get('C', 5)
    n_h = atom_counts.get('H', 5)
    hibridizacao = "sp2" if n_h <= n_c else "sp3"
    
    suffix = "HET" if is_hetero else hibridizacao.upper()
    molecule_id = f"GEN_{formula}_{suffix}"

    config = {
        'molecule_id': molecule_id,
        'formula': formula,
        'n_carbonos': n_c,
        'eletronegatividade_media': en_media,
        'hibridizacao': hibridizacao,
        'is_hetero': 1 if is_hetero else 0
    }

    # PERSISTÊNCIA EM PANDAS (Blindagem de Sincronia)
    os.makedirs('data/bronze', exist_ok=True)
    pd.DataFrame([config]).to_parquet('data/bronze/raw_atlas.parquet', index=False)
    
    send_telemetry("Passo 0", 100, f"✅ Hiperplano calibrado para {formula}.", config)

if __name__ == "__main__": run()
