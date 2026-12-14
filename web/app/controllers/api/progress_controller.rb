class Api::ProgressController < ApplicationController
  def show
    cards = current_user.cards.eager_load(:contrast).order("contrasts.position")

    render json: {
      contrasts: cards.map { |card| card.contrast.slice(:key, :name, :example).merge(card.summary) }
    }
  end
end
