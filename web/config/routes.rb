Rails.application.routes.draw do
  get "up" => "rails/health#show", as: :rails_health_check

  root "pages#show"
  get "progress", to: "pages#show"

  namespace :api do
    get "next", to: "next#show"
    resources :attempts, only: :create
    resources :reviews, only: :create
    get "progress", to: "progress#show"
  end
end
