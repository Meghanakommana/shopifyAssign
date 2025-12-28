module Api
  module V1
    class HealthController < ApplicationController
      skip_before_action :authenticate_user!, only: [:check]
      
      def check
        render json: {
          status: 'ok',
          timestamp: Time.current.iso8601,
          version: '1.0.0'
        }
      end
    end
  end
end
