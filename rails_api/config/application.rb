require_relative "boot"

require "rails"
# Pick the frameworks you want:
require "active_model/railtie"
require "active_job/railtie"
require "active_record/railtie"
require "active_storage/engine"
require "action_controller/railtie"
require "action_mailer/railtie"
require "action_view/railtie"
require "action_cable/engine"
require "rails/test_unit/railtie"

# Require the gems listed in Gemfile, including any gems
# you've limited to :test, :development, or :production.
Bundler.require(*Rails.groups)

module RailsApi
  class Application < Rails::Application
    # Initialize configuration defaults for originally generated Rails version.
    config.load_defaults 7.1

    # Configuration for the application, engines, and railties goes here.
    #
    # These settings can be overridden in specific environments using the files
    # in config/environments, which are processed later.
    #
    # config.time_zone = "Central Time (US & Canada)"
    # config.eager_load_paths << Rails.root.join("extras")

    # Only loads a smaller set of middleware suitable for API only apps.
    # Middleware order is important, so add in the order in which you want them
    # to be used.
    config.api_only = true
    
    config.middleware.use ActionDispatch::Session::CookieStore
    
    # CORS configuration
    config.middleware.insert_before 0, Rack::Cors do
      allow do
        origins '*'
        resource '*',
          headers: :any,
          methods: [:get, :post, :put, :delete, :options, :head]
      end
    end

    # JSON configuration
    config.active_support.deprecation = :stderr
    config.active_record.default_timezone = :utc
    config.time_zone = 'UTC'

    # Logging configuration
    config.log_level = ENV.fetch("LOG_LEVEL") { :info }
    config.lograge.enabled = true
    config.lograge.formatter = Lograge::Formatters::Json.new
  end
end
