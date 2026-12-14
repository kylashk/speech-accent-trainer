class User < ApplicationRecord
  has_many :cards
  has_many :attempts

  after_create :create_cards

  def next_card
    cards.joins(:contrast)
      .where(contrast_id: Sentence.select(:contrast_id))
      .order(:due, "contrasts.position")
      .first!
  end

  private
    def create_cards
      now = Time.current
      Contrast.find_each { |contrast| cards.create!(contrast:, due: now) }
    end
end
