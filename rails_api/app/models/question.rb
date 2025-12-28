class Question < ApplicationRecord
  # Associations
  belongs_to :user
  
  # Validation
  validates :question_text, presence: true
  validates :store_id, presence: true
  validates :user_id, presence: true
  
  # Status tracking
  enum status: {
    pending: 0,
    processing: 1,
    completed: 2,
    failed: 3
  }, _prefix: true
  
  # Timestamps
  self.table_name = 'questions'
  
  # Scopes
  scope :recent, -> { order(created_at: :desc).limit(10) }
  scope :successful, -> { where(status: :completed) }
  scope :failed, -> { where(status: :failed) }
  
  # Instance methods
  def mark_as_processing!
    update!(status: :processing, processing_started_at: Time.current)
  end
  
  def mark_as_completed!(answer:, confidence:, generated_query: nil)
    update!(
      status: :completed,
      answer: answer,
      confidence: confidence,
      generated_query: generated_query,
      processing_completed_at: Time.current
    )
  end
  
  def mark_as_failed!(error_message)
    update!(
      status: :failed,
      error_message: error_message,
      processing_completed_at: Time.current
    )
  end
  
  def processing_time
    return nil unless processing_started_at && processing_completed_at
    
    processing_completed_at - processing_started_at
  end
  
  def to_api_response
    {
      id: id,
      question: question_text,
      status: status,
      answer: answer,
      confidence: confidence,
      shopifyql_query: generated_query,
      processing_time_seconds: processing_time&.round(2),
      created_at: created_at.iso8601,
      updated_at: updated_at.iso8601
    }
  end
end
