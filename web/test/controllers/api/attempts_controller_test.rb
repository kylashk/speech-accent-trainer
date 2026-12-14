require "test_helper"

class Api::AttemptsControllerTest < ActionDispatch::IntegrationTest
  WORD = { "index" => 0, "text" => "Three", "category" => "θ/ð", "score" => -1.2, "threshold" => -3.58,
           "flagged" => true, "start_s" => 0.1, "end_s" => 0.4,
           "flags" => [ { "category" => "θ/ð", "score" => -1.2, "threshold" => -3.58 } ] }.freeze

  test "stores the recording, scores it and returns the per-word results" do
    stub_request(:post, "http://localhost:8000/score")
      .to_return(status: 200, body: { sentence_id: "th-01", duration_s: 1.5, words: [ WORD ] }.to_json)

    post api_attempts_path, params: { sentence_id: "th-01", audio: fixture_file_upload("recording.webm", "audio/webm") }

    assert_response :created
    attempt = Attempt.last
    assert attempt.audio.attached?
    assert_equal "th-01", attempt.sentence.bank_id
    body = response.parsed_body
    assert_equal attempt.id, body["id"]
    assert_equal "scored", body["outcome"]
    assert_equal [ WORD ], body["words"]
    assert_nil body["scorer_error"]
    get body["audio_url"]
    assert_response :redirect
  end

  test "still returns the attempt when the scorer fails" do
    stub_request(:post, "http://localhost:8000/score").to_return(status: 500)

    post api_attempts_path, params: { sentence_id: "th-01", audio: fixture_file_upload("recording.webm", "audio/webm") }

    assert_response :created
    body = response.parsed_body
    assert_equal "unavailable", body["outcome"]
    assert_nil body["words"]
    assert_match "500", body["scorer_error"]
    assert body["audio_url"].present?
  end

  test "tells the learner when the scorer rejects the recording" do
    stub_request(:post, "http://localhost:8000/score").to_return(status: 422, body: '{"detail": "audio too short"}')

    post api_attempts_path, params: { sentence_id: "th-01", audio: fixture_file_upload("recording.webm", "audio/webm") }

    assert_response :created
    assert_equal "rejected", response.parsed_body["outcome"]
  end

  test "records an attempt without audio for learners who cannot record" do
    post api_attempts_path, params: { sentence_id: "wv-01" }

    assert_response :created
    assert_nil response.parsed_body["audio_url"]
    assert_not_requested :post, "http://localhost:8000/score"
  end

  test "an unknown sentence is not found" do
    post api_attempts_path, params: { sentence_id: "zz-99" }

    assert_response :not_found
  end
end
