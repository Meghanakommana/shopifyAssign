class CreateUsers < ActiveRecord::Migration[7.1]
  def change
    create_table :users, id: :uuid do |t|
      t.string :shop_domain, null: false, unique: true
      t.text :shopify_access_token, null: false
      t.text :shopify_scope
      t.datetime :shopify_expires_at
      t.integer :status, default: 0, null: false
      
      t.timestamps
    end
    
    add_index :users, :shop_domain, unique: true
    add_index :users, :status
  end
end
