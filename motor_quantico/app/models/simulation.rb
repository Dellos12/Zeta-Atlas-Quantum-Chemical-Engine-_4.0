class Simulation < ApplicationRecord
  # 1. MOTOR ESPACIAL (pgvector)
  has_neighbors :embedding_zeta, :embedding_faces

  after_initialize :set_defaults, if: :new_record?

  # LEIS DO HIPERPLANO
  LEI_SP2_RICCI = 0.25
  LEI_SP3_RICCI = 0.70
  LIMITE_FARMACO_RES = 20.0
  ESCALA_X = 0.05 

  # MANOBRA DE BIG DATA: Ranking de Estabilidade
  # Busca os vizinhos mais próximos do Ponto Zero absoluto [0,0]
  def self.top_estaveis(limite = 5)
    # <-> é o operador de distância euclidiana do pgvector
    nearest_neighbors(:embedding_zeta, [0, 0], distance: "euclidean").limit(limite)
  end

  def set_defaults
    self.status ||= 'pending'
    self.metadata ||= { "data" => {} }
  end

  def interrogar_hiperplano(formula_proposta = nil)
    id_geometria = metadata.dig("data", "molecule_id") || molecule_id
    zeta_val = embedding_zeta&.first || 9.9
    estabilidade = zeta_val.abs <= ESCALA_X ? "ESTÁVEL (Zeta-0)" : "TRANSITÓRIO (Variação)"
    v_pi, ricci, res, gibbs = embedding_faces || [0,0,0,0]
    en_media = metadata.dig("data", "eletronegatividade_media") || 2.55

    case id_geometria
    when /_SP2$/
      ricci < LEI_SP2_RICCI && res >= 30 ? "✅ ID: #{id_geometria} | POSIÇÃO: CERNE (#{estabilidade})" : "🚨 RUPTURA sp2"
    when /_HET$/
      ricci < LEI_SP2_RICCI && res >= LIMITE_FARMACO_RES ? "✅ ID: #{id_geometria} | POSIÇÃO: HETEROCICLO (#{estabilidade})" : "🚨 INSTABILIDADE"
    else
      "⚪ ID: #{id_geometria} | POSIÇÃO: DESCONHECIDA"
    end
  end

  def alerta_biodisponibilidade
    log_p = metadata.dig("data", "log_p")
    return "⚪ Sem LogP" if log_p.nil?
    log_p.to_f.between?(0.0, 3.0) ? "🟢 Solúvel" : "🔴 Lipofílico"
  end
end

