require "test_helper"

class Api::ReviewsControllerTest < ActionDispatch::IntegrationTest
  test "applies the rating to the card of the attempt's contrast and returns the next due" do
    attempt_id = create_attempt("wv-01")

    post api_reviews_path, params: { attempt_id:, rating: Fsrs::Rating::GOOD }, as: :json

    assert_response :created
    card = Attempt.find(attempt_id).user.cards.joins(:contrast).find_by!(contrasts: { key: "wv" })
    assert_equal 1, card.reps
    assert_equal card.due.as_json, response.parsed_body["card"]["due"]
    assert_equal "learning", response.parsed_body["card"]["state"]
    review = card.reviews.sole
    assert_equal Fsrs::Rating::GOOD, review.rating
    assert_equal attempt_id, review.attempt_id
  end

  test "rejects a rating outside 1 to 4" do
    post api_reviews_path, params: { attempt_id: create_attempt("th-01"), rating: 0 }, as: :json

    assert_response :unprocessable_entity
  end

  test "rejects a second review of the same attempt" do
    attempt_id = create_attempt("th-01")
    post api_reviews_path, params: { attempt_id:, rating: Fsrs::Rating::GOOD }, as: :json

    post api_reviews_path, params: { attempt_id:, rating: Fsrs::Rating::EASY }, as: :json

    assert_response :unprocessable_entity
  end

  test "cannot review another user's attempt" do
    other = User.create!.attempts.create!(sentence: Sentence.find_by!(bank_id: "th-01"))

    post api_reviews_path, params: { attempt_id: other.id, rating: Fsrs::Rating::GOOD }, as: :json

    assert_response :not_found
  end

  private
    def create_attempt(bank_id)
      post api_attempts_path, params: { sentence_id: bank_id }
      response.parsed_body.fetch("id")
    end
end
