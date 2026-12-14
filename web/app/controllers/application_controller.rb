class ApplicationController < ActionController::Base
  # Only allow modern browsers supporting webp images, web push, badges, import maps, CSS nesting, and CSS :has.
  allow_browser versions: :modern

  before_action :authenticate_guest

  private
    attr_reader :current_user

    def authenticate_guest
      @current_user = User.find_by(id: cookies.signed[:user_id])
      return if @current_user

      @current_user = User.create!
      cookies.signed.permanent[:user_id] = { value: @current_user.id, httponly: true }
    end
end
