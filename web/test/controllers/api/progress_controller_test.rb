require "test_helper"

class Api::ProgressControllerTest < ActionDispatch::IntegrationTest
  test "lists the seven contrasts in order, new ones at zero strength" do
    get api_progress_path

    assert_response :success
    rows = response.parsed_body["contrasts"]
    assert_equal %w[th wv hx ii ae dv ng], rows.pluck("key")
    assert_equal "Test TH", rows.first["name"]
    assert rows.all? { |row| row["state"] == "new" && row["strength"] == 0 && row["reps"] == 0 }
  end

  test "a reviewed contrast reports strength a week out, stability, next due, reps and lapses" do
    freeze_time
    post api_attempts_path, params: { sentence_id: "th-01" }
    post api_reviews_path, params: { attempt_id: response.parsed_body["id"], rating: Fsrs::Rating::GOOD }, as: :json
    due = response.parsed_body["card"]["due"]

    travel 2.4.days
    get api_progress_path

    th = response.parsed_body["contrasts"].first
    # FSRS recall at 2.4 + 7 days with stability 2.4.
    assert_equal 72, th["strength"]
    assert_in_delta 2.4, th["stability_days"]
    assert_equal due, th["due"]
    assert_equal 1, th["reps"]
    assert_equal 0, th["lapses"]
  end
end
