require "test_helper"

class PagesControllerTest < ActionDispatch::IntegrationTest
  test "practice and progress pages render the app shell" do
    [ root_path, progress_path ].each do |path|
      get path

      assert_response :success
      assert_select "#root"
    end
  end
end
