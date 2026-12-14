# This file is auto-generated from the current state of the database. Instead
# of editing this file, please use the migrations feature of Active Record to
# incrementally modify your database, and then regenerate this schema definition.
#
# This file is the source Rails uses to define your schema when running `bin/rails
# db:schema:load`. When creating a new database, `bin/rails db:schema:load` tends to
# be faster and is potentially less error prone than running all of your
# migrations from scratch. Old migrations may fail to apply correctly if those
# migrations use external dependencies or application code.
#
# It's strongly recommended that you check this file into your version control system.

ActiveRecord::Schema[8.1].define(version: 2026_12_14_082338) do
  # These are extensions that must be enabled in order to support this database
  enable_extension "pg_catalog.plpgsql"

  create_table "active_storage_attachments", force: :cascade do |t|
    t.string "name", null: false
    t.string "record_type", null: false
    t.bigint "record_id", null: false
    t.bigint "blob_id", null: false
    t.datetime "created_at", null: false
    t.index ["blob_id"], name: "index_active_storage_attachments_on_blob_id"
    t.index ["record_type", "record_id", "name", "blob_id"], name: "index_active_storage_attachments_uniqueness", unique: true
  end

  create_table "active_storage_blobs", force: :cascade do |t|
    t.string "key", null: false
    t.string "filename", null: false
    t.string "content_type"
    t.text "metadata"
    t.string "service_name", null: false
    t.bigint "byte_size", null: false
    t.string "checksum"
    t.datetime "created_at", null: false
    t.index ["key"], name: "index_active_storage_blobs_on_key", unique: true
  end

  create_table "active_storage_variant_records", force: :cascade do |t|
    t.bigint "blob_id", null: false
    t.string "variation_digest", null: false
    t.index ["blob_id", "variation_digest"], name: "index_active_storage_variant_records_uniqueness", unique: true
  end

  create_table "attempts", force: :cascade do |t|
    t.bigint "user_id", null: false
    t.bigint "sentence_id", null: false
    t.jsonb "scorer"
    t.integer "scorer_status"
    t.string "scorer_error"
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["sentence_id"], name: "index_attempts_on_sentence_id"
    t.index ["user_id"], name: "index_attempts_on_user_id"
  end

  create_table "cards", force: :cascade do |t|
    t.bigint "user_id", null: false
    t.bigint "contrast_id", null: false
    t.datetime "due", null: false
    t.float "stability", default: 0.0, null: false
    t.float "difficulty", default: 0.0, null: false
    t.integer "elapsed_days", default: 0, null: false
    t.integer "scheduled_days", default: 0, null: false
    t.integer "reps", default: 0, null: false
    t.integer "lapses", default: 0, null: false
    t.integer "state", default: 0, null: false
    t.datetime "last_review"
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["contrast_id"], name: "index_cards_on_contrast_id"
    t.index ["user_id", "contrast_id"], name: "index_cards_on_user_id_and_contrast_id", unique: true
  end

  create_table "contrasts", force: :cascade do |t|
    t.string "key", null: false
    t.string "category", null: false
    t.string "name", null: false
    t.string "example", null: false
    t.string "tip", null: false
    t.integer "position", null: false
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["key"], name: "index_contrasts_on_key", unique: true
  end

  create_table "reviews", force: :cascade do |t|
    t.bigint "card_id", null: false
    t.bigint "attempt_id", null: false
    t.integer "rating", null: false
    t.datetime "reviewed_at", null: false
    t.jsonb "card_before", null: false
    t.jsonb "card_after", null: false
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["attempt_id"], name: "index_reviews_on_attempt_id", unique: true
    t.index ["card_id"], name: "index_reviews_on_card_id"
    t.check_constraint "rating >= 1 AND rating <= 4", name: "rating_range"
  end

  create_table "sentences", force: :cascade do |t|
    t.string "bank_id", null: false
    t.bigint "contrast_id", null: false
    t.string "text", null: false
    t.jsonb "words", null: false
    t.string "tags", default: [], null: false, array: true
    t.jsonb "target_words", null: false
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["bank_id"], name: "index_sentences_on_bank_id", unique: true
    t.index ["contrast_id"], name: "index_sentences_on_contrast_id"
  end

  create_table "users", force: :cascade do |t|
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
  end

  add_foreign_key "active_storage_attachments", "active_storage_blobs", column: "blob_id"
  add_foreign_key "active_storage_variant_records", "active_storage_blobs", column: "blob_id"
  add_foreign_key "attempts", "sentences"
  add_foreign_key "attempts", "users"
  add_foreign_key "cards", "contrasts"
  add_foreign_key "cards", "users"
  add_foreign_key "reviews", "attempts"
  add_foreign_key "reviews", "cards"
  add_foreign_key "sentences", "contrasts"
end
