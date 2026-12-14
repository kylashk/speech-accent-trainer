class Api::AttemptsController < ApplicationController
  def create
    sentence = Sentence.find_by!(bank_id: params.require(:sentence_id))
    attempt = current_user.attempts.create!(sentence:, audio: params[:audio])
    attempt.score!

    render status: :created, json: {
      id: attempt.id,
      outcome: attempt.outcome,
      audio_url: (rails_blob_path(attempt.audio) if attempt.audio.attached?),
      words: attempt.scorer&.fetch("words"),
      scorer_error: attempt.scorer_error
    }
  end
end
