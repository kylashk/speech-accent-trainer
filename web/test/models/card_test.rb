require "test_helper"

class CardTest < ActiveSupport::TestCase
  setup do
    @user = User.create!
    @card = card_for(@user, "th")
  end

  test "a user has one card per contrast" do
    assert_raises(ActiveRecord::RecordNotUnique) do
      @user.cards.create!(contrast: @card.contrast, due: Time.current)
    end
  end

  test "next sentence prefers the one attempted least recently" do
    assert_equal "th-01", @card.next_sentence.bank_id

    @user.attempts.create!(sentence: Sentence.find_by!(bank_id: "th-01"))
    assert_equal "th-02", @card.next_sentence.bank_id

    travel 1.minute
    @user.attempts.create!(sentence: Sentence.find_by!(bank_id: "th-02"))
    assert_equal "th-01", @card.next_sentence.bank_id
  end

  test "next sentence ignores other users' attempts" do
    User.create!.attempts.create!(sentence: Sentence.find_by!(bank_id: "th-01"))

    assert_equal "th-01", @card.next_sentence.bank_id
  end

  test "Good on a new card schedules what the fsrs gem schedules" do
    freeze_time do
      expected = Fsrs::Scheduler.new.repeat(Fsrs::Card.new, Time.current.utc.to_datetime)[Fsrs::Rating::GOOD].card

      @card.review!(attempt, Fsrs::Rating::GOOD)

      @card.reload
      assert_equal expected.due, @card.due.to_datetime
      assert_equal 10.minutes.from_now, @card.due
      assert_in_delta expected.stability, @card.stability
      assert_in_delta expected.difficulty, @card.difficulty
      assert_equal "learning", @card.state
      assert_equal 1, @card.reps
    end
  end

  test "card state round-trips through the database between reviews" do
    scheduler = Fsrs::Scheduler.new
    in_memory = Fsrs::Card.new

    [ Fsrs::Rating::GOOD, Fsrs::Rating::GOOD, Fsrs::Rating::AGAIN, Fsrs::Rating::EASY ].each do |rating|
      travel 3.days
      in_memory = scheduler.repeat(in_memory, Time.current.utc.to_datetime)[rating].card

      @card.review!(attempt, rating)

      assert_equal in_memory.to_h, @card.reload.to_fsrs.to_h
    end
  end

  test "a review records the card state before and after" do
    review = @card.review!(attempt, Fsrs::Rating::HARD)

    assert_equal Fsrs::Rating::HARD, review.rating
    assert_equal "new", review.card_before["state"]
    assert_equal 0, review.card_before["reps"]
    assert_equal "learning", review.card_after["state"]
    assert_equal 1, review.card_after["reps"]
  end

  test "a rating outside 1 to 4 is rejected and leaves the card alone" do
    assert_raises(ActiveRecord::RecordInvalid) { @card.review!(attempt, 5) }

    assert_equal 0, @card.reload.reps
  end

  test "an attempt can be reviewed only once" do
    graded = attempt
    @card.review!(graded, Fsrs::Rating::GOOD)

    assert_raises(ActiveRecord::RecordInvalid) { @card.review!(graded, Fsrs::Rating::GOOD) }
    assert_equal 1, @card.reload.reps
  end

  test "strength is zero for a new card" do
    assert_equal 0, @card.summary[:strength]
  end

  test "strength is the chance of recall a week from now" do
    freeze_time do
      @card.update!(state: :review, stability: 10, last_review: 3.days.ago)

      assert_equal 90, @card.summary[:strength]
    end
  end

  test "after one review of a new card, strength rises with the rating and Again stays well below 100" do
    strengths = (Fsrs::Rating::AGAIN..Fsrs::Rating::EASY).map do |rating|
      card = card_for(User.create!, "th")
      card.review!(card.user.attempts.create!(sentence: card.next_sentence), rating)
      card.summary[:strength]
    end

    assert_equal strengths.sort.uniq, strengths
    assert_operator strengths.first, :<, 50
  end

  private
    def attempt
      @user.attempts.create!(sentence: @card.next_sentence)
    end
end
