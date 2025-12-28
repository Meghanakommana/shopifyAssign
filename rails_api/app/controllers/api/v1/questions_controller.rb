module Api
  module V1
    class QuestionsController < ApplicationController
      def create
        question_params = validate_question_params
        
        # Create question record
        question = Question.create!(
          user_id: current_user.id,
          store_id: question_params[:store_id],
          question_text: question_params[:question],
          status: 'pending'
        )
        
        # Process question asynchronously
        QuestionProcessingJob.perform_later(question.id)
        
        render json: {
          id: question.id,
          status: 'pending',
          message: 'Question is being processed'
        }, status: :accepted
      end
      
      def show
        question = Question.find_by!(id: params[:id], user_id: current_user.id)
        
        render json: {
          id: question.id,
          question: question.question_text,
          status: question.status,
          answer: question.answer,
          confidence: question.confidence,
          shopifyql_query: question.generated_query,
          created_at: question.created_at,
          updated_at: question.updated_at
        }
      end
      
      def index
        questions = Question.where(user_id: current_user.id)
          .order(created_at: :desc)
          .limit(50)
        
        render json: questions.map { |q|
          {
            id: q.id,
            question: q.question_text,
            status: q.status,
            created_at: q.created_at
          }
        }
      end
      
      private
      
      def validate_question_params
        params.require(:store_id)
        params.require(:question)
        
        {
          store_id: params[:store_id],
          question: params[:question]
        }
      end
    end
  end
end
