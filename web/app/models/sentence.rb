class Sentence < ApplicationRecord
  belongs_to :contrast

  def target_audio_url
    "/targets/#{bank_id}.mp3"
  end
end
