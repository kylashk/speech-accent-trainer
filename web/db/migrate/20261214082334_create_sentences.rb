class CreateSentences < ActiveRecord::Migration[8.1]
  def change
    create_table :sentences do |t|
      t.string :bank_id, null: false, index: { unique: true }
      t.references :contrast, null: false, foreign_key: true
      t.string :text, null: false
      t.jsonb :words, null: false
      t.string :tags, array: true, null: false, default: []
      t.jsonb :target_words, null: false

      t.timestamps
    end
  end
end
