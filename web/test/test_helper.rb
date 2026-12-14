ENV["RAILS_ENV"] ||= "test"
require_relative "../config/environment"
require "rails/test_help"
require "webmock/minitest"

module ActiveSupport
  class TestCase
    parallelize(workers: :number_of_processors)

    setup { Bank.seed!(file_fixture("bank/sentences.json")) }

    def card_for(user, key)
      user.cards.joins(:contrast).find_by!(contrasts: { key: })
    end
  end
end
