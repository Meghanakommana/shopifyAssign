class ApplicationController < ActionController::API
  before_action :set_default_response_format
  before_action :authenticate_user!, except: [:health]
  
  rescue_from StandardError, with: :handle_error
  
  private
  
  def set_default_response_format
    request.format = :json
  end
  
  def authenticate_user!
    # Extract JWT token from Authorization header
    token = request.headers['Authorization']&.sub(/^Bearer /, '')
    
    if token.blank?
      render json: { error: 'Authentication required' }, status: :unauthorized
      return
    end
    
    begin
      decoded = JWT.decode(token, ENV['JWT_SECRET'])[0]
      @current_user = User.find(decoded['user_id'])
    rescue JWT::DecodeError, ActiveRecord::RecordNotFound
      render json: { error: 'Invalid authentication token' }, status: :unauthorized
    end
  end
  
  def current_user
    @current_user
  end
  
  def handle_error(exception)
    Rails.logger.error "Error: #{exception.message}"
    Rails.logger.error exception.backtrace.join("\n")
    
    render json: {
      error: 'Internal server error',
      message: exception.message
    }, status: :internal_server_error
  end
end
