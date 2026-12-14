# Idempotent: upserts contrasts by key and sentences by bank id. Run bin/rails bank:sync first.
Bank.seed!(Rails.root.join("db/bank/sentences.json"))
