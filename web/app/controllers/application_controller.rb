class ApplicationController < ActionController::Base
  # Same floor as build.target in vite.config.ts. Chromium Edge reports as Chrome; edge here is EdgeHTML.
  allow_browser versions: { safari: 16, chrome: 107, firefox: 104, opera: 93, edge: 107, ie: false }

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
