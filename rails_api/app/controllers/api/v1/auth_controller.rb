module Api
  module V1
    class AuthController < ApplicationController
      skip_before_action :authenticate_user!, only: [:shopify, :callback]
      
      def shopify
        # Get the shopify store domain from params
        shop_domain = params[:shop]
        
        if shop_domain.blank?
          render json: { error: 'Shop domain is required' }, status: :bad_request
          return
        end
        
        # Generate OAuth state for CSRF protection
        state = SecureRandom.hex(32)
        session[:oauth_state] = state
        
        # Build Shopify OAuth URL
        oauth_url = ShopifyAuthService.build_oauth_url(shop_domain, state)
        
        redirect_to oauth_url
      end
      
      def callback
        # Verify OAuth state to prevent CSRF
        if params[:state] != session[:oauth_state]
          render json: { error: 'Invalid OAuth state' }, status: :bad_request
          return
        end
        
        begin
          # Exchange code for access token
          token_data = ShopifyAuthService.exchange_code_for_token(
            params[:shop],
            params[:code]
          )
          
          # Store token and create/update user record
          user = User.find_or_create_by(shop_domain: params[:shop]) do |u|
            u.shopify_access_token = token_data[:access_token]
            u.shopify_scope = token_data[:scope]
            u.shopify_expires_at = token_data[:expires_in].from_now if token_data[:expires_in]
          end
          
          # Generate JWT token for the user
          jwt_token = JWT.encode(
            { user_id: user.id, exp: 24.hours.from_now.to_i },
            ENV['JWT_SECRET']
          )
          
          # Clear OAuth state
          session.delete(:oauth_state)
          
          render json: {
            success: true,
            token: jwt_token,
            user: {
              id: user.id,
              shop_domain: user.shop_domain,
              connected_at: user.created_at
            }
          }
          
        rescue StandardError => e
          Rails.logger.error "Shopify OAuth error: #{e.message}"
          render json: { error: 'Authentication failed' }, status: :unauthorized
        end
      end
      
      def logout
        # Clear session and token
        session.clear
        
        render json: { success: true, message: 'Logged out successfully' }
      end
    end
  end
end
