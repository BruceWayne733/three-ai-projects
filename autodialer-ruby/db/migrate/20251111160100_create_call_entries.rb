class CreateCallEntries < ActiveRecord::Migration[7.2]
  def change
    create_table :call_entries do |t|
      t.references :campaign, null: false, foreign_key: true
      t.string :phone_number, null: false
      t.string :status, null: false, default: "queued"
      t.string :call_sid
      t.string :provider_status
      t.boolean :picked_up, default: false
      t.integer :duration_seconds
      t.datetime :dialed_at
      t.datetime :completed_at
      t.text :notes
      t.timestamps
    end

    add_index :call_entries, :status
    add_index :call_entries, :call_sid
  end
end

