class CreateCampaigns < ActiveRecord::Migration[7.2]
  def change
    create_table :campaigns do |t|
      t.string :name, null: false
      t.text :description
      t.text :script
      t.string :status, null: false, default: "draft"
      t.integer :total_contacts, null: false, default: 0
      t.integer :completed_contacts, null: false, default: 0
      t.integer :failed_contacts, null: false, default: 0
      t.string :ai_script_model
      t.timestamps
    end
  end
end

