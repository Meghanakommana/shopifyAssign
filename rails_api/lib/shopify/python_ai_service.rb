class PythonAiService
  include HTTParty
  
  base_uri ENV['PYTHON_AI_SERVICE_URL'] || 'http://localhost:8000'
  
  class << self
    def process_question(question:, store_id:, user_token:)
      begin
        response = post('/api/v1/process-question', 
          body: {
            question: question,
            store_id: store_id
          }.to_json,
          headers: {
            'Content-Type' => 'application/json',
            'Authorization' => "Bearer #{user_token}"
          },
          timeout: ENV['PYTHON_AI_SERVICE_TIMEOUT']&.to_i || 30
        )
        
        unless response.success?
          raise "Python AI Service error: #{response.code} - #{response.body}"
        end
        
        JSON.parse(response.body)
        
      rescue HTTParty::Error => e
        Rails.logger.error "HTTP error calling Python AI Service: #{e.message}"
        raise "Failed to communicate with AI service"
      rescue JSON::ParserError => e
        Rails.logger.error "Invalid JSON response from Python AI Service: #{e.message}"
        raise "Invalid response from AI service"
      rescue StandardError => e
        Rails.logger.error "Unexpected error in Python AI Service: #{e.message}"
        raise "AI service unavailable"
      end
    end
    
    def health_check
      begin
        response = get('/health')
        response.success?
      rescue StandardError
        false
      end
    end
  end
end
