require "test_helper"

class AttemptTest < ActiveSupport::TestCase
  SCORE = { "sentence_id" => "th-01", "duration_s" => 1.5, "words" => [] }.freeze

  setup do
    @attempt = User.create!.attempts.create!(
      sentence: Sentence.find_by!(bank_id: "th-01"),
      audio: { io: file_fixture("recording.webm").open, filename: "recording.webm", content_type: "audio/webm" }
    )
  end

  test "score! posts the recording and sentence id to the scorer and stores its response" do
    scorer = stub_request(:post, "http://localhost:8000/score")
      .with { |request| request.body.include?("th-01") && request.body.include?("-test-recording") }
      .to_return(status: 200, body: SCORE.to_json, headers: { "Content-Type" => "application/json" })

    @attempt.score!

    assert_requested scorer
    assert_equal SCORE, @attempt.reload.scorer
    assert_nil @attempt.scorer_error
    assert_equal "scored", @attempt.outcome
  end

  test "score! marks audio the scorer rejects, such as a clip too short to align" do
    stub_request(:post, "http://localhost:8000/score").to_return(status: 422, body: '{"detail": "audio too short"}')

    @attempt.score!

    assert_equal 422, @attempt.reload.scorer_status
    assert_equal "rejected", @attempt.outcome
  end

  test "score! sends the scorer token when one is set" do
    ENV["SCORER_TOKEN"] = "secret"
    scorer = stub_request(:post, "http://localhost:8000/score")
      .with(headers: { "X-Scorer-Token" => "secret" })
      .to_return(status: 200, body: SCORE.to_json)

    @attempt.score!

    assert_requested scorer
  ensure
    ENV.delete("SCORER_TOKEN")
  end

  test "score! stores the error when the scorer answers with a failure" do
    stub_request(:post, "http://localhost:8000/score").to_return(status: 401, body: '{"detail": "wrong X-Scorer-Token"}')

    @attempt.score!

    assert_nil @attempt.reload.scorer
    assert_equal 401, @attempt.scorer_status
    assert_match "wrong X-Scorer-Token", @attempt.scorer_error
    assert_equal "unavailable", @attempt.outcome
  end

  test "score! stores the error when the scorer is unreachable" do
    stub_request(:post, "http://localhost:8000/score").to_timeout

    @attempt.score!

    assert_nil @attempt.reload.scorer
    assert_nil @attempt.scorer_status
    assert @attempt.scorer_error.present?
    assert_equal "unavailable", @attempt.outcome
  end

  test "score! skips the scorer when there is no recording" do
    attempt = User.create!.attempts.create!(sentence: Sentence.find_by!(bank_id: "th-01"))

    attempt.score!

    assert_not_requested :post, "http://localhost:8000/score"
    assert_nil attempt.scorer
    assert_nil attempt.scorer_error
    assert_equal "unrecorded", attempt.outcome
  end
end
