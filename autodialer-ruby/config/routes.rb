Rails.application.routes.draw do
  root "campaigns#index"

  get "up" => "rails/health#show", as: :rails_health_check

  resources :campaigns do
    member do
      post :start
      post :generate_script
    end
    resources :call_entries, only: [:index]
  end

  resource :ai_prompt, only: %i[new create], controller: "ai_prompts"

  namespace :webhooks do
    post :twilio_voice, to: "twilio#voice"
    post :twilio_status, to: "twilio#status"
    get :twilio_audio, to: "twilio#audio"
  end
end
