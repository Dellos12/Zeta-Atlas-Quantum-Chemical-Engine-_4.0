class AddMoleculeIdToSimulations < ActiveRecord::Migration[8.1]
  def change
    add_column :simulations, :molecule_id, :string
    add_index :simulations, :molecule_id
  end
end
