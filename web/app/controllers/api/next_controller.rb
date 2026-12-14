class Api::NextController < ApplicationController
  def show
    card = current_user.next_card
    sentence = card.next_sentence

    render json: {
      sentence: sentence.slice(:bank_id, :text, :words, :target_words).merge(target_audio_url: sentence.target_audio_url),
      contrast: card.contrast.slice(:key, :category, :name, :example, :tip),
      card: card.summary,
      tips: Contrast.all.to_h { |contrast| [ contrast.category, contrast.slice(:name, :tip) ] }
    }
  end
end
