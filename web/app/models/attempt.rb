class Attempt < ApplicationRecord
  belongs_to :user
  belongs_to :sentence
  has_one :review
  has_one_attached :audio

  def score!
    return unless audio.attached?

    update!(scorer: Scorer.score(audio.blob, sentence.bank_id))
  rescue Scorer::Rejected => error
    update!(scorer_status: error.status, scorer_error: error.message)
  rescue Scorer::Error => error
    update!(scorer_error: error.message)
  end

  def outcome
    return "unrecorded" unless audio.attached?
    return "scored" if scorer

    scorer_status == 422 ? "rejected" : "unavailable"
  end
end
