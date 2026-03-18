class SetupQuantumVectors < ActiveRecord::Migration[7.1]
  def up
    # 1. ATIVAÇÃO DO MOTOR GEOMÉTRICO
    enable_extension "vector" unless extension_enabled?("vector")

    # 2. EXPANSÃO DO HIPERPLANO
    change_table :simulations do |t|
      # MANOBRA: Adicionamos o molecule_id como UNIQUE para o Go não dar erro
      unless column_exists?(:simulations, :molecule_id)
        t.string :molecule_id
      end
      
      t.column :embedding_zeta, :vector, limit: 2 unless column_exists?(:simulations, :embedding_zeta)
      t.column :embedding_faces, :vector, limit: 4 unless column_exists?(:simulations, :embedding_faces)
    end

    # 3. ÍNDICES DE PERFORMANCE E UNICIDADE
    # Criamos o índice UNIQUE para o molecule_id (Resolve o erro 42P10 do Go)
    remove_index :simulations, :molecule_id if index_exists?(:simulations, :molecule_id)
    add_index :simulations, :molecule_id, unique: true

    # Índice para buscas vetoriais (Cosseno)
    unless index_exists?(:simulations, :embedding_faces)
      add_index :simulations, :embedding_faces, using: :ivfflat, opclass: :vector_cosine_ops
    end
  end

  def down
    remove_column :simulations, :molecule_id if column_exists?(:simulations, :molecule_id)
    remove_column :simulations, :embedding_zeta
    remove_column :simulations, :embedding_faces
  end
end

