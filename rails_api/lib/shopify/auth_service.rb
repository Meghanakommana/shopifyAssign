class ShopifyAuthService
  SHOPIFY_OAUTH_URL = 'https://%{shop}/admin/oauth/authorize'
  SHOPIFY_TOKEN_URL = 'https://%{shop}/admin/oauth/access_token'
  
  class << self
    def build_oauth_url(shop_domain, state)
      params = {
        client_id: ENV['SHOPIFY_API_KEY'],
        scope: ENV['SHOPIFY_SCOPES'],
        redirect_uri: "#{ENV['SHOPIFY_APP_URL']}/api/v1/auth/shopify/callback",
        state: state
      }
      
      "#{SHOPIFY_OAUTH_URL % { shop: shop_domain }}?#{URI.encode_www_form(params)}"
    end
    
    def exchange_code_for_token(shop_domain, code)
      url = SHOPIFY_TOKEN_URL % { shop: shop_domain }
      
      response = Faraday.post(url) do |req|
        req.headers['Content-Type'] = 'application/json'
        req.body = {
          client_id: ENV['SHOPIFY_API_KEY'],
          client_secret: ENV['SHOPIFY_API_SECRET'],
          code: code
        }.to_json
      end
      
      unless response.success?
        raise "Failed to exchange code for token: #{response.body}"
      end
      
      JSON.parse(response.body)
    end
    
    def refresh_token(access_token)
      # Implement token refresh logic if needed
      # Shopify typically doesn't refresh OAuth tokens, they expire
      raise "Token refresh not implemented"
    end
    
    def verify_webhook(data, hmac_header)
      calculated_hmac = Base64.strict_encode64(
        OpenSSL::HMAC.digest('sha256', ENV['SHOPIFY_API_SECRET'], data)
      )
      
      ActiveSupport::SecurityUtils.secure_compare(calculated_hmac, hmac_header)
    end
  end
end
