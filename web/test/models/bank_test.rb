require "test_helper"

class BankTest < ActiveSupport::TestCase
  test "seeds contrasts in bank order and sentences with their contrast" do
    assert_equal %w[th wv hx ii ae dv ng], Contrast.order(:position).pluck(:key)

    sentence = Sentence.find_by!(bank_id: "th-01")
    assert_equal "th", sentence.contrast.key
    assert_equal "Three thin threads.", sentence.text
    assert_equal [ "θ", "ɹ", "iː" ], sentence.words.first["tokens"]
    assert_equal [ "θ/ð", "i/ɪ" ], sentence.tags
    assert_in_delta 0.42, sentence.target_words.first["end_s"]
  end

  test "seeding again updates rows in place" do
    Contrast.find_by!(key: "th").update!(tip: "Stale tip.")

    assert_no_difference -> { Contrast.count + Sentence.count } do
      Bank.seed!(file_fixture("bank/sentences.json"))
    end
    assert_equal "Test tip for th.", Contrast.find_by!(key: "th").tip
  end

  test "sync copies the bank file and target clips into the app" do
    Dir.mktmpdir do |dir|
      root = Pathname(dir)
      source = file_fixture("bank/sentences.json").dirname

      Bank.sync!(source, root)

      assert_equal source.join("sentences.json").read, root.join("db/bank/sentences.json").read
      assert_equal source.join("audio/th-01.mp3").binread, root.join("public/targets/th-01.mp3").binread
      assert_equal %w[th-01.mp3 th-02.mp3 wv-01.mp3], root.join("public/targets").children.map { |path| path.basename.to_s }.sort
    end
  end

  test "sync fails when a sentence has no target clip" do
    Dir.mktmpdir do |dir|
      source = Pathname(dir)
      source.join("sentences.json").write({ sentences: [ { id: "th-01", audio: "audio/th-01.mp3" } ] }.to_json)

      assert_raises(Errno::ENOENT) { Bank.sync!(source, Pathname(dir).join("app")) }
    end
  end
end
