class CreateAttempts < ActiveRecord::Migration[8.1]
  def change
    create_table :attempts do |t|
      t.references :user, null: false, foreign_key: true
      t.references :sentence, null: false, foreign_key: true
      t.jsonb :scorer
      t.integer :scorer_status
      t.string :scorer_error

      t.timestamps
    end
  end
end
