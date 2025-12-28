class QuestionProcessingJob < ApplicationJob
  queue_as :default
  
  def perform(question_id)
    question = Question.find(question_id)
    return unless question
    
    begin
      question.mark_as_processing!
      
      # Get user and Shopify token
      user = question.user
      user.refresh_token_if_needed
      
      # Process question with Python AI service
      result = PythonAiService.process_question(
        question: question.question_text,
        store_id: question.store_id,
        user_token: generate_user_token(user)
      )
      
      # Update question with results
      question.mark_as_completed!(
        answer: result['answer'],
        confidence: result['confidence'],
        generated_query: result['shopifyql_query']
      )
      
      Rails.logger.info "Question #{question_id} processed successfully"
      
    rescue StandardError => e
      Rails.logger.error "Failed to process question #{question_id}: #{e.message}"
      question.mark_as_failed!(e.message)
    end
  end
  
  private
  
  def generate_user_token(user)
    JWT.encode(
      { 
        user_id: user.id,
        shop_domain: user.shop_domain,
        exp: 1.hour.from_now.to_i 
      },
      ENV['JWT_SECRET']
    )
  end
end
