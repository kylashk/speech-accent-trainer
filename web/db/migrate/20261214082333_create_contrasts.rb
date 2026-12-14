class CreateContrasts < ActiveRecord::Migration[8.1]
  def change
    create_table :contrasts do |t|
      t.string :key, null: false, index: { unique: true }
      t.string :category, null: false
      t.string :name, null: false
      t.string :example, null: false
      t.string :tip, null: false
      t.integer :position, null: false

      t.timestamps
    end
  end
end
