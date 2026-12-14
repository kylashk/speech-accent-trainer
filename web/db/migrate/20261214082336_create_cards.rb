class CreateCards < ActiveRecord::Migration[8.1]
  def change
    create_table :cards do |t|
      t.references :user, null: false, foreign_key: true, index: false
      t.references :contrast, null: false, foreign_key: true
      t.datetime :due, null: false
      t.float :stability, null: false, default: 0
      t.float :difficulty, null: false, default: 0
      t.integer :elapsed_days, null: false, default: 0
      t.integer :scheduled_days, null: false, default: 0
      t.integer :reps, null: false, default: 0
      t.integer :lapses, null: false, default: 0
      t.integer :state, null: false, default: 0
      t.datetime :last_review

      t.timestamps
    end
    add_index :cards, [ :user_id, :contrast_id ], unique: true
  end
end
