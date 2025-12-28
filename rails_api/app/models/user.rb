class User < ApplicationRecord
  # Shopify OAuth fields
  validates :shop_domain, presence: true, uniqueness: true
  validates :shopify_access_token, presence: true
  
  # Store connection status
  enum status: { active: 0, inactive: 1, suspended: 2 }, _prefix: true
  
  # Associations
  has_many :questions, dependent: :destroy
  
  # Timestamps
  self.table_name = 'users'
  
  # Scopes
  scope :active, -> { where(status: :active) }
  
  # Instance methods
  def connected_shops_count
    1 # Single shop per user in this implementation
  end
  
  def shopify_store_info
    {
      domain: shop_domain,
      connected_at: created_at,
      status: status,
      scopes: shopify_scope
    }
  end
  
  def refresh_token_if_needed
    # Implement token refresh logic if needed
    return unless shopify_expires_at && shopify_expires_at < Time.current + 1.day
    
    begin
      new_token_data = ShopifyAuthService.refresh_token(shopify_access_token)
      update!(
        shopify_access_token: new_token_data[:access_token],
        shopify_expires_at: new_token_data[:expires_in].from_now,
        shopify_scope: new_token_data[:scope]
      )
    rescue StandardError => e
      Rails.logger.error "Token refresh failed for user #{id}: #{e.message}"
      update!(status: :inactive)
    end
  end
end
