require "test_helper"

class PagesControllerTest < ActionDispatch::IntegrationTest
  test "practice and progress pages render the app shell" do
    [ root_path, progress_path ].each do |path|
      get path

      assert_response :success
      assert_select "#root"
    end
  end

  test "Safari on iOS 16 gets the app" do
    get root_path, headers: { "User-Agent" => "Mozilla/5.0 (iPhone; CPU iPhone OS 16_7_10 like Mac OS X) " \
      "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1" }

    assert_response :success
  end

  test "Safari 13 gets the unsupported-browser page" do
    get root_path, headers: { "User-Agent" => "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_6) " \
      "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.1.2 Safari/605.1.15" }

    assert_response :not_acceptable
  end
end
