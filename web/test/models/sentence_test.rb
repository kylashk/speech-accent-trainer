require "test_helper"

class SentenceTest < ActiveSupport::TestCase
  test "target audio is a static file named after the bank id" do
    assert_equal "/targets/th-01.mp3", Sentence.find_by!(bank_id: "th-01").target_audio_url
  end
end
