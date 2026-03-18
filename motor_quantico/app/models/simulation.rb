class Simulation < ApplicationRecord
  # 1. MOTOR ESPACIAL (pgvector)
  # Permite buscas por vizinhança de cosseno no Hiperplano de 10 anos
  has_neighbors :embedding_zeta, :embedding_faces

  after_initialize :set_defaults, if: :new_record?

  # --- CONSTANTES DA GEOMETRIA SAGRADA (LEIS DO HIPERPLANO) ---
  LEI_SP2_RICCI      = 0.25  # Limite para aromaticidade plana (Benzeno)
  LEI_SP3_RICCI      = 0.70  # Limite para saturação volumétrica (Ciclohexano)
  LIMITE_FARMACO_RES = 20.0  # Estabilidade mínima de ressonância para fármacos
  
  # ESCALA X: Margem de tolerância elástica para o Ponto Zero
  # Define se a molécula está em equilíbrio harmônico ou em tensão
  ESCALA_X = 0.05 

  def set_defaults
    self.status ||= 'pending'
    self.current_step ||= 'Aguardando Início'
    self.metadata ||= { "data" => {} }
  end

  # 2. O ORÁCULO DE DECIFRAÇÃO (A Inteligência de Negócio)
  # Traduz tensores brutos em identidades químicas e medicinais
  def interrogar_hiperplano(formula_proposta = nil)
    # MANOBRA DE RESILIÊNCIA: Busca o ID real carimbado pelo Python no metadado
    # Se o ID de entrada for genérico (ex: AUTO_GOLD), o Oráculo olha a 'alma' no JSON
    id_geometria = metadata.dig("data", "molecule_id") || molecule_id
    return "⚠️ Hiperplano sem âncora de ID capturada" if id_geometria.nil?
    return "❌ Vetor de faces incompleto para decifração" if embedding_faces.blank?

    # Captura o Zeta (Colapso de estabilidade do MXNet)
    zeta_val = embedding_zeta&.first || 9.9
    estabilidade = zeta_val.abs <= ESCALA_X ? "ESTÁVEL (Zeta-0)" : "TRANSITÓRIO (Variação)"

    # Desempacota as 4 Faces: [Valência_Pi, Ricci, Ressonância, Gibbs]
    v_pi, ricci, res, gibbs = embedding_faces
    en_media = metadata.dig("data", "eletronegatividade_media") || 2.55

    case id_geometria
    when /_SP2$/
      if ricci < LEI_SP2_RICCI && res >= 30
        "✅ ID: #{id_geometria} | POSIÇÃO: CERNE (#{estabilidade}). Anel Hexagonal Plano (Benzeno)."
      else
        "🚨 ID: #{id_geometria} | POSIÇÃO: RUPTURA. Tensão geométrica detectada no plano sp2."
      end

    when /_SP3$/
      if ricci > LEI_SP3_RICCI
        "✅ ID: #{id_geometria} | POSIÇÃO: EXPANSÃO (#{estabilidade}). Geometria Tetraédrica Saturada."
      else
        "🚨 ID: #{id_geometria} | POSIÇÃO: ANOMALIA. Hibridização sp3 não gerou volume."
      end

    when /_HET$/
      # LÓGICA INDUSTRIAL PARA FÁRMACOS (Heterociclos)
      if ricci < LEI_SP2_RICCI && res >= LIMITE_FARMACO_RES
        "✅ ID: #{id_geometria} | POSIÇÃO: HETEROCICLO (#{estabilidade}). Fármaco detectado (EN: #{en_media.round(3)})."
      else
        "🚨 ID: #{id_geometria} | POSIÇÃO: INSTABILIDADE. Assimetria de campo rompeu a fase aromática."
      end

    else
      "⚪ ID: #{id_geometria} | POSIÇÃO: DESCONHECIDA. Molécula fora do mapeamento padrão."
    end
  end

  # 3. ALERTA DE BIODISPONIBILIDADE (Lipinski Modificado)
  # Traduz o LogP (6ª Face) em viabilidade de absorção
  def alerta_biodisponibilidade
    log_p = metadata.dig("data", "log_p")
    return "⚪ Sem dados de LogP (Afinidade Hídrica)." if log_p.nil?

    # Regra de Ouro: Entre 0 e 3 é ideal para fármacos orais
    if log_p.to_f.between?(0.0, 3.0)
      "🟢 Ótima solubilidade para absorção oral (LogP: #{log_p})."
    else
      "🔴 Crítico: Baixa solubilidade ou lipofilicidade elevada (LogP: #{log_p})."
    end
  end
end

