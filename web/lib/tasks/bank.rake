namespace :bank do
  desc "Copy ../bank/sentences.json to db/bank/ and its target clips to public/targets/"
  task sync: :environment do
    Bank.sync!(Rails.root.join("../bank"), Rails.root)
  end
end
