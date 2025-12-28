class CreateQuestions < ActiveRecord::Migration[7.1]
  def change
    create_table :questions, id: :uuid do |t|
      t.uuid :user_id, null: false
      t.string :store_id, null: false
      t.text :question_text, null: false
      t.text :answer
      t.text :generated_query
      t.text :error_message
      t.integer :status, default: 0, null: false
      t.string :confidence, limit: 20
      t.datetime :processing_started_at
      t.datetime :processing_completed_at
      
      t.timestamps
    end
    
    add_index :questions, :user_id
    add_index :questions, :status
    add_index :questions, :created_at
    add_foreign_key :questions, :users, column: :user_id, on_delete: :cascade
  end
end
