module Bank
  def self.seed!(path)
    bank = JSON.parse(File.read(path))

    contrasts = bank.fetch("contrasts").each_with_index.map do |contrast, position|
      contrast.slice("key", "category", "name", "example", "tip").merge("position" => position)
    end
    Contrast.upsert_all(contrasts, unique_by: :key)

    contrast_ids = Contrast.pluck(:key, :id).to_h
    sentences = bank.fetch("sentences").map do |sentence|
      {
        bank_id: sentence.fetch("id"),
        contrast_id: contrast_ids.fetch(sentence.fetch("contrast")),
        text: sentence.fetch("text"),
        words: sentence.fetch("words"),
        tags: sentence.fetch("tags"),
        target_words: sentence.fetch("target_words")
      }
    end
    Sentence.upsert_all(sentences, unique_by: :bank_id)
  end

  def self.sync!(source, root)
    targets = root.join("public/targets").tap(&:mkpath)
    JSON.parse(source.join("sentences.json").read).fetch("sentences").each do |sentence|
      FileUtils.cp(source.join(sentence.fetch("audio")), targets.join("#{sentence.fetch("id")}.mp3"))
    end
    root.join("db/bank").mkpath
    FileUtils.cp(source.join("sentences.json"), root.join("db/bank"))
  end
end
