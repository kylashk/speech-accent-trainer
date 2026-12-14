class CreateReviews < ActiveRecord::Migration[8.1]
  def change
    create_table :reviews do |t|
      t.references :card, null: false, foreign_key: true
      t.references :attempt, null: false, foreign_key: true, index: { unique: true }
      t.integer :rating, null: false
      t.datetime :reviewed_at, null: false
      t.jsonb :card_before, null: false
      t.jsonb :card_after, null: false

      t.timestamps
    end
    add_check_constraint :reviews, "rating BETWEEN 1 AND 4", name: "rating_range"
  end
end
