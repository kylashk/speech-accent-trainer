class Card < ApplicationRecord
  SCHEDULER = Fsrs::Scheduler.new
  FSRS_FIELDS = %w[due stability difficulty elapsed_days scheduled_days reps lapses state last_review].freeze

  belongs_to :user
  belongs_to :contrast
  has_many :reviews

  enum :state, {
    new: Fsrs::State::NEW,
    learning: Fsrs::State::LEARNING,
    review: Fsrs::State::REVIEW,
    relearning: Fsrs::State::RELEARNING
  }, prefix: true

  def next_sentence
    last_attempted = user.attempts.group(:sentence_id).maximum(:created_at)
    contrast.sentences.order(:bank_id).min_by { |sentence| last_attempted.fetch(sentence.id, Time.at(0)) }
  end

  def review!(attempt, rating)
    review = Review.new(card: self, attempt:, rating:, reviewed_at: Time.current, card_before: slice(FSRS_FIELDS))
    review.validate!
    # The gem counts days by subtracting timestamps, which only gives days for DateTime.
    scheduled = SCHEDULER.repeat(to_fsrs, review.reviewed_at.utc.to_datetime).fetch(review.rating).card

    transaction do
      update!(scheduled.to_h)
      review.update!(card_after: slice(FSRS_FIELDS))
    end
    review
  end

  def to_fsrs
    Fsrs::Card.from_h(
      due: due.to_datetime, stability:, difficulty:, elapsed_days:, scheduled_days:, reps:, lapses:,
      state: Card.states.fetch(state), last_review: last_review&.to_datetime
    )
  end

  def summary
    { state:, due:, strength:, stability_days: stability.round(1), reps:, lapses: }
  end

  private
    # Chance of recall a week from now. Right after a review, recall now is always 100%.
    def strength
      return 0 if state_new?

      days_since_review = Time.current.to_datetime - last_review.to_datetime
      (SCHEDULER.forgetting_curve(days_since_review + 7, stability) * 100).round
    end
end
