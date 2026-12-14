class Review < ApplicationRecord
  belongs_to :card
  belongs_to :attempt

  validates :rating, inclusion: { in: Fsrs::Rating::AGAIN..Fsrs::Rating::EASY }
  validates :attempt_id, uniqueness: true
end
