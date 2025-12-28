Rails.application.routes.draw do
  namespace :api do
    namespace :v1 do
      # Health check
      get 'health', to: 'health#check'
      
      # Shopify OAuth endpoints
      get 'auth/shopify', to: 'auth#shopify'
      get 'auth/shopify/callback', to: 'auth#callback'
      get 'auth/shopify/logout', to: 'auth#logout'
      
      # Question processing endpoint
      post 'questions', to: 'questions#create'
      get 'questions/:id', to: 'questions#show'
      get 'questions', to: 'questions#index'
      
      # Shopify data proxy endpoints (for debugging/development)
      get 'shopify/orders', to: 'shopify_data#orders'
      get 'shopify/products', to: 'shopify_data#products'
      get 'shopify/customers', to: 'shopify_data#customers'
      get 'shopify/inventory', to: 'shopify_data#inventory'
    end
  end
end
