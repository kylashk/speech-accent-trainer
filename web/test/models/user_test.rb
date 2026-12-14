require "test_helper"

class UserTest < ActiveSupport::TestCase
  test "a new user gets one new card per contrast, due now" do
    freeze_time do
      user = User.create!

      assert_equal Contrast.count, user.cards.count
      assert user.cards.all? { |card| card.state_new? && card.due == Time.current }
    end
  end

  test "next card is the earliest due, ties broken by contrast position" do
    user = User.create!
    assert_equal "th", user.next_card.contrast.key

    card_for(user, "th").update!(due: 1.day.from_now)
    assert_equal "wv", user.next_card.contrast.key
  end

  test "next card skips contrasts that have no sentences" do
    user = User.create!
    user.cards.update_all(due: 1.hour.from_now)
    card_for(user, "hx").update!(due: 1.day.ago)

    assert_equal "th", user.next_card.contrast.key
  end
end
