class Api::ReviewsController < ApplicationController
  def create
    attempt = current_user.attempts.find(params.require(:attempt_id))
    card = current_user.cards.find_by!(contrast_id: attempt.sentence.contrast_id)
    card.review!(attempt, params.require(:rating))

    render status: :created, json: { card: card.summary }
  end
end
