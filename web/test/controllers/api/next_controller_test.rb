require "test_helper"

class Api::NextControllerTest < ActionDispatch::IntegrationTest
  test "creates a guest on the first request and returns the most due contrast with a sentence" do
    assert_difference -> { User.count } do
      get api_next_path
    end

    assert_response :success
    assert cookies[:user_id].present?
    body = response.parsed_body
    assert_equal({ "key" => "th", "category" => "θ/ð", "name" => "Test TH", "example" => "think / this",
                   "tip" => "Test tip for th." }, body["contrast"])
    assert_equal "th-01", body["sentence"]["bank_id"]
    assert_equal "Three thin threads.", body["sentence"]["text"]
    assert_equal "/targets/th-01.mp3", body["sentence"]["target_audio_url"]
    assert_equal 3, body["sentence"]["words"].size
    assert_equal 3, body["sentence"]["target_words"].size
    assert_equal "new", body["card"]["state"]
    assert_equal 7, body["tips"].size
    assert_equal({ "name" => "Test WV", "tip" => "Test tip for wv." }, body["tips"]["w/v"])
  end

  test "the guest cookie identifies the same user on later requests" do
    get api_next_path

    assert_no_difference -> { User.count } do
      get api_next_path
    end
  end
end
